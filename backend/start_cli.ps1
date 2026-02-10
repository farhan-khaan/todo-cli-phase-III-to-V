#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Quick start script for Task Manager CLI

.DESCRIPTION
    This script helps you quickly start the Task Manager CLI application.
    You can run it in interactive mode or pass commands directly.

.EXAMPLE
    .\start_cli.ps1
    Start in interactive mode

.EXAMPLE
    .\start_cli.ps1 list
    List all tasks

.EXAMPLE
    .\start_cli.ps1 add "My task" -d "Description" -p high
    Add a new task
#>

param(
    [Parameter(Position=0)]
    [string]$Command = "",
    [Parameter(ValueFromRemainingArguments=$true)]
    [string[]]$Arguments
)

# Check if Python is installed
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "Error: Python is not installed or not in PATH" -ForegroundColor Red
    exit 1
}

# Check if we're in the backend directory
if (-not (Test-Path "cli_app.py")) {
    Write-Host "Error: Please run this script from the backend directory" -ForegroundColor Red
    exit 1
}

# Check if .env file exists
if (-not (Test-Path ".env")) {
    Write-Host "Warning: .env file not found. Creating from example..." -ForegroundColor Yellow
    if (Test-Path ".env.example") {
        Copy-Item ".env.example" ".env"
        Write-Host "Please edit .env file with your database configuration" -ForegroundColor Yellow
        exit 1
    } else {
        Write-Host "Error: .env.example not found" -ForegroundColor Red
        exit 1
    }
}

# Check if dependencies are installed
Write-Host "Checking dependencies..." -ForegroundColor Cyan
$richInstalled = python -c "import rich" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Installing dependencies..." -ForegroundColor Yellow
    pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Error: Failed to install dependencies" -ForegroundColor Red
        exit 1
    }
}

# Run the CLI
Write-Host "Starting Task Manager CLI..." -ForegroundColor Green
Write-Host ""

if ($Command -eq "") {
    # Interactive mode
    python cli_app.py
} else {
    # Command mode
    python cli_app.py $Command @Arguments
}
