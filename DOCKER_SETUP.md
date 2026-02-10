# Docker Setup Guide

This guide will help you run the Todo application using Docker and Docker Compose.

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) (version 20.10 or higher)
- [Docker Compose](https://docs.docker.com/compose/install/) (version 2.0 or higher)

## Quick Start

### 1. Configure Environment Variables

Copy the example environment file and update it with your values:

```bash
cp .env.example .env
```

Edit `.env` and set the following required variables:

- `GEMINI_API_KEY`: Your Google Gemini API key
- `SECRET_KEY`: Generate using `openssl rand -hex 32`
- `DATABASE_URL`: Update if using external database (e.g., Neon)

### 2. Build and Start Services

Build and start all services (database, backend, frontend):

```bash
docker-compose up --build
```

Or run in detached mode (background):

```bash
docker-compose up -d --build
```

### 3. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Database**: localhost:5432

## Docker Commands

### Start Services

```bash
# Start all services
docker-compose up

# Start in background
docker-compose up -d

# Start specific service
docker-compose up frontend
```

### Stop Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (WARNING: deletes database data)
docker-compose down -v
```

### View Logs

```bash
# All services
docker-compose logs

# Follow logs in real-time
docker-compose logs -f

# Specific service
docker-compose logs backend
docker-compose logs frontend
docker-compose logs db
```

### Rebuild Services

```bash
# Rebuild all services
docker-compose build

# Rebuild specific service
docker-compose build backend

# Rebuild and restart
docker-compose up --build
```

### Execute Commands in Containers

```bash
# Backend shell
docker-compose exec backend /bin/bash

# Frontend shell
docker-compose exec frontend /bin/sh

# Database shell
docker-compose exec db psql -U todouser -d tododb

# Run migrations
docker-compose exec backend alembic upgrade head
```

## Service Details

### Database (PostgreSQL)

- **Image**: postgres:15-alpine
- **Port**: 5432
- **Volume**: postgres_data (persistent storage)
- **Health Check**: Automatic with pg_isready

### Backend (FastAPI)

- **Build**: ./backend/Dockerfile
- **Port**: 8000
- **Dependencies**: Database must be healthy
- **Health Check**: HTTP GET /health endpoint

### Frontend (Next.js)

- **Build**: ./nextjs-app/Dockerfile
- **Port**: 3000
- **Dependencies**: Backend service
- **Health Check**: HTTP GET / endpoint

## Troubleshooting

### Port Already in Use

If you get a port conflict error:

```bash
# Change ports in docker-compose.yml
# Example: "3001:3000" instead of "3000:3000"
```

### Database Connection Issues

```bash
# Check database is running
docker-compose ps db

# View database logs
docker-compose logs db

# Restart database
docker-compose restart db
```

### Backend Not Starting

```bash
# Check backend logs
docker-compose logs backend

# Verify environment variables
docker-compose exec backend env | grep DATABASE_URL

# Restart backend
docker-compose restart backend
```

### Frontend Build Errors

```bash
# Check frontend logs
docker-compose logs frontend

# Rebuild frontend
docker-compose build frontend

# Clear Next.js cache
docker-compose exec frontend rm -rf .next
```

### Reset Everything

To completely reset the application:

```bash
# Stop and remove containers, networks, and volumes
docker-compose down -v

# Remove images
docker-compose down --rmi all

# Rebuild from scratch
docker-compose up --build
```

## Production Deployment

### Security Considerations

1. **Change default credentials** in `.env`
2. **Use strong SECRET_KEY**: `openssl rand -hex 32`
3. **Set ENVIRONMENT=production**
4. **Use external database** (e.g., Neon, AWS RDS)
5. **Enable HTTPS** with reverse proxy (nginx, Traefik)

### Using External Database

Update `.env`:

```env
DATABASE_URL=postgresql://user:password@external-host:5432/dbname
```

Comment out the `db` service in `docker-compose.yml` and remove database dependencies.

### Environment-Specific Configurations

Create separate compose files:

```bash
# Development
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

# Production
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up
```

## Health Checks

All services include health checks:

```bash
# Check service health
docker-compose ps

# Healthy services show "healthy" status
```

## Volumes

Persistent data is stored in Docker volumes:

- `postgres_data`: Database files
- `backend_logs`: Application logs

### Backup Database

```bash
# Create backup
docker-compose exec db pg_dump -U todouser tododb > backup.sql

# Restore backup
docker-compose exec -T db psql -U todouser tododb < backup.sql
```

## Networking

All services communicate via the `todo-network` bridge network:

- Services can reference each other by service name
- Frontend → Backend: `http://backend:8000`
- Backend → Database: `postgresql://todouser:password@db:5432/tododb`

## Next Steps

1. Run database migrations: `docker-compose exec backend alembic upgrade head`
2. Create a test user via API or CLI
3. Access the frontend at http://localhost:3000
4. Explore the API documentation at http://localhost:8000/docs

## Support

For issues or questions, check the logs first:

```bash
docker-compose logs -f
```

Then refer to the main README.md or project documentation.
