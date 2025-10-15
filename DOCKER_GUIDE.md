# Docker Guide for Chatbot Project

This guide explains how to run the chatbot project using Docker and Docker Compose.

## Prerequisites

- **Docker Desktop** - Download from https://www.docker.com/products/docker-desktop/
- **Docker Compose** (included with Docker Desktop)
- **Google API Key** - For Gemini AI integration

Verify installation:
```bash
docker --version
docker-compose --version
```

## Architecture

Two services:
- **PostgreSQL Database** - Stores profiles and chat data
- **FastAPI Application** - Web service (port 8000) with Gemini AI integration

## Environment Setup

**O arquivo `.env` já está configurado no projeto com as variáveis de ambiente necessárias.**

## Quick Start

### Run the Complete Stack
```bash
docker-compose up --build
```
- Complete functionality with Gemini AI
- Requires Google API Key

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
docker-compose restart chatbot_app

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
- Ensure Docker has adequate RAM allocated

### API Configuration Issues
- Verify GOOGLE_API_KEY environment variable is set
- Check application logs: `docker-compose logs chatbot_app`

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
| `POSTGRES_DB` | digital_twin | Database name |
| `POSTGRES_USER` | chatbot_user | Database user |
| `POSTGRES_PASSWORD` | chatbot_user | Database password |
| `GOOGLE_API_KEY` | - | Google Gemini API Key (required) |

## Production Notes

1. **Change default passwords** in docker-compose.yml
2. **Update API keys** in the `.env` file as needed
3. **Configure SSL** for HTTPS
4. **Set resource limits** for containers

---

For issues, check logs with `docker-compose logs -f` and consult the troubleshooting section above.