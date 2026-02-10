# Kubectl Helper Scripts and Commands

This document provides useful kubectl commands for managing and troubleshooting the Todo App deployment.

## Pod Management

### View All Pods
```powershell
kubectl get pods -n default
```

### Watch Pods in Real-Time
```powershell
kubectl get pods -n default -w
```

### Describe a Pod (detailed info)
```powershell
kubectl describe pod <pod-name> -n default
```

### Get Pod Logs
```powershell
# Tail logs
kubectl logs -n default -l app=todo-backend --tail=50 -f

# All logs
kubectl logs -n default <pod-name>

# Previous container logs (if crashed)
kubectl logs -n default <pod-name> --previous
```

### Execute Commands in Pod
```powershell
# Interactive shell
kubectl exec -it -n default <pod-name> -- /bin/sh

# Run single command
kubectl exec -n default <pod-name> -- ls -la

# Test database connection from backend
kubectl exec -it -n default deployment/todo-backend -- python -c "from app.database import engine; print('DB OK')"
```

## Service Management

### View All Services
```powershell
kubectl get svc -n default
```

### Get Service Details
```powershell
kubectl describe svc todo-frontend -n default
```

### Port Forward to Service
```powershell
# Backend API
kubectl port-forward -n default svc/todo-backend 8000:8000

# Frontend
kubectl port-forward -n default svc/todo-frontend 3000:3000

# Database
kubectl port-forward -n default svc/todo-db 5432:5432
```

## Deployment Management

### View Deployments
```powershell
kubectl get deployments -n default
```

### Scale Deployment
```powershell
# Scale backend to 3 replicas
kubectl scale deployment todo-backend -n default --replicas=3

# Scale frontend to 2 replicas
kubectl scale deployment todo-frontend -n default --replicas=2
```

### Restart Deployment
```powershell
kubectl rollout restart deployment/todo-backend -n default
kubectl rollout restart deployment/todo-frontend -n default
```

### Check Rollout Status
```powershell
kubectl rollout status deployment/todo-backend -n default
```

### View Rollout History
```powershell
kubectl rollout history deployment/todo-backend -n default
```

### Rollback Deployment
```powershell
kubectl rollout undo deployment/todo-backend -n default
```

## ConfigMap and Secret Management

### View ConfigMaps
```powershell
kubectl get configmap -n default
kubectl describe configmap todo-config -n default
```

### View Secrets
```powershell
kubectl get secrets -n default
kubectl describe secret todo-secrets -n default
```

### Update Secret
```powershell
# Delete and recreate
kubectl delete secret todo-secrets -n default

kubectl create secret generic todo-secrets `
  --from-literal=gemini-api-key=new_key `
  --from-literal=secret-key=new_secret `
  --from-literal=postgres-password=new_password `
  -n default

# Restart deployments to pick up new secrets
kubectl rollout restart deployment/todo-backend -n default
kubectl rollout restart deployment/todo-frontend -n default
```

## Storage Management

### View Persistent Volume Claims
```powershell
kubectl get pvc -n default
```

### View Persistent Volumes
```powershell
kubectl get pv
```

### Describe PVC
```powershell
kubectl describe pvc todo-db-pvc -n default
```

## Troubleshooting

### View Events
```powershell
# All events
kubectl get events -n default --sort-by='.lastTimestamp'

# Watch events
kubectl get events -n default -w
```

### Check Resource Usage
```powershell
# Node resources
kubectl top nodes

# Pod resources
kubectl top pods -n default
```

### Debug Pod Issues

#### ImagePullBackOff
```powershell
# Check if image exists in Minikube
& minikube -p minikube docker-env --shell powershell | Invoke-Expression
docker images | Select-String "todo-"

# Rebuild if missing
docker build -t todo-backend:latest ./backend
docker build -t todo-frontend:latest ./nextjs-app
```

#### CrashLoopBackOff
```powershell
# Check logs
kubectl logs -n default <pod-name> --previous

# Check events
kubectl describe pod <pod-name> -n default

# Common causes:
# 1. Database not ready (check init containers)
# 2. Missing environment variables
# 3. Application errors (check logs)
```

#### Pending Pods
```powershell
# Check why pod is pending
kubectl describe pod <pod-name> -n default

# Common causes:
# 1. Insufficient resources
# 2. PVC not bound
# 3. Node selector issues
```

### Database Troubleshooting

#### Connect to Database
```powershell
# Port forward
kubectl port-forward -n default svc/todo-db 5432:5432

# Connect with psql (if installed)
psql -h localhost -U todouser -d tododb

# Or use kubectl exec
kubectl exec -it -n default statefulset/todo-db -- psql -U todouser -d tododb
```

#### Check Database Logs
```powershell
kubectl logs -n default -l app=todo-db --tail=100
```

#### Verify Database Data
```powershell
kubectl exec -it -n default statefulset/todo-db -- psql -U todouser -d tododb -c "\dt"
kubectl exec -it -n default statefulset/todo-db -- psql -U todouser -d tododb -c "SELECT * FROM users LIMIT 5;"
```

### Network Troubleshooting

#### Test Service Connectivity
```powershell
# From within a pod
kubectl exec -it -n default deployment/todo-backend -- curl http://todo-db:5432

# Test DNS resolution
kubectl exec -it -n default deployment/todo-backend -- nslookup todo-db
```

#### Check Service Endpoints
```powershell
kubectl get endpoints -n default
```

## Helm Management

### List Releases
```powershell
helm list -n default
```

### Get Release Values
```powershell
helm get values todo-app -n default
```

### Get Release Manifest
```powershell
helm get manifest todo-app -n default
```

### Upgrade Release
```powershell
helm upgrade todo-app ./helm/todo-app -n default
```

### Rollback Release
```powershell
# List revisions
helm history todo-app -n default

# Rollback to previous
helm rollback todo-app -n default

# Rollback to specific revision
helm rollback todo-app 1 -n default
```

### Uninstall Release
```powershell
helm uninstall todo-app -n default
```

## Minikube Specific

### Access Service via Minikube
```powershell
minikube service todo-frontend -n default
```

### Get Minikube IP
```powershell
minikube ip
```

### SSH into Minikube
```powershell
minikube ssh
```

### View Minikube Dashboard
```powershell
minikube dashboard
```

### Minikube Addons
```powershell
# List addons
minikube addons list

# Enable metrics-server
minikube addons enable metrics-server

# Enable dashboard
minikube addons enable dashboard
```

## Monitoring

### Watch All Resources
```powershell
kubectl get all -n default -w
```

### Monitor Pod Status
```powershell
watch kubectl get pods -n default
```

### Stream Logs from Multiple Pods
```powershell
# All backend pods
kubectl logs -n default -l app=todo-backend -f --max-log-requests=10

# All pods
kubectl logs -n default -l "app in (todo-backend,todo-frontend,todo-db)" -f --max-log-requests=20
```

## Cleanup

### Delete All Resources
```powershell
# Via Helm
helm uninstall todo-app -n default

# Delete secrets
kubectl delete secret todo-secrets -n default

# Delete PVC (if needed)
kubectl delete pvc todo-db-pvc -n default
```

### Force Delete Stuck Resources
```powershell
kubectl delete pod <pod-name> -n default --force --grace-period=0
```

## Quick Reference

### Common Workflows

#### Full Redeploy
```powershell
# 1. Build new images
& minikube -p minikube docker-env --shell powershell | Invoke-Expression
docker build -t todo-backend:latest ./backend
docker build -t todo-frontend:latest ./nextjs-app

# 2. Restart deployments
kubectl rollout restart deployment/todo-backend -n default
kubectl rollout restart deployment/todo-frontend -n default

# 3. Watch status
kubectl get pods -n default -w
```

#### Update Configuration
```powershell
# 1. Edit values.yaml
# 2. Upgrade Helm release
helm upgrade todo-app ./helm/todo-app -n default

# 3. Verify
kubectl get pods -n default
```

#### Check Application Health
```powershell
# Backend health
kubectl port-forward -n default svc/todo-backend 8000:8000
curl http://localhost:8000/api/v1/health

# Or use Invoke-WebRequest
Invoke-WebRequest -Uri http://localhost:8000/api/v1/health | Select-Object -ExpandProperty Content
```
