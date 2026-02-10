# Minikube Deployment Guide

This guide will help you deploy the Todo AI Chatbot application to Minikube.

## Prerequisites Installation

### Option 1: Automated Installation (Recommended)

Run the installation script **as Administrator**:

1. Right-click PowerShell and select **"Run as Administrator"**
2. Navigate to the project directory:
   ```powershell
   cd "c:\Users\Lenovo\Desktop\todo Hacathon II\todo"
   ```
3. Run the installation script:
   ```powershell
   .\scripts\install-minikube.ps1
   ```

### Option 2: Manual Installation

If you prefer manual installation or the script fails:

#### 1. Install Chocolatey (Package Manager)
```powershell
# Run in Administrator PowerShell
Set-ExecutionPolicy Bypass -Scope Process -Force
[System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
```

#### 2. Install kubectl
```powershell
choco install kubernetes-cli -y
```

#### 3. Install Minikube
```powershell
choco install minikube -y
```

#### 4. Install Helm
```powershell
choco install kubernetes-helm -y
```

#### 5. Verify Installation
Close and reopen PowerShell, then run:
```powershell
kubectl version --client
minikube version
helm version
```

## Starting Minikube

### 1. Start Minikube Cluster
```powershell
# Using Docker driver (recommended if Docker Desktop is installed)
minikube start --driver=docker --cpus=4 --memory=8192

# OR using Hyper-V driver
minikube start --driver=hyperv --cpus=4 --memory=8192
```

### 2. Verify Minikube Status
```powershell
minikube status
```

Expected output:
```
minikube
type: Control Plane
host: Running
kubelet: Running
apiserver: Running
kubeconfig: Configured
```

### 3. Enable Minikube Addons (Optional but Recommended)
```powershell
minikube addons enable metrics-server
minikube addons enable dashboard
```

## Configuration

### 1. Create Secrets File

Create a file named `.env.k8s` in the project root with your secrets:

```env
GEMINI_API_KEY=your_gemini_api_key_here
SECRET_KEY=your_jwt_secret_key_here
POSTGRES_PASSWORD=your_postgres_password_here
```

> **Important**: Never commit this file to version control!

### 2. Update Helm Values (Optional)

Edit `helm/todo-app/values.yaml` to customize:
- Resource limits (CPU/memory)
- Replica counts
- Storage sizes
- Image tags

## Deployment

### Quick Deploy (Automated)

Run the deployment script:
```powershell
.\scripts\deploy.ps1
```

This script will:
1. ✅ Verify Minikube is running
2. 🐳 Build Docker images using Minikube's Docker daemon
3. 📦 Install the Helm chart
4. ⏳ Wait for all pods to be ready
5. 🌐 Display access URLs

### Manual Deploy

If you prefer step-by-step deployment:

#### 1. Configure Docker to Use Minikube's Daemon
```powershell
& minikube -p minikube docker-env --shell powershell | Invoke-Expression
```

#### 2. Build Docker Images
```powershell
# Build backend
docker build -t todo-backend:latest ./backend

# Build frontend
docker build -t todo-frontend:latest ./nextjs-app

# Verify images
docker images | Select-String "todo-"
```

#### 3. Create Kubernetes Secret
```powershell
# Load environment variables from .env.k8s
Get-Content .env.k8s | ForEach-Object {
    if ($_ -match '^([^=]+)=(.+)$') {
        [Environment]::SetEnvironmentVariable($matches[1], $matches[2], 'Process')
    }
}

# Create secret
kubectl create secret generic todo-secrets `
  --from-literal=gemini-api-key=$env:GEMINI_API_KEY `
  --from-literal=secret-key=$env:SECRET_KEY `
  --from-literal=postgres-password=$env:POSTGRES_PASSWORD `
  -n default
```

#### 4. Install Helm Chart
```powershell
helm install todo-app ./helm/todo-app -n default
```

#### 5. Watch Deployment Progress
```powershell
kubectl get pods -n default -w
```

Wait until all pods show `Running` status and `READY 1/1`.

## Accessing the Application

### Get Access URL
```powershell
# Get Minikube IP
$MINIKUBE_IP = minikube ip

# Get frontend NodePort
$FRONTEND_PORT = kubectl get svc todo-frontend -n default -o jsonpath='{.spec.ports[0].nodePort}'

Write-Host "Application URL: http://${MINIKUBE_IP}:${FRONTEND_PORT}" -ForegroundColor Green
```

### Open in Browser
```powershell
minikube service todo-frontend -n default
```

This will automatically open the application in your default browser.

## Testing the AI Chatbot

1. **Register/Login**: Create an account or log in
2. **Open Chat**: Click on the chat interface
3. **Test Commands**:
   - `"Add a task to buy groceries"`
   - `"List my tasks"`
   - `"Show high priority tasks"`
   - `"Complete task 1"`
   - `"Delete task 2"`

## Monitoring and Troubleshooting

### View Logs
```powershell
# Backend logs
kubectl logs -n default -l app=todo-backend --tail=50 -f

# Frontend logs
kubectl logs -n default -l app=todo-frontend --tail=50 -f

# Database logs
kubectl logs -n default -l app=todo-db --tail=50 -f
```

### Check Pod Status
```powershell
kubectl get pods -n default
kubectl describe pod <pod-name> -n default
```

### Access Kubernetes Dashboard
```powershell
minikube dashboard
```

### Port Forward for Direct Access
```powershell
# Backend API
kubectl port-forward -n default svc/todo-backend 8000:8000

# Frontend
kubectl port-forward -n default svc/todo-frontend 3000:3000

# Database (for debugging)
kubectl port-forward -n default svc/todo-db 5432:5432
```

### Health Checks
```powershell
# Backend health
kubectl port-forward -n default svc/todo-backend 8000:8000
# Then in another terminal:
curl http://localhost:8000/api/v1/health

# Or use Invoke-WebRequest
Invoke-WebRequest -Uri http://localhost:8000/api/v1/health
```

## Common Issues

### Issue: Pods stuck in "Pending" state
**Solution**: Check if Minikube has enough resources
```powershell
minikube stop
minikube start --cpus=4 --memory=8192
```

### Issue: ImagePullBackOff error
**Solution**: Ensure images are built in Minikube's Docker daemon
```powershell
& minikube -p minikube docker-env --shell powershell | Invoke-Expression
docker images | Select-String "todo-"
```

### Issue: Database connection errors
**Solution**: Check if PostgreSQL pod is running
```powershell
kubectl get pods -n default -l app=todo-db
kubectl logs -n default -l app=todo-db
```

### Issue: "GEMINI_API_KEY not found" error
**Solution**: Verify secrets are created
```powershell
kubectl get secrets -n default
kubectl describe secret todo-secrets -n default
```

## Updating the Deployment

### Update Application Code
```powershell
# Rebuild images
& minikube -p minikube docker-env --shell powershell | Invoke-Expression
docker build -t todo-backend:latest ./backend
docker build -t todo-frontend:latest ./nextjs-app

# Restart deployments
kubectl rollout restart deployment/todo-backend -n default
kubectl rollout restart deployment/todo-frontend -n default
```

### Update Helm Chart
```powershell
helm upgrade todo-app ./helm/todo-app -n default
```

## Cleanup

### Delete Application
```powershell
helm uninstall todo-app -n default
kubectl delete secret todo-secrets -n default
```

### Stop Minikube
```powershell
minikube stop
```

### Delete Minikube Cluster
```powershell
minikube delete
```

## Next Steps

- 📊 Set up monitoring with Prometheus/Grafana
- 🔒 Configure TLS/SSL certificates
- 🚀 Set up CI/CD pipeline
- 📈 Configure horizontal pod autoscaling
- 💾 Set up automated database backups

## Support

For issues or questions:
1. Check the logs using commands above
2. Review the Kubernetes events: `kubectl get events -n default`
3. Consult the implementation plan in the brain artifacts
