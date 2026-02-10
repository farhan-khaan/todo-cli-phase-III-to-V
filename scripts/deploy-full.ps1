# Full Deployment Script (Run as Administrator)
# This script starts Minikube and deploys the application

param(
    [string]$Namespace = "default",
    [switch]$UseDocker,
    [switch]$DeleteExisting
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Todo App - Full Deployment" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "ERROR: This script must be run as Administrator!" -ForegroundColor Red
    Write-Host "Please right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
    exit 1
}

# Step 1: Handle existing Minikube cluster
Write-Host "[1/8] Checking Minikube status..." -ForegroundColor Yellow

$minikubeExists = $false
minikube status 2>&1 | Out-Null
if ($LASTEXITCODE -eq 0) {
    $minikubeExists = $true
}

if ($DeleteExisting -and $minikubeExists) {
    Write-Host "  Deleting existing Minikube cluster..." -ForegroundColor Cyan
    minikube delete
    $minikubeExists = $false
    Write-Host "  Existing cluster deleted" -ForegroundColor Green
}

Write-Host ""

# Step 2: Start Minikube
Write-Host "[2/8] Starting Minikube..." -ForegroundColor Yellow

$driver = if ($UseDocker) { "docker" } else { "hyperv" }

if (-not $minikubeExists) {
    Write-Host "  Starting new Minikube cluster with $driver driver..." -ForegroundColor Cyan
    Write-Host "  This may take a few minutes..." -ForegroundColor Gray
    
    minikube start --driver=$driver --cpus=2 --memory=3072
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host ""
        Write-Host "ERROR: Failed to start Minikube" -ForegroundColor Red
        
        if ($driver -eq "hyperv") {
            Write-Host ""
            Write-Host "Hyper-V troubleshooting:" -ForegroundColor Yellow
            Write-Host "  1. Ensure Hyper-V is enabled in Windows Features" -ForegroundColor Cyan
            Write-Host "  2. Run this script again with -UseDocker flag" -ForegroundColor Cyan
        }
        else {
            Write-Host ""
            Write-Host "Docker troubleshooting:" -ForegroundColor Yellow
            Write-Host "  1. Ensure Docker Desktop is installed and running" -ForegroundColor Cyan
            Write-Host "  2. Try Hyper-V instead (without -UseDocker flag)" -ForegroundColor Cyan
        }
        
        exit 1
    }
}
else {
    Write-Host "  Starting existing Minikube cluster..." -ForegroundColor Cyan
    minikube start
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host ""
        Write-Host "ERROR: Failed to start existing Minikube cluster" -ForegroundColor Red
        Write-Host ""
        Write-Host "Try deleting and recreating:" -ForegroundColor Yellow
        Write-Host "  .\scripts\deploy-full.ps1 -DeleteExisting" -ForegroundColor Cyan
        exit 1
    }
}

Write-Host "  Minikube is running" -ForegroundColor Green
Write-Host ""

# Step 3: Verify Minikube
Write-Host "[3/8] Verifying Minikube..." -ForegroundColor Yellow
minikube status
Write-Host ""

# Step 4: Configure Docker
Write-Host "[4/8] Configuring Docker to use Minikube's daemon..." -ForegroundColor Yellow
& minikube -p minikube docker-env --shell powershell | Invoke-Expression
Write-Host "  Docker configured" -ForegroundColor Green
Write-Host ""

# Step 5: Build images
Write-Host "[5/8] Building Docker images..." -ForegroundColor Yellow

Write-Host "  Building backend image..." -ForegroundColor Cyan
docker build -t todo-backend:latest ./backend
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to build backend image" -ForegroundColor Red
    exit 1
}
Write-Host "  Backend image built" -ForegroundColor Green

Write-Host "  Building frontend image..." -ForegroundColor Cyan
docker build -t todo-frontend:latest ./nextjs-app
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to build frontend image" -ForegroundColor Red
    exit 1
}
Write-Host "  Frontend image built" -ForegroundColor Green
Write-Host ""

# Step 6: Create secrets
Write-Host "[6/8] Creating Kubernetes secrets..." -ForegroundColor Yellow

if (Test-Path ".env.k8s") {
    Write-Host "  Loading secrets from .env.k8s..." -ForegroundColor Cyan
    
    $envVars = @{}
    Get-Content .env.k8s | ForEach-Object {
        if ($_ -match '^([^=]+)=(.+)$') {
            $envVars[$matches[1]] = $matches[2]
        }
    }
    
    kubectl delete secret todo-secrets -n $Namespace 2>$null
    
    kubectl create secret generic todo-secrets `
        --from-literal=gemini-api-key=$($envVars['GEMINI_API_KEY']) `
        --from-literal=secret-key=$($envVars['SECRET_KEY']) `
        --from-literal=postgres-password=$($envVars['POSTGRES_PASSWORD']) `
        -n $Namespace
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to create secrets" -ForegroundColor Red
        exit 1
    }
    
    Write-Host "  Secrets created" -ForegroundColor Green
}
else {
    Write-Host "ERROR: .env.k8s not found!" -ForegroundColor Red
    Write-Host "Please create .env.k8s with your secrets" -ForegroundColor Yellow
    exit 1
}

Write-Host ""

# Step 7: Deploy with Helm
Write-Host "[7/8] Deploying with Helm..." -ForegroundColor Yellow

helm upgrade todo-app ./helm/todo-app `
    --install `
    --namespace $Namespace `
    --set secrets.useExisting=true `
    --set secrets.existingSecretName=todo-secrets `
    --wait `
    --timeout 5m

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Helm deployment failed" -ForegroundColor Red
    exit 1
}

Write-Host "  Helm chart deployed" -ForegroundColor Green
Write-Host ""

# Step 8: Wait for pods
Write-Host "[8/8] Waiting for pods to be ready..." -ForegroundColor Yellow

$timeout = 300
$elapsed = 0
$interval = 5

while ($elapsed -lt $timeout) {
    $pods = kubectl get pods -n $Namespace -l 'app in (todo-backend,todo-frontend,todo-db)' -o json | ConvertFrom-Json
    $allReady = $true
    
    if ($pods.items) {
        foreach ($pod in $pods.items) {
            $ready = $false
            if ($pod.status.conditions) {
                foreach ($condition in $pod.status.conditions) {
                    if ($condition.type -eq "Ready" -and $condition.status -eq "True") {
                        $ready = $true
                        break
                    }
                }
            }
            if (-not $ready) {
                $allReady = $false
                break
            }
        }
        
        if ($allReady -and $pods.items.Count -ge 3) {
            Write-Host "  All pods are ready!" -ForegroundColor Green
            break
        }
    }
    
    Write-Host "  Waiting... ($elapsed/$timeout seconds)" -ForegroundColor Gray
    Start-Sleep -Seconds $interval
    $elapsed += $interval
}

Write-Host ""

# Display access info
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Deployment Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$minikubeIp = minikube ip
$frontendPort = kubectl get svc todo-frontend -n $Namespace -o jsonpath='{.spec.ports[0].nodePort}'

Write-Host "Application URL: http://${minikubeIp}:${frontendPort}" -ForegroundColor Green
Write-Host ""
Write-Host "Quick access:" -ForegroundColor Yellow
Write-Host "  minikube service todo-frontend -n $Namespace" -ForegroundColor Cyan
Write-Host ""
Write-Host "View pods:" -ForegroundColor Yellow
Write-Host "  kubectl get pods -n $Namespace" -ForegroundColor Cyan
Write-Host ""
Write-Host "View logs:" -ForegroundColor Yellow
Write-Host "  kubectl logs -n $Namespace -l app=todo-backend -f" -ForegroundColor Cyan
Write-Host ""

kubectl get all -n $Namespace -l 'app in (todo-backend,todo-frontend,todo-db)'

Write-Host ""
Write-Host "Deployment successful!" -ForegroundColor Green
