# Docker Quick Reference

## Quick Start Commands

```bash
# 1. Setup environment
cp .env.example .env
# Edit .env with your API keys

# 2. Build and start all services
docker-compose up --build -d

# 3. Check status
docker-compose ps

# 4. View logs
docker-compose logs -f
```

## Access Points

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/api/v1/docs
- **Database**: localhost:5432

## Common Commands

### Service Management
```bash
docker-compose up -d              # Start all services
docker-compose down               # Stop all services
docker-compose restart backend    # Restart specific service
docker-compose ps                 # Check service status
```

### Logs
```bash
docker-compose logs -f            # Follow all logs
docker-compose logs backend       # Backend logs only
docker-compose logs --tail=100    # Last 100 lines
```

### Database Operations
```bash
# Access database
docker-compose exec db psql -U todouser -d tododb

# Run migrations
docker-compose exec backend alembic upgrade head

# Backup database
docker-compose exec db pg_dump -U todouser tododb > backup.sql

# Restore database
docker-compose exec -T db psql -U todouser tododb < backup.sql
```

### Debugging
```bash
# Backend shell
docker-compose exec backend /bin/bash

# Frontend shell
docker-compose exec frontend /bin/sh

# Check environment variables
docker-compose exec backend env

# Rebuild specific service
docker-compose build backend
docker-compose up -d backend
```

### Cleanup
```bash
# Stop and remove containers
docker-compose down

# Remove volumes (WARNING: deletes data)
docker-compose down -v

# Remove everything including images
docker-compose down -v --rmi all
```

## Environment Variables

Required in `.env`:
- `GEMINI_API_KEY` - Your Google Gemini API key
- `SECRET_KEY` - Generate with: `openssl rand -hex 32`
- `DATABASE_URL` - Database connection string
- `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` - Database credentials

## Troubleshooting

### Port conflicts
```bash
# Change ports in docker-compose.yml
# Example: "3001:3000" instead of "3000:3000"
```

### Service won't start
```bash
docker-compose logs <service-name>
docker-compose restart <service-name>
```

### Database connection issues
```bash
docker-compose restart db
docker-compose logs db
```

### Complete reset
```bash
docker-compose down -v
docker-compose up --build
```

## Health Checks

All services include automatic health checks. Check status:
```bash
docker-compose ps
```

Healthy services show "healthy" in the status column.

For detailed setup instructions, see [DOCKER_SETUP.md](DOCKER_SETUP.md)
