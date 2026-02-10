# Todo App Helm Chart

A Helm chart for deploying the Todo AI Chatbot application to Kubernetes/Minikube.

## Overview

This chart deploys a 3-tier application:
- **Frontend**: Next.js web application (NodePort)
- **Backend**: FastAPI with Gemini AI chatbot (ClusterIP)
- **Database**: PostgreSQL with persistent storage (StatefulSet)

## Prerequisites

- Kubernetes 1.19+
- Helm 3.0+
- Minikube (for local deployment)
- Docker images built and available

## Installation

### Quick Install

```bash
# Create secrets first
kubectl create secret generic todo-secrets \
  --from-literal=gemini-api-key=YOUR_KEY \
  --from-literal=secret-key=YOUR_SECRET \
  --from-literal=postgres-password=YOUR_PASSWORD

# Install chart
helm install todo-app . --set secrets.useExisting=true
```

### Custom Values

```bash
helm install todo-app . -f custom-values.yaml
```

## Configuration

### Key Values

| Parameter | Description | Default |
|-----------|-------------|---------|
| `backend.replicaCount` | Number of backend pods | `1` |
| `backend.image.repository` | Backend image | `todo-backend` |
| `backend.image.tag` | Backend image tag | `latest` |
| `backend.resources.requests.cpu` | Backend CPU request | `250m` |
| `backend.resources.requests.memory` | Backend memory request | `512Mi` |
| `frontend.replicaCount` | Number of frontend pods | `1` |
| `frontend.image.repository` | Frontend image | `todo-frontend` |
| `frontend.service.nodePort` | Frontend NodePort | `30080` |
| `database.persistence.enabled` | Enable DB persistence | `true` |
| `database.persistence.size` | PVC size | `5Gi` |
| `secrets.useExisting` | Use existing secret | `false` |

See [values.yaml](values.yaml) for all options.

## Secrets

### Option 1: Helm Values (Not Recommended for Production)

```bash
helm install todo-app . \
  --set secrets.geminiApiKey=YOUR_KEY \
  --set secrets.secretKey=YOUR_SECRET \
  --set secrets.postgresPassword=YOUR_PASSWORD
```

### Option 2: Pre-create Secret (Recommended)

```bash
kubectl create secret generic todo-secrets \
  --from-literal=gemini-api-key=YOUR_KEY \
  --from-literal=secret-key=YOUR_SECRET \
  --from-literal=postgres-password=YOUR_PASSWORD

helm install todo-app . --set secrets.useExisting=true
```

## Accessing the Application

### Get Application URL

```bash
# Get Minikube IP
minikube ip

# Get NodePort
kubectl get svc todo-frontend -o jsonpath='{.spec.ports[0].nodePort}'

# Access: http://<minikube-ip>:<nodeport>
```

### Quick Access (Minikube)

```bash
minikube service todo-frontend
```

## Upgrading

```bash
helm upgrade todo-app .
```

## Uninstalling

```bash
helm uninstall todo-app

# Optionally delete PVC
kubectl delete pvc todo-db-pvc
```

## Troubleshooting

### View Logs

```bash
# Backend
kubectl logs -l app=todo-backend

# Frontend
kubectl logs -l app=todo-frontend

# Database
kubectl logs -l app=todo-db
```

### Check Pod Status

```bash
kubectl get pods
kubectl describe pod <pod-name>
```

### Common Issues

**Pods in Pending state**
- Check PVC is bound: `kubectl get pvc`
- Check node resources: `kubectl describe nodes`

**ImagePullBackOff**
- Verify images exist: `docker images | grep todo`
- Ensure using Minikube's Docker: `eval $(minikube docker-env)`

**Database connection errors**
- Check database pod is ready: `kubectl get pods -l app=todo-db`
- Verify secret exists: `kubectl get secret todo-secrets`

## Chart Structure

```
todo-app/
├── Chart.yaml              # Chart metadata
├── values.yaml             # Default configuration
├── README.md              # This file
└── templates/
    ├── configmap.yaml     # Application configuration
    ├── secret.yaml        # Sensitive data
    ├── pvc.yaml          # Database storage
    ├── statefulset-db.yaml    # PostgreSQL
    ├── service-db.yaml        # Database service
    ├── deployment-backend.yaml # FastAPI backend
    ├── service-backend.yaml    # Backend service
    ├── deployment-frontend.yaml # Next.js frontend
    └── service-frontend.yaml    # Frontend service
```

## Resources Created

- 1 ConfigMap (`todo-config`)
- 1 Secret (`todo-secrets`)
- 1 PersistentVolumeClaim (`todo-db-pvc`)
- 1 StatefulSet (`todo-db`)
- 2 Deployments (`todo-backend`, `todo-frontend`)
- 3 Services (`todo-db`, `todo-backend`, `todo-frontend`)

## Health Checks

All services include health checks:
- **Database**: `pg_isready` command
- **Backend**: HTTP GET `/api/v1/health`
- **Frontend**: HTTP GET `/`

## Persistence

Database data is persisted using a PersistentVolumeClaim:
- Default size: 5Gi
- Storage class: `standard` (Minikube default)
- Access mode: ReadWriteOnce

To disable persistence:
```bash
helm install todo-app . --set database.persistence.enabled=false
```

## Security

- Secrets are base64 encoded in Kubernetes
- Database credentials from Secrets
- JWT secret for authentication
- Gemini API key for AI chatbot

## Support

For detailed deployment instructions, see [DEPLOYMENT.md](../../DEPLOYMENT.md)

For kubectl helpers, see [K8S_HELPERS.md](../../K8S_HELPERS.md)
