# Q-IDS Dashboard Deployment Guide

## Local Development Setup

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm or yarn package manager
- Git

### Installation Steps

#### 1. Clone/Navigate to Project
```bash
cd d:\Projects\Q-IDS\dashboard
```

#### 2. Install Backend Dependencies
```bash
cd backend
pip install -r requirements.txt
cd ..
```

#### 3. Install Frontend Dependencies
```bash
cd frontend
npm install
cd ..
```

### Running Locally

#### Option A: Two Terminal Windows (Recommended)

**Terminal 1 - Backend:**
```bash
cd dashboard\backend
python main.py
```

**Terminal 2 - Frontend:**
```bash
cd dashboard\frontend
npm run dev
```

Access at: `http://localhost:3000`

#### Option B: Single Terminal with Background Processes (Windows PowerShell)

```powershell
# Terminal 1
cd dashboard\backend
Start-Process python main.py

# Terminal 2
cd dashboard\frontend
Start-Process npm run dev

# Dashboard available at http://localhost:3000
```

### Verification Checklist

- [ ] Backend running on `http://localhost:8000`
- [ ] API docs available at `http://localhost:8000/docs`
- [ ] Frontend dev server on `http://localhost:3000`
- [ ] Dashboard loads without errors
- [ ] Alerts table shows data (may need to wait 5 seconds)
- [ ] Charts display correctly
- [ ] Can navigate between all pages

## Docker Deployment

### Build Docker Images

#### Backend Dockerfile
Create `dashboard/backend/Dockerfile`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### Frontend Dockerfile
Create `dashboard/frontend/Dockerfile`:
```dockerfile
FROM node:18-alpine AS builder

WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:18-alpine
WORKDIR /app
COPY --from=builder /app/dist ./dist
COPY --from=builder /app/package*.json ./

EXPOSE 3000
CMD ["npm", "run", "preview"]
```

### Docker Compose
Create `docker-compose.yml` in project root:
```yaml
version: '3.8'

services:
  backend:
    build:
      context: ./dashboard/backend
    ports:
      - "8000:8000"
    environment:
      - PYTHONUNBUFFERED=1
    networks:
      - q-ids-network

  frontend:
    build:
      context: ./dashboard/frontend
    ports:
      - "3000:3000"
    environment:
      - VITE_API_URL=http://backend:8000
    depends_on:
      - backend
    networks:
      - q-ids-network

networks:
  q-ids-network:
    driver: bridge
```

### Build and Run with Docker Compose
```bash
# Build images
docker-compose build

# Run containers
docker-compose up

# Access dashboard at http://localhost:3000
```

## Production Deployment

### Server Requirements
- **CPU:** 2+ cores (4 recommended)
- **Memory:** 4GB+ RAM
- **Storage:** 10GB+ for logs and data
- **Network:** 1Gbps connection recommended
- **OS:** Linux (Ubuntu 20.04+ recommended)

### Using Gunicorn for Production

Install production dependencies:
```bash
cd dashboard/backend
pip install gunicorn
```

Run with Gunicorn:
```bash
gunicorn -w 4 -b 0.0.0.0:8000 --access-logfile - --error-logfile - main:app
```

### Using PM2 for Node/Frontend

```bash
# Install PM2 globally
npm install -g pm2

# Create ecosystem.config.js
cat > ecosystem.config.js << 'EOF'
module.exports = {
  apps: [
    {
      name: 'q-ids-backend',
      script: 'python',
      args: 'dashboard/backend/main.py',
      instances: 4,
      exec_mode: 'cluster'
    },
    {
      name: 'q-ids-frontend',
      script: 'npm',
      args: 'run dev',
      cwd: './dashboard/frontend',
      instances: 1
    }
  ]
};
EOF

# Start with PM2
pm2 start ecosystem.config.js
pm2 save
pm2 startup
```

### Nginx Reverse Proxy

Create `/etc/nginx/sites-available/q-ids`:
```nginx
upstream backend {
    server localhost:8000;
}

upstream frontend {
    server localhost:3000;
}

server {
    listen 80;
    server_name q-ids.example.com;

    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name q-ids.example.com;

    ssl_certificate /etc/ssl/certs/q-ids.crt;
    ssl_certificate_key /etc/ssl/private/q-ids.key;

    # Frontend
    location / {
        proxy_pass http://frontend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    # Backend API
    location /api/ {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # WebSocket
    location /ws/ {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # API Docs
    location /docs {
        proxy_pass http://backend;
    }

    location /redoc {
        proxy_pass http://backend;
    }
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/q-ids /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### SSL Certificates with Let's Encrypt

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot certonly --nginx -d q-ids.example.com
```

## Environment Variables

### Backend (.env)
```
DEBUG=False
LOG_LEVEL=INFO
CORS_ORIGINS=https://q-ids.example.com
DATABASE_URL=postgresql://user:password@localhost/q_ids
REDIS_URL=redis://localhost:6379
SECRET_KEY=your-secret-key-here
```

### Frontend (.env)
```
VITE_API_URL=https://q-ids.example.com/api
VITE_WS_URL=wss://q-ids.example.com/ws
```

## Database Integration (PostgreSQL)

### Install PostgreSQL
```bash
sudo apt install postgresql postgresql-contrib
sudo -u postgres psql
```

### Create Database
```sql
CREATE DATABASE q_ids;
CREATE USER q_ids_user WITH PASSWORD 'secure_password';
ALTER ROLE q_ids_user SET client_encoding TO 'utf8';
ALTER ROLE q_ids_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE q_ids_user SET default_transaction_deferrable TO on;
ALTER ROLE q_ids_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE q_ids TO q_ids_user;
```

### Connect Backend to Database

Install dependencies:
```bash
pip install sqlalchemy psycopg2-binary alembic
```

Create models (in `backend/models.py`):
```python
from sqlalchemy import Column, String, DateTime, Float, Integer, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class AlertRecord(Base):
    __tablename__ = "alerts"
    
    id = Column(String, primary_key=True)
    timestamp = Column(DateTime)
    source_ip = Column(String)
    dest_ip = Column(String)
    attack_type = Column(String)
    severity = Column(String)
    confidence = Column(Float)
```

## Monitoring and Logging

### Application Logs

Modify backend to log to file:
```python
import logging.handlers

log_handler = logging.handlers.RotatingFileHandler(
    'logs/q-ids.log',
    maxBytes=10485760,  # 10MB
    backupCount=10
)
```

### System Monitoring

Install Prometheus exporter:
```bash
pip install prometheus-client
```

Monitor with Grafana:
```bash
docker run -d \
  -p 3001:3000 \
  --name=grafana \
  grafana/grafana
```

### Health Check Endpoint

```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "backend": "up",
            "quantum_simulator": "ready",
            "database": check_db_connection()
        }
    }
```

## Performance Tuning

### Backend Optimization
```python
# In main.py
app = FastAPI(
    title="Q-IDS Dashboard API",
    docs_url="/api/docs",  # Optional: expose docs
    openapi_url="/api/openapi.json"
)

# Use uvicorn with workers
# uvicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

### Frontend Build Optimization
```bash
cd dashboard/frontend

# Enable tree-shaking and minification
npm run build

# Check bundle size
npm install -g webpack-bundle-analyzer
```

### Database Indexing
```sql
-- Create indexes for faster queries
CREATE INDEX idx_alerts_timestamp ON alerts(timestamp DESC);
CREATE INDEX idx_alerts_severity ON alerts(severity);
CREATE INDEX idx_alerts_source_ip ON alerts(source_ip);
```

## Backup and Recovery

### Automated Backups
```bash
#!/bin/bash
# backup.sh
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
pg_dump q_ids > /backup/q_ids_$TIMESTAMP.sql
gzip /backup/q_ids_$TIMESTAMP.sql

# Keep only last 30 days
find /backup -name "q_ids_*.sql.gz" -mtime +30 -delete
```

Schedule with cron:
```bash
0 2 * * * /path/to/backup.sh  # Daily at 2 AM
```

## Troubleshooting Production Issues

### Backend Won't Start
```bash
# Check logs
tail -f logs/q-ids.log

# Verify dependencies
pip list | grep -E "fastapi|uvicorn|pydantic"

# Test imports
python -c "from main import app; print(app)"
```

### High CPU Usage
```bash
# Check process
ps aux | grep main.py

# Limit workers
gunicorn -w 2 ...  # Reduce worker count
```

### WebSocket Connection Issues
```bash
# Check firewall
sudo ufw allow 8000/tcp
sudo ufw allow 443/tcp

# Test WebSocket
wscat -c ws://localhost:8000/ws/live
```

### Database Connection Timeouts
```bash
# Check PostgreSQL status
systemctl status postgresql

# Increase connection limit in postgresql.conf
max_connections = 200
```

## Security Hardening Checklist

- [ ] Enable HTTPS/WSS with valid certificates
- [ ] Implement JWT authentication
- [ ] Set strong database passwords
- [ ] Enable firewall rules
- [ ] Regular security updates (`apt upgrade`)
- [ ] Disable debug mode in production
- [ ] Set strong SECRET_KEY
- [ ] Enable CORS whitelist (not `*`)
- [ ] Rate limiting on API endpoints
- [ ] SQL injection prevention (use ORM)
- [ ] XSS prevention (React automatic escaping)
- [ ] CSRF tokens for state-changing requests
- [ ] Regular log review and alerting
- [ ] Implement intrusion detection itself!

## Maintenance Tasks

### Weekly
- Review application logs
- Check disk space
- Monitor CPU/memory usage
- Test backup restoration

### Monthly
- Security updates
- Database optimization
- Performance analysis
- Capacity planning

### Quarterly
- Major version updates
- Security audit
- Disaster recovery drill
- User feedback review

---

**Deployment Guide v1.0**  
**Last Updated:** December 2025
