# Quick Start - Minikube Deployment
# This script provides a guided quick start for deploying to Minikube

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Todo App - Minikube Quick Start" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Minikube is installed
Write-Host "Checking prerequisites..." -ForegroundColor Yellow
Write-Host ""

$minikubeInstalled = Get-Command minikube -ErrorAction SilentlyContinue
$kubectlInstalled = Get-Command kubectl -ErrorAction SilentlyContinue
$helmInstalled = Get-Command helm -ErrorAction SilentlyContinue

if (-not $minikubeInstalled) {
    Write-Host "❌ Minikube is not installed" -ForegroundColor Red
    Write-Host ""
    Write-Host "To install, run as Administrator:" -ForegroundColor Yellow
    Write-Host "  .\scripts\install-minikube.ps1" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Or install manually - see DEPLOYMENT.md" -ForegroundColor Yellow
    exit 1
}

if (-not $kubectlInstalled) {
    Write-Host "❌ kubectl is not installed" -ForegroundColor Red
    Write-Host "Please run: .\scripts\install-minikube.ps1 as Administrator" -ForegroundColor Yellow
    exit 1
}

if (-not $helmInstalled) {
    Write-Host "❌ Helm is not installed" -ForegroundColor Red
    Write-Host "Please run: .\scripts\install-minikube.ps1 as Administrator" -ForegroundColor Yellow
    exit 1
}

Write-Host "✓ Minikube installed" -ForegroundColor Green
Write-Host "✓ kubectl installed" -ForegroundColor Green
Write-Host "✓ Helm installed" -ForegroundColor Green
Write-Host ""

# Check if Minikube is running
Write-Host "Checking Minikube status..." -ForegroundColor Yellow
$minikubeRunning = $false
try {
    minikube status 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) {
        $minikubeRunning = $true
    }
}
catch {}

if (-not $minikubeRunning) {
    Write-Host "Minikube is not running. Starting Minikube..." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "This may take a few minutes..." -ForegroundColor Cyan
    
    minikube start --driver=docker --cpus=4 --memory=8192
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host ""
        Write-Host "❌ Failed to start Minikube" -ForegroundColor Red
        Write-Host ""
        Write-Host "Try manually:" -ForegroundColor Yellow
        Write-Host "  minikube start --driver=docker" -ForegroundColor Cyan
        Write-Host "  OR" -ForegroundColor Yellow
        Write-Host "  minikube start --driver=hyperv" -ForegroundColor Cyan
        exit 1
    }
    
    Write-Host ""
    Write-Host "✓ Minikube started successfully!" -ForegroundColor Green
}
else {
    Write-Host "✓ Minikube is already running" -ForegroundColor Green
}

Write-Host ""

# Check for .env.k8s
Write-Host "Checking for secrets configuration..." -ForegroundColor Yellow
if (-not (Test-Path ".env.k8s")) {
    Write-Host "❌ .env.k8s not found" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please create .env.k8s with your secrets:" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "1. Copy the example file:" -ForegroundColor Cyan
    Write-Host "   copy .env.k8s.example .env.k8s" -ForegroundColor Gray
    Write-Host ""
    Write-Host "2. Edit .env.k8s and add your actual values:" -ForegroundColor Cyan
    Write-Host "   - GEMINI_API_KEY=your_actual_key" -ForegroundColor Gray
    Write-Host "   - SECRET_KEY=your_actual_secret" -ForegroundColor Gray
    Write-Host "   - POSTGRES_PASSWORD=your_actual_password" -ForegroundColor Gray
    Write-Host ""
    Write-Host "3. Run this script again" -ForegroundColor Cyan
    Write-Host ""
    exit 1
}

Write-Host "✓ Found .env.k8s" -ForegroundColor Green
Write-Host ""

# Confirm deployment
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Ready to Deploy!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "This will:" -ForegroundColor Yellow
Write-Host "  1. Build Docker images" -ForegroundColor Cyan
Write-Host "  2. Create Kubernetes secrets" -ForegroundColor Cyan
Write-Host "  3. Deploy the application with Helm" -ForegroundColor Cyan
Write-Host "  4. Wait for pods to be ready" -ForegroundColor Cyan
Write-Host ""

$confirm = Read-Host "Continue with deployment? (y/n)"
if ($confirm -ne 'y' -and $confirm -ne 'Y') {
    Write-Host "Deployment cancelled." -ForegroundColor Yellow
    exit 0
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Starting Deployment..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Run deployment script
.\scripts\deploy.ps1

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "✓ Deployment Successful!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Yellow
    Write-Host "  1. Open the application in your browser" -ForegroundColor Cyan
    Write-Host "  2. Create an account or log in" -ForegroundColor Cyan
    Write-Host "  3. Test the AI chatbot with commands like:" -ForegroundColor Cyan
    Write-Host "     - 'Add a task to buy groceries'" -ForegroundColor Gray
    Write-Host "     - 'List my tasks'" -ForegroundColor Gray
    Write-Host "     - 'Complete task 1'" -ForegroundColor Gray
    Write-Host ""
    Write-Host "Useful commands:" -ForegroundColor Yellow
    Write-Host "  View logs:     kubectl logs -n default -l app=todo-backend -f" -ForegroundColor Cyan
    Write-Host "  View pods:     kubectl get pods -n default" -ForegroundColor Cyan
    Write-Host "  Dashboard:     minikube dashboard" -ForegroundColor Cyan
    Write-Host "  Stop:          minikube stop" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "For more commands, see K8S_HELPERS.md" -ForegroundColor Yellow
}
else {
    Write-Host ""
    Write-Host "❌ Deployment failed" -ForegroundColor Red
    Write-Host ""
    Write-Host "Check the error messages above and:" -ForegroundColor Yellow
    Write-Host "  1. Review DEPLOYMENT.md for troubleshooting" -ForegroundColor Cyan
    Write-Host "  2. Check logs: kubectl get events -n default" -ForegroundColor Cyan
    Write-Host "  3. Check pod status: kubectl get pods -n default" -ForegroundColor Cyan
}
