# Deployment Guide

## Security Setup

1. Copy .env.docker.example to .env.docker:
   ```bash
   cp .env.docker.example .env.docker
   ```

2. Generate secure SECRET_KEY:
   ```bash
   openssl rand -hex 32
   ```

3. Update all credentials in .env.docker with real values

4. Never commit .env.docker to git!

## Deploy

```bash
docker-compose up -d
```
