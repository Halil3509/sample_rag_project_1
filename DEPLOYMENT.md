# Deployment Guide

This guide covers deploying the Agentic RAG System in different environments.

## Local Development (Current Setup)

Already configured in `docker-compose.yml`. See README.md for setup instructions.

## Production Deployment

### Prerequisites

- Docker & Docker Compose
- 16GB RAM minimum (production workload)
- 50GB disk space
- HTTPS/TLS certificates
- Domain name (optional)

### Production Configuration

1. **Create production environment file**:

```bash
cp .env .env.production
```

2. **Update `.env.production` with production settings**:

```bash
# Use strong passwords
POSTGRES_PASSWORD=<strong-random-password>

# Production LLM (larger model)
LLM_MODEL=llama3.1:8b

# Increase resources
TOP_K_RETRIEVAL=30
CHUNK_SIZE=768

# Add monitoring
PHOENIX_PROJECT_NAME=agentic-rag-production
```

3. **Update `docker-compose.yml` for production**:

```yaml
# Add resource limits
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: '4'
          memory: 8G
        reservations:
          cpus: '2'
          memory: 4G
    restart: always
    
  postgres:
    deploy:
      resources:
        limits:
          memory: 4G
    volumes:
      - /data/postgres:/var/lib/postgresql/data
    restart: always
```

4. **Add reverse proxy (Nginx)**:

```nginx
# /etc/nginx/sites-available/rag-api
server {
    listen 80;
    server_name api.yourdomain.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

5. **Enable HTTPS with Let's Encrypt**:

```bash
sudo certbot --nginx -d api.yourdomain.com
```

### Security Hardening

1. **Add authentication** (API keys):

```python
# backend/api/auth.py
from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader

api_key_header = APIKeyHeader(name="X-API-Key")

async def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key not in VALID_API_KEYS:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return api_key
```

2. **Enable rate limiting**:

```python
# backend/main.py
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/v1/chat/completions")
@limiter.limit("10/minute")
async def chat_completions(...):
    ...
```

3. **Network isolation**:

```yaml
# docker-compose.yml
networks:
  frontend:
    internal: false  # Exposed to internet
  backend:
    internal: true   # Internal only
    
services:
  backend:
    networks:
      - frontend
      - backend
  postgres:
    networks:
      - backend  # Not accessible from internet
```

4. **Secrets management**:

```bash
# Use Docker secrets or environment-specific secrets
docker secret create postgres_password /path/to/password.txt
```

## Cloud Deployment

### AWS Deployment

**Architecture**:
```
Internet → ALB → ECS Fargate (Backend) → RDS PostgreSQL
                                        → EC2 (Ollama GPU)
```

**Steps**:

1. **Create RDS PostgreSQL instance**:
```bash
aws rds create-db-instance \
  --db-instance-identifier rag-postgres \
  --db-instance-class db.t3.medium \
  --engine postgres \
  --allocated-storage 50 \
  --master-username raguser \
  --master-user-password <password>
```

2. **Deploy backend to ECS**:
```bash
# Build and push image
docker build -t rag-backend ./backend
docker tag rag-backend:latest <account>.dkr.ecr.us-east-1.amazonaws.com/rag-backend:latest
docker push <account>.dkr.ecr.us-east-1.amazonaws.com/rag-backend:latest

# Create ECS task definition and service
aws ecs create-task-definition --cli-input-json file://task-definition.json
aws ecs create-service --cli-input-json file://service.json
```

3. **Deploy Ollama on GPU EC2**:
```bash
# Launch g4dn.xlarge instance
aws ec2 run-instances \
  --image-id ami-xxx \
  --instance-type g4dn.xlarge \
  --key-name your-key

# Install NVIDIA drivers and Docker
# Run Ollama container with GPU
```

### Google Cloud Platform

**Architecture**:
```
Internet → Cloud Load Balancer → GKE (Backend) → Cloud SQL PostgreSQL
                                                → GCE with GPU (Ollama)
```

**Deploy with Kubernetes**:

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: rag-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: rag-backend
  template:
    metadata:
      labels:
        app: rag-backend
    spec:
      containers:
      - name: backend
        image: gcr.io/your-project/rag-backend:latest
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: url
        resources:
          requests:
            memory: "4Gi"
            cpu: "2"
          limits:
            memory: "8Gi"
            cpu: "4"
```

### Azure Deployment

**Architecture**:
```
Internet → App Gateway → AKS (Backend) → Azure Database for PostgreSQL
                                        → VM with GPU (Ollama)
```

## Kubernetes Deployment (Generic)

### Prerequisites
- Kubernetes cluster (1.20+)
- kubectl configured
- Helm (optional)

### Deployment Steps

1. **Create namespace**:
```bash
kubectl create namespace rag-system
```

2. **Deploy PostgreSQL** (using Helm):
```bash
helm repo add bitnami https://charts.bitnami.com/bitnami
helm install postgres bitnami/postgresql \
  --namespace rag-system \
  --set auth.username=raguser \
  --set auth.password=ragpassword \
  --set auth.database=ragdb
```

3. **Deploy backend**:
```bash
kubectl apply -f k8s/backend-deployment.yaml
kubectl apply -f k8s/backend-service.yaml
```

4. **Deploy ingress**:
```bash
kubectl apply -f k8s/ingress.yaml
```

### Scaling

**Horizontal Pod Autoscaler**:
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: rag-backend-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: rag-backend
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

## Monitoring & Observability

### Prometheus + Grafana

1. **Install Prometheus**:
```bash
helm install prometheus prometheus-community/prometheus
```

2. **Install Grafana**:
```bash
helm install grafana grafana/grafana
```

3. **Add metrics to backend**:
```python
from prometheus_client import Counter, Histogram

request_count = Counter('rag_requests_total', 'Total requests')
request_duration = Histogram('rag_request_duration_seconds', 'Request duration')
```

### Logging

**ELK Stack** (Elasticsearch, Logstash, Kibana):

```yaml
# k8s/filebeat-configmap.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: filebeat-config
data:
  filebeat.yml: |-
    filebeat.inputs:
    - type: container
      paths:
        - /var/log/containers/*rag-backend*.log
    output.elasticsearch:
      hosts: ["elasticsearch:9200"]
```

## Backup & Disaster Recovery

### PostgreSQL Backups

**Automated backups**:
```bash
# Daily backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups/postgres"
docker exec rag_postgres pg_dump -U raguser ragdb > $BACKUP_DIR/backup_$DATE.sql
# Compress and upload to S3
gzip $BACKUP_DIR/backup_$DATE.sql
aws s3 cp $BACKUP_DIR/backup_$DATE.sql.gz s3://your-backup-bucket/
```

**Restore**:
```bash
gunzip backup.sql.gz
docker exec -i rag_postgres psql -U raguser ragdb < backup.sql
```

### Vector Store Backups

```bash
# Export vectors to JSON
docker exec rag_postgres pg_dump -U raguser -t document_embeddings ragdb > vectors.sql
```

## Performance Tuning

### PostgreSQL Optimization

```sql
-- Update postgresql.conf
shared_buffers = 4GB
effective_cache_size = 12GB
work_mem = 128MB
maintenance_work_mem = 1GB

-- Create optimal indexes
CREATE INDEX CONCURRENTLY idx_embedding_cosine 
ON document_embeddings 
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);
```

### Backend Optimization

1. **Connection pooling**:
```python
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=40
)
```

2. **Caching**:
```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_embeddings(text: str):
    return embed_model.encode(text)
```

3. **Async operations**:
```python
import asyncio

async def parallel_retrieval(queries: List[str]):
    tasks = [retrieve(q) for q in queries]
    return await asyncio.gather(*tasks)
```

## Cost Optimization

### Resource Sizing

| Component | Development | Production | High-Scale |
|-----------|-------------|------------|------------|
| Backend CPU | 1 core | 2-4 cores | 8+ cores |
| Backend RAM | 2GB | 4-8GB | 16GB+ |
| PostgreSQL | 1GB | 4GB | 16GB+ |
| Ollama | 4GB | 8GB | 16GB+ GPU |

### Cost Reduction Strategies

1. **Use spot instances** for non-critical workloads
2. **Auto-scaling** to match demand
3. **Compress embeddings** (quantization)
4. **Cache frequent queries**
5. **Use smaller models** when appropriate

## Health Checks & Alerts

### Kubernetes Health Probes

```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 30
  periodSeconds: 10

readinessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 5
  periodSeconds: 5
```

### Alerting Rules (Prometheus)

```yaml
groups:
- name: rag_alerts
  rules:
  - alert: HighErrorRate
    expr: rate(rag_errors_total[5m]) > 0.05
    annotations:
      summary: "High error rate detected"
  
  - alert: HighLatency
    expr: histogram_quantile(0.95, rag_request_duration_seconds) > 5
    annotations:
      summary: "95th percentile latency > 5s"
```

## Troubleshooting Production Issues

### Common Issues

1. **High latency**:
   - Check PostgreSQL slow queries
   - Profile LLM inference time
   - Review network latency

2. **Memory leaks**:
   - Monitor memory over time
   - Check for unclosed connections
   - Review model loading/unloading

3. **Database connection exhaustion**:
   - Increase connection pool size
   - Check for connection leaks
   - Add connection timeouts

### Debug Mode

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
docker-compose restart backend

# View detailed logs
docker-compose logs -f backend
```

---

**For production deployment assistance, consult with DevOps engineers and follow your organization's deployment procedures.**

