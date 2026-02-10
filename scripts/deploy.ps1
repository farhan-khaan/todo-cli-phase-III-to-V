# Automated Deployment Script for Minikube
# This script deploys the Todo AI Chatbot to Minikube

param(
    [string]$Namespace = "default",
    [switch]$SkipBuild,
    [switch]$UseExistingSecrets
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Todo App Minikube Deployment" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Verify Minikube is running
Write-Host "[1/7] Verifying Minikube status..." -ForegroundColor Yellow
minikube status 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Minikube is not running!" -ForegroundColor Red
    Write-Host "Please start Minikube first. Use the deploy-full.ps1 script as Administrator" -ForegroundColor Yellow
    exit 1
}
Write-Host "✓ Minikube is running" -ForegroundColor Green
Write-Host ""

# Step 2: Configure Docker to use Minikube's daemon
if (-not $SkipBuild) {
    Write-Host "[2/7] Configuring Docker to use Minikube's daemon..." -ForegroundColor Yellow
    & minikube -p minikube docker-env --shell powershell | Invoke-Expression
    Write-Host "✓ Docker configured to use Minikube's daemon" -ForegroundColor Green
    Write-Host ""
    
    # Step 3: Build Docker images
    Write-Host "[3/7] Building Docker images..." -ForegroundColor Yellow
    
    Write-Host "  Building backend image..." -ForegroundColor Cyan
    docker build -t todo-backend:latest ./backend
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to build backend image" -ForegroundColor Red
        exit 1
    }
    Write-Host "  ✓ Backend image built" -ForegroundColor Green
    
    Write-Host "  Building frontend image..." -ForegroundColor Cyan
    docker build -t todo-frontend:latest ./nextjs-app
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to build frontend image" -ForegroundColor Red
        exit 1
    }
    Write-Host "  ✓ Frontend image built" -ForegroundColor Green
    
    Write-Host ""
    Write-Host "✓ All images built successfully" -ForegroundColor Green
}
else {
    Write-Host "[2/7] Skipping Docker configuration (SkipBuild flag)" -ForegroundColor Yellow
    Write-Host "[3/7] Skipping image build (SkipBuild flag)" -ForegroundColor Yellow
}

Write-Host ""

# Step 4: Create secrets if not using existing
if (-not $UseExistingSecrets) {
    Write-Host "[4/7] Creating Kubernetes secrets..." -ForegroundColor Yellow
    
    # Check if .env.k8s exists
    if (Test-Path ".env.k8s") {
        Write-Host "  Loading secrets from .env.k8s..." -ForegroundColor Cyan
        
        # Parse .env.k8s file
        $envVars = @{}
        Get-Content .env.k8s | ForEach-Object {
            if ($_ -match '^([^=]+)=(.+)$') {
                $envVars[$matches[1]] = $matches[2]
            }
        }
        
        # Delete existing secret if it exists
        kubectl delete secret todo-secrets -n $Namespace 2>$null
        
        # Create secret
        kubectl create secret generic todo-secrets `
            --from-literal=gemini-api-key=$($envVars['GEMINI_API_KEY']) `
            --from-literal=secret-key=$($envVars['SECRET_KEY']) `
            --from-literal=postgres-password=$($envVars['POSTGRES_PASSWORD']) `
            -n $Namespace
        
        if ($LASTEXITCODE -ne 0) {
            Write-Host "ERROR: Failed to create secrets" -ForegroundColor Red
            exit 1
        }
        
        Write-Host "  ✓ Secrets created from .env.k8s" -ForegroundColor Green
    }
    else {
        Write-Host "  WARNING: .env.k8s not found!" -ForegroundColor Yellow
        Write-Host "  Please create .env.k8s with your secrets or use UseExistingSecrets flag" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "  Example .env.k8s:" -ForegroundColor Cyan
        Write-Host "  GEMINI_API_KEY=your_key_here" -ForegroundColor Gray
        Write-Host "  SECRET_KEY=your_secret_here" -ForegroundColor Gray
        Write-Host "  POSTGRES_PASSWORD=your_password_here" -ForegroundColor Gray
        exit 1
    }
}
else {
    Write-Host "[4/7] Using existing secrets (UseExistingSecrets flag)" -ForegroundColor Yellow
    
    # Verify secret exists
    kubectl get secret todo-secrets -n $Namespace 2>$null | Out-Null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Secret 'todo-secrets' not found in namespace '$Namespace'" -ForegroundColor Red
        exit 1
    }
    Write-Host "  ✓ Using existing secret 'todo-secrets'" -ForegroundColor Green
}

Write-Host ""

# Step 5: Install/Upgrade Helm chart
Write-Host "[5/7] Deploying with Helm..." -ForegroundColor Yellow

$helmArgs = @(
    "upgrade", "todo-app", "./helm/todo-app",
    "--install",
    "--namespace", $Namespace,
    "--set", "secrets.useExisting=true",
    "--set", "secrets.existingSecretName=todo-secrets",
    "--wait",
    "--timeout", "5m"
)

& helm @helmArgs

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Helm deployment failed" -ForegroundColor Red
    Write-Host "Check logs with: kubectl logs -n $Namespace -l app=todo-backend" -ForegroundColor Yellow
    exit 1
}

Write-Host "✓ Helm chart deployed successfully" -ForegroundColor Green
Write-Host ""

# Step 6: Wait for pods to be ready
Write-Host "[6/7] Waiting for pods to be ready..." -ForegroundColor Yellow

$timeout = 300  # 5 minutes
$elapsed = 0
$interval = 5

while ($elapsed -lt $timeout) {
    $pods = kubectl get pods -n $Namespace -l 'app in (todo-backend,todo-frontend,todo-db)' -o json | ConvertFrom-Json
    $allReady = $true
    
    foreach ($pod in $pods.items) {
        $ready = $false
        foreach ($condition in $pod.status.conditions) {
            if ($condition.type -eq "Ready" -and $condition.status -eq "True") {
                $ready = $true
                break
            }
        }
        if (-not $ready) {
            $allReady = $false
            break
        }
    }
    
    if ($allReady -and $pods.items.Count -ge 3) {
        Write-Host "✓ All pods are ready!" -ForegroundColor Green
        break
    }
    
    Write-Host "  Waiting... ($elapsed/$timeout seconds)" -ForegroundColor Gray
    Start-Sleep -Seconds $interval
    $elapsed += $interval
}

if ($elapsed -ge $timeout) {
    Write-Host "WARNING: Timeout waiting for pods to be ready" -ForegroundColor Yellow
    Write-Host "Check pod status with: kubectl get pods -n $Namespace" -ForegroundColor Yellow
}

Write-Host ""

# Step 7: Display access information
Write-Host "[7/7] Deployment complete!" -ForegroundColor Yellow
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Access Information" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$minikubeIp = minikube ip
$frontendPort = kubectl get svc todo-frontend -n $Namespace -o jsonpath='{.spec.ports[0].nodePort}'

Write-Host ""
Write-Host "Application URL: http://${minikubeIp}:${frontendPort}" -ForegroundColor Green
Write-Host ""
Write-Host "Quick access command:" -ForegroundColor Yellow
Write-Host "  minikube service todo-frontend -n $Namespace" -ForegroundColor Cyan
Write-Host ""
Write-Host "Useful commands:" -ForegroundColor Yellow
Write-Host "  View pods:        kubectl get pods -n $Namespace" -ForegroundColor Cyan
Write-Host "  View services:    kubectl get svc -n $Namespace" -ForegroundColor Cyan
Write-Host "  Backend logs:     kubectl logs -n $Namespace -l app=todo-backend -f" -ForegroundColor Cyan
Write-Host "  Frontend logs:    kubectl logs -n $Namespace -l app=todo-frontend -f" -ForegroundColor Cyan
Write-Host "  Database logs:    kubectl logs -n $Namespace -l app=todo-db -f" -ForegroundColor Cyan
Write-Host "  Dashboard:        minikube dashboard" -ForegroundColor Cyan
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Deployment Summary" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

kubectl get all -n $Namespace -l 'app in (todo-backend,todo-frontend,todo-db)'

Write-Host ""
Write-Host "✓ Deployment completed successfully!" -ForegroundColor Green
