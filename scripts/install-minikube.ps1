# Install Minikube and Prerequisites on Windows
# This script installs Minikube, kubectl, and Helm using Chocolatey

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Minikube Installation Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "ERROR: This script must be run as Administrator!" -ForegroundColor Red
    Write-Host "Please right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
    exit 1
}

# Check if Chocolatey is installed
Write-Host "Checking for Chocolatey..." -ForegroundColor Yellow
if (-not (Get-Command choco -ErrorAction SilentlyContinue)) {
    Write-Host "Chocolatey not found. Installing Chocolatey..." -ForegroundColor Yellow
    Set-ExecutionPolicy Bypass -Scope Process -Force
    [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
    Invoke-Expression ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
    
    # Refresh environment
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
    
    Write-Host "Chocolatey installed successfully!" -ForegroundColor Green
} else {
    Write-Host "Chocolatey is already installed." -ForegroundColor Green
}

Write-Host ""

# Install kubectl
Write-Host "Installing kubectl..." -ForegroundColor Yellow
if (Get-Command kubectl -ErrorAction SilentlyContinue) {
    Write-Host "kubectl is already installed." -ForegroundColor Green
    kubectl version --client
} else {
    choco install kubernetes-cli -y
    Write-Host "kubectl installed successfully!" -ForegroundColor Green
}

Write-Host ""

# Install Minikube
Write-Host "Installing Minikube..." -ForegroundColor Yellow
if (Get-Command minikube -ErrorAction SilentlyContinue) {
    Write-Host "Minikube is already installed." -ForegroundColor Green
    minikube version
} else {
    choco install minikube -y
    Write-Host "Minikube installed successfully!" -ForegroundColor Green
}

Write-Host ""

# Install Helm
Write-Host "Installing Helm..." -ForegroundColor Yellow
if (Get-Command helm -ErrorAction SilentlyContinue) {
    Write-Host "Helm is already installed." -ForegroundColor Green
    helm version
} else {
    choco install kubernetes-helm -y
    Write-Host "Helm installed successfully!" -ForegroundColor Green
}

Write-Host ""

# Refresh environment variables
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Installation Summary" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# Verify installations
Write-Host ""
Write-Host "kubectl version:" -ForegroundColor Yellow
kubectl version --client 2>$null

Write-Host ""
Write-Host "Minikube version:" -ForegroundColor Yellow
minikube version 2>$null

Write-Host ""
Write-Host "Helm version:" -ForegroundColor Yellow
helm version 2>$null

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Next Steps:" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "1. Close and reopen your PowerShell terminal" -ForegroundColor Yellow
Write-Host "2. Run: minikube start --driver=docker" -ForegroundColor Yellow
Write-Host "   (or use --driver=hyperv if you prefer Hyper-V)" -ForegroundColor Yellow
Write-Host "3. Verify with: minikube status" -ForegroundColor Yellow
Write-Host ""
Write-Host "Installation complete!" -ForegroundColor Green
