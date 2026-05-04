# Multi-Agent Code Analyzer - Build & Deployment Guide

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Git
- API keys (Groq or OpenAI)

### Local Development Build
```bash
# Clone and setup
git clone <repository-url>
cd Multi-Agent-Code-Analyser

# Make build script executable (Linux/Mac)
chmod +x build.sh

# Run build script
./build.sh
```

### Docker Build
```bash
# Build image
docker build -t multi-agent-code-analyzer:latest .

# Run with docker-compose
docker-compose up -d
```

## 📦 Build Artifacts

### Docker Image
- **Image Name**: `multi-agent-code-analyzer:latest`
- **Base Image**: `python:3.11-slim`
- **Size**: ~200MB (compressed)
- **Health Check**: Built-in HTTP health endpoint

### Configuration Files
- `Dockerfile` - Production container definition
- `docker-compose.yml` - Multi-service orchestration
- `nginx.conf` - Reverse proxy configuration
- `build.sh` - Automated build script
- `production.env` - Production environment template

## 🔧 Environment Configuration

### Required Environment Variables
```bash
# LLM Provider (choose one)
LLM_PROVIDER=groq                    # or "openai"
GROQ_API_KEY=your_groq_key          # Required for Groq
GROQ_MODEL=llama-3.3-70b-versatile  # Groq model
OPENAI_API_KEY=your_openai_key        # Required for OpenAI
OPENAI_MODEL=gpt-4o-mini             # OpenAI model

# Optional
GITHUB_TOKEN=your_github_token         # For private repos
APP_HOST=0.0.0.0                    # Server host
APP_PORT=8000                         # Server port
DB_PATH=/app/data/agentops.db          # Database path
```

### Production Security Settings
```bash
# CORS Origins (comma-separated)
CORS_ORIGINS=https://yourdomain.com

# Logging
LOG_LEVEL=INFO

# Performance
MAX_WORKERS=4
WORKER_TIMEOUT=120
```

## 🌐 Deployment Options

### 1. Development Deployment
```bash
# Simple development setup
docker-compose up -d

# Access application
http://localhost:8000
```

### 2. Production Deployment with SSL
```bash
# Production with nginx reverse proxy
docker-compose --profile production up -d

# Place SSL certificates
./ssl/cert.pem
./ssl/key.pem

# Configure domain in nginx.conf
```

### 3. Cloud Deployment

#### AWS ECS
```bash
# Push to ECR
aws ecr get-login-password --region us-west-2 | docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-west-2.amazonaws.com
docker tag multi-agent-code-analyzer:latest 123456789012.dkr.ecr.us-west-2.amazonaws.com/multi-agent-analyzer:latest
docker push 123456789012.dkr.ecr.us-west-2.amazonaws.com/multi-agent-analyzer:latest
```

#### Google Cloud Run
```bash
# Build and push
gcloud builds submit --tag gcr.io/PROJECT-ID/multi-agent-analyzer
gcloud run deploy --image gcr.io/PROJECT-ID/multi-agent-analyzer --platform managed
```

#### Azure Container Instances
```bash
# Create resource group
az group create --name multi-agent-analyzer --location eastus

# Deploy container
az container create \
  --resource-group multi-agent-analyzer \
  --name multi-agent-analyzer \
  --image multi-agent-code-analyzer:latest \
  --ports 8000 \
  --environment-variables GROQ_API_KEY=$GROQ_API_KEY LLM_PROVIDER=groq
```

## 🔒 Security Configuration

### SSL/TLS Setup
1. Obtain SSL certificates (Let's Encrypt recommended)
2. Place certificates in `./ssl/` directory
3. Uncomment HTTPS section in `nginx.conf`
4. Update domain name in nginx configuration

### API Key Management
- Never commit API keys to version control
- Use environment variables or secret management
- Rotate keys regularly
- Monitor API usage and costs

### Network Security
- Configure firewall rules
- Use VPN for remote access
- Implement rate limiting
- Enable access logging

## 📊 Monitoring & Logging

### Health Checks
```bash
# Application health
curl http://localhost:8000/api/health

# Container health
docker-compose ps
docker logs multi-agent-analyzer
```

### Log Management
```bash
# View application logs
docker-compose logs -f multi-agent-analyzer

# Rotate logs (add to crontab)
0 0 * * * docker system prune -f
```

### Performance Monitoring
- Monitor response times
- Track memory usage
- Monitor database size
- Set up alerts for errors

## 🔄 CI/CD Pipeline

### GitHub Actions (Included)
- **Triggers**: Push to main/develop, Pull Requests
- **Jobs**: Test, Security Scan, Build, Deploy
- **Registry**: GitHub Container Registry
- **Environments**: Staging (develop), Production (main)

### Manual Deployment Steps
```bash
# 1. Test changes
pytest tests/

# 2. Build image
docker build -t multi-agent-code-analyzer:latest .

# 3. Run integration tests
docker-compose -f docker-compose.test.yml up --abort-on-container-exit

# 4. Deploy to staging
docker-compose --profile staging up -d

# 5. Deploy to production
docker-compose --profile production up -d
```

## 🐛 Troubleshooting

### Common Issues

#### Container Won't Start
```bash
# Check logs
docker-compose logs multi-agent-analyzer

# Common causes:
# - Missing .env file
# - Invalid API keys
# - Port conflicts
```

#### API Key Errors
```bash
# Verify API key format
curl -H "Authorization: Bearer $GROQ_API_KEY" https://api.groq.com/v1/models

# Check environment variables
docker-compose exec multi-agent-analyzer env | grep API
```

#### Performance Issues
```bash
# Monitor resource usage
docker stats

# Optimize database
sqlite3 /app/data/agentops.db "VACUUM;"

# Clear old tasks
sqlite3 /app/data/agentops.db "DELETE FROM tasks WHERE created_at < datetime('now', '-7 days');"
```

## 📈 Scaling Considerations

### Horizontal Scaling
```yaml
# docker-compose.yml (production)
services:
  multi-agent-analyzer:
    deploy:
      replicas: 3
    environment:
      - DB_PATH=/shared/data/agentops.db
```

### Database Scaling
- Consider PostgreSQL for high-load scenarios
- Implement connection pooling
- Add read replicas for analytics
- Set up automated backups

### Load Balancing
- Use nginx upstream configuration
- Implement health checks
- Configure SSL termination
- Set up session persistence

## 📚 Additional Resources

### Documentation
- [API Documentation](http://localhost:8000/docs)
- [Technical Guide](./Updated_Documentation.md)
- [Demo Presentation](./Multi-Agent_Code_Analyzer_Demo_Presentation.md)

### Support
- GitHub Issues: Report bugs and feature requests
- Health Check: `/api/health` endpoint
- Debug Info: `/api/debug/llm` endpoint

---

**Build Status**: ✅ Production Ready  
**Last Updated**: Based on source code analysis  
**Version**: 1.0.0
