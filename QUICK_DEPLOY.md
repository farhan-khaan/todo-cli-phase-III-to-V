# Quick Deployment Guide

## ⚠️ Administrator Privileges Required

The deployment script needs Administrator privileges to start Minikube.

## 🚀 How to Deploy:

### Step 1: Open PowerShell as Administrator
1. Press `Windows Key`
2. Type "PowerShell"
3. **Right-click** on "Windows PowerShell"
4. Select **"Run as Administrator"**

### Step 2: Navigate to Project
```powershell
cd "c:\Users\Lenovo\Desktop\todo Hacathon II\todo"
```

### Step 3: Run Deployment Script
```powershell
.\scripts\deploy-full.ps1 -UseDocker -DeleteExisting
```

## What the Script Does:

1. ✅ Deletes existing Minikube cluster (if any)
2. 🚀 Starts new Minikube with Docker driver
3. 🐳 Builds backend and frontend Docker images
4. 🔐 Creates Kubernetes secrets from `.env.k8s`
5. 📦 Deploys application with Helm
6. ⏳ Waits for all pods to be ready
7. 🌐 Shows application access URL

## Expected Duration:
- First time: 5-10 minutes (downloads Minikube images)
- Subsequent runs: 3-5 minutes

## After Deployment:

The script will display:
- Application URL (e.g., `http://192.168.49.2:30080`)
- Quick access command
- Useful kubectl commands for monitoring

## Troubleshooting:

### If Docker driver fails:
Try Hyper-V instead:
```powershell
.\scripts\deploy-full.ps1 -DeleteExisting
```

### If you see "ImagePullBackOff":
The images are built locally in Minikube, this shouldn't happen.

### If pods don't start:
Check logs:
```powershell
kubectl get pods -n default
kubectl logs -n default -l app=todo-backend
```

## Quick Commands After Deployment:

```powershell
# Access application
minikube service todo-frontend -n default

# View all resources
kubectl get all -n default

# View logs
kubectl logs -n default -l app=todo-backend -f

# Stop Minikube (when done)
minikube stop

# Delete everything
minikube delete
```
