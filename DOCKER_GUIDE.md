# Docker Guide for Chatbot Project

This guide explains how to run the chatbot project using Docker and Docker Compose.

## Prerequisites

- **Docker Desktop** - Download from https://www.docker.com/products/docker-desktop/
- **Docker Compose** (included with Docker Desktop)

Verify installation:
```bash
docker --version
docker-compose --version
```

## Architecture

Three services:
- **PostgreSQL Database** - Stores profiles and chat data
- **FastAPI Application** - Web service (port 8000)
- **Ollama LLM** - AI language model service

## Quick Start

### Option 1: Full Stack (with AI)
```bash
docker-compose up --build
```
- Complete functionality with AI
- Requires ~4GB RAM
- First run takes 5-10 minutes (downloads AI model)

### Option 2: Development (without AI)
```bash
docker-compose -f docker-compose.fast.yml up --build
```
- Faster startup, less memory
- AI features disabled

### Access Application
- **Web Interface**: http://localhost:8000/web
- **API Docs**: http://localhost:8000/docs

## Common Commands

### Starting Services
```bash
# Start with logs
docker-compose up --build

# Start in background
docker-compose up --build -d

# View logs
docker-compose logs -f
```

### Stopping Services
```bash
# Stop services
docker-compose down

# Stop and delete data
docker-compose down -v
```

### Management
```bash
# Restart all services
docker-compose restart

# Restart specific service
docker-compose restart app

# Check status
docker-compose ps
```

## Troubleshooting

### Port 8000 Already in Use
```bash
# Windows: Find and kill process
netstat -ano | findstr :8000
taskkill /PID <process_id> /F

# Or change port in docker-compose.yml
ports:
  - "8001:8000"
```

### Database Issues
```bash
# Check database status
docker-compose logs db

# Restart database
docker-compose restart db
```

### Out of Memory
- Ensure Docker has 4GB+ RAM allocated
- Use fast configuration: `docker-compose -f docker-compose.fast.yml up`

### AI Model Issues
```bash
# Check Ollama logs
docker-compose logs ollama

# Manual model download
docker-compose exec ollama ollama pull llama3.2:3b
```

## API Usage

### List Profiles
```bash
curl http://localhost:8000/profiles/
```

### Send Chat Message
```bash
curl -X POST "http://localhost:8000/chat/" \
     -H "Content-Type: application/json" \
     -d '{"message": "Hello!", "profile_name": "joao"}'
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `POSTGRES_DB` | chatbot | Database name |
| `POSTGRES_USER` | chatbot | Database user |
| `POSTGRES_PASSWORD` | chatbot123 | Database password |

## Production Notes

1. **Change default passwords** in docker-compose.yml
2. **Use environment files** for secrets
3. **Configure SSL** for HTTPS
4. **Set resource limits** for containers

---

For issues, check logs with `docker-compose logs -f` and consult the troubleshooting section above.