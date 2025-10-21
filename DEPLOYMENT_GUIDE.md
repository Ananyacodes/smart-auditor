# Smart Auditor - Deployment Guide

## Deployment Options

### Option 1: Local Development (Quickest)
Best for: Testing, development, single-user scenarios

### Option 2: Docker Compose (Recommended for small teams)
Best for: Small teams, staging environments, easy setup

### Option 3: Kubernetes (Production)
Best for: Production, high availability, auto-scaling

---

## Option 1: Local Development Deployment

### Step 1: Setup Python Audit Engine
```powershell
cd audit-engine
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Start Audit Engine
```powershell
python app.py
# Service runs on http://localhost:5000
```

### Step 3: Setup Spring Boot Backend
Open a new terminal:
```powershell
cd backend-spring
.\mvnw.cmd clean package
.\mvnw.cmd spring-boot:run
# Service runs on http://localhost:8080
```

### Step 4: (Optional) Setup Redis for Caching
Open a new terminal:
```powershell
docker run -d -p 6379:6379 redis:7-alpine
# Or install Redis locally
```

Update audit engine environment:
```powershell
$env:USE_REDIS="true"
$env:REDIS_HOST="localhost"
$env:REDIS_PORT="6379"
python app.py
```

### Access Points
- **Python API**: http://localhost:5000
- **Spring API**: http://localhost:8080/api
- **API Key**: `your-secure-api-key-here` (set in ApiKeyAuthConfig.java)

---

## Option 2: Docker Compose Deployment

### Prerequisites
- Docker Desktop installed
- Docker Compose available

### Step 1: Build Images
```powershell
cd smart-auditor
docker-compose build
```

### Step 2: Start All Services
```powershell
docker-compose up -d
```

### Step 3: Verify Services
```powershell
# Check all containers are running
docker-compose ps

# Expected output:
# NAME                                    STATUS
# smart-auditor-audit-engine-1            Up
# smart-auditor-backend-spring-1          Up
# smart-auditor-redis-1                   Up
```

### Step 4: View Logs
```powershell
docker-compose logs -f
```

### Step 5: Test Deployment
```powershell
# Test audit engine
curl http://localhost:5000/

# Test backend with authentication
curl -X POST http://localhost:8080/api/analyze `
  -H "Content-Type: application/json" `
  -H "X-API-Key: your-secure-api-key-here" `
  -d '{\"code\": \"pragma solidity ^0.8.0; contract Test {}\"}'
```

### Managing the Deployment

#### Stop services
```powershell
docker-compose stop
```

#### Start services
```powershell
docker-compose start
```

#### Restart a specific service
```powershell
docker-compose restart audit-engine
```

#### View logs for specific service
```powershell
docker-compose logs -f audit-engine
```

#### Rebuild after code changes
```powershell
docker-compose down
docker-compose up -d --build
```

#### Scale services
```powershell
docker-compose up -d --scale audit-engine=3
```

---

## Option 3: Kubernetes Deployment

### Prerequisites
- Kubernetes cluster (minikube, Docker Desktop, or cloud provider)
- kubectl configured
- Docker images pushed to a registry

### Step 1: Build and Push Docker Images

```powershell
# Build images
cd audit-engine
docker build -t your-registry/smart-auditor-audit-engine:latest .

cd ../backend-spring
docker build -t your-registry/smart-auditor-backend:latest .

# Push to registry
docker push your-registry/smart-auditor-audit-engine:latest
docker push your-registry/smart-auditor-backend:latest
```

### Step 2: Update k8s-deployment.yml

Edit `k8s-deployment.yml` and replace:
```yaml
image: smart-auditor/audit-engine:latest
```
with:
```yaml
image: your-registry/smart-auditor-audit-engine:latest
```

Do the same for backend-spring.

### Step 3: Deploy to Kubernetes

```powershell
kubectl apply -f k8s-deployment.yml
```

### Step 4: Verify Deployment

```powershell
# Check pods
kubectl get pods

# Expected output:
# NAME                              READY   STATUS    RESTARTS   AGE
# audit-engine-xxxxxxxxx-xxxxx      1/1     Running   0          1m
# audit-engine-xxxxxxxxx-xxxxx      1/1     Running   0          1m
# backend-spring-xxxxxxxxx-xxxxx    1/1     Running   0          1m
# backend-spring-xxxxxxxxx-xxxxx    1/1     Running   0          1m
# redis-xxxxxxxxx-xxxxx             1/1     Running   0          1m

# Check services
kubectl get services

# Check deployments
kubectl get deployments
```

### Step 5: Access the Service

```powershell
# Get the LoadBalancer IP (if using cloud provider)
kubectl get service backend-spring

# For local testing (minikube)
minikube service backend-spring --url

# For Docker Desktop
kubectl port-forward service/backend-spring 8080:8080
```

### Step 6: Test the Deployment

```powershell
curl -X POST http://<EXTERNAL-IP>:8080/api/analyze `
  -H "Content-Type: application/json" `
  -H "X-API-Key: your-secure-api-key-here" `
  -d '{\"code\": \"pragma solidity ^0.8.0; contract Test {}\"}'
```

### Kubernetes Management

#### Scale deployments
```powershell
kubectl scale deployment audit-engine --replicas=5
kubectl scale deployment backend-spring --replicas=3
```

#### View logs
```powershell
kubectl logs -f deployment/audit-engine
kubectl logs -f deployment/backend-spring
```

#### Update deployment
```powershell
# After pushing new image
kubectl rollout restart deployment/audit-engine
kubectl rollout restart deployment/backend-spring
```

#### Check rollout status
```powershell
kubectl rollout status deployment/audit-engine
```

#### Rollback deployment
```powershell
kubectl rollout undo deployment/audit-engine
```

#### Delete deployment
```powershell
kubectl delete -f k8s-deployment.yml
```

---

## Production Considerations

### Security

#### 1. Change API Key
Edit `backend-spring/src/main/java/com/ananya/smartauditor/config/ApiKeyAuthConfig.java`:
```java
private static final String VALID_API_KEY = "your-production-secure-key-here";
```

Better: Use environment variables or secret management:
```java
private static final String VALID_API_KEY = System.getenv("API_KEY");
```

#### 2. Enable HTTPS
- Use a reverse proxy (Nginx, Traefik)
- Add SSL certificates
- Configure Spring Security for HTTPS

#### 3. Secure Redis
```yaml
# In docker-compose.yml
redis:
  command: redis-server --requirepass yourpassword
```

Update audit engine:
```python
_redis_client = redis.Redis(
    host=REDIS_HOST, 
    port=REDIS_PORT, 
    password=os.getenv('REDIS_PASSWORD'),
    decode_responses=True
)
```

### Performance Optimization

#### 1. Increase Rate Limits for Production
Edit `RateLimitConfig.java`:
```java
Bandwidth limit = Bandwidth.builder()
    .capacity(100)
    .refillGreedy(100, Duration.ofMinutes(1))
    .build();
```

#### 2. Redis Persistence
```yaml
# docker-compose.yml
redis:
  command: redis-server --appendonly yes
  volumes:
    - redis-data:/data
volumes:
  redis-data:
```

#### 3. Add Resource Limits
```yaml
# k8s-deployment.yml
resources:
  requests:
    memory: "512Mi"
    cpu: "500m"
  limits:
    memory: "2Gi"
    cpu: "2000m"
```

### Monitoring

#### 1. Add Health Checks

Spring Boot:
```xml
<!-- pom.xml -->
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-actuator</artifactId>
</dependency>
```

```yaml
# application.properties
management.endpoints.web.exposure.include=health,metrics
```

Python (add to app.py):
```python
@app.route('/health')
async def health():
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})
```

#### 2. Add Prometheus Metrics (Kubernetes)
```yaml
apiVersion: v1
kind: Service
metadata:
  name: backend-spring-metrics
  annotations:
    prometheus.io/scrape: "true"
    prometheus.io/port: "8080"
    prometheus.io/path: "/actuator/prometheus"
```

#### 3. Logging
```yaml
# k8s-deployment.yml - Add to deployment spec
spec:
  containers:
  - name: audit-engine
    env:
    - name: LOG_LEVEL
      value: "INFO"
```

### Backup and Recovery

#### Redis Backup
```powershell
# Schedule regular backups
docker exec smart-auditor-redis-1 redis-cli SAVE
docker cp smart-auditor-redis-1:/data/dump.rdb ./backup/
```

#### Database for Audit History (Optional)
Consider adding PostgreSQL for:
- User management
- Audit history
- Report storage

### High Availability

#### Multi-Region Deployment
```yaml
# Use multiple Kubernetes clusters
# Deploy to different regions/zones
# Use global load balancer (AWS ALB, GCP GLB, Azure Front Door)
```

#### Database Replication
```yaml
# Redis Sentinel for HA
# Or use managed Redis (AWS ElastiCache, Azure Cache for Redis)
```

---

## Cloud Provider Specific Deployments

### AWS Deployment

#### Using ECS
```bash
# Create ECR repositories
aws ecr create-repository --repository-name smart-auditor/audit-engine
aws ecr create-repository --repository-name smart-auditor/backend-spring

# Push images
docker tag audit-engine:latest <account>.dkr.ecr.<region>.amazonaws.com/audit-engine:latest
docker push <account>.dkr.ecr.<region>.amazonaws.com/audit-engine:latest

# Create ECS task definition and service
```

#### Using EKS
```bash
# Create EKS cluster
eksctl create cluster --name smart-auditor --region us-east-1

# Deploy
kubectl apply -f k8s-deployment.yml
```

### Azure Deployment

#### Using AKS
```bash
# Create AKS cluster
az aks create --name smart-auditor --resource-group myResourceGroup

# Get credentials
az aks get-credentials --name smart-auditor --resource-group myResourceGroup

# Deploy
kubectl apply -f k8s-deployment.yml
```

### GCP Deployment

#### Using GKE
```bash
# Create GKE cluster
gcloud container clusters create smart-auditor --num-nodes=3

# Deploy
kubectl apply -f k8s-deployment.yml
```

---

## Maintenance

### Regular Updates

#### 1. Update Dependencies
```powershell
# Python
cd audit-engine
pip install --upgrade -r requirements.txt
pip freeze > requirements.txt

# Java
cd backend-spring
.\mvnw.cmd versions:display-dependency-updates
```

#### 2. Update Threat Intelligence
```powershell
# Run weekly via cron or scheduled task
cd audit-engine
python update_threats.py
```

#### 3. Security Patches
- Monitor CVE databases
- Update base Docker images regularly
- Keep Slither and Mythril updated

### Troubleshooting

#### High Memory Usage
```powershell
# Check container stats
docker stats

# Adjust memory limits in docker-compose.yml
```

#### Slow Analysis
```powershell
# Check Redis cache hit rate
docker exec smart-auditor-redis-1 redis-cli INFO stats

# Increase timeout for Mythril analysis
```

#### Service Not Responding
```powershell
# Check logs
docker-compose logs --tail=100 audit-engine

# Restart service
docker-compose restart audit-engine
```

---

## Deployment Checklist

- [ ] Change default API key
- [ ] Enable HTTPS/TLS
- [ ] Configure Redis password
- [ ] Set resource limits
- [ ] Add health checks
- [ ] Configure logging
- [ ] Set up monitoring
- [ ] Configure backups
- [ ] Test disaster recovery
- [ ] Document API endpoints
- [ ] Set up CI/CD pipeline
- [ ] Configure auto-scaling
- [ ] Test rate limiting
- [ ] Verify authentication
- [ ] Test all endpoints
- [ ] Run load tests
- [ ] Update DNS records
- [ ] Configure firewall rules

---

## Support and Maintenance

### Getting Help
- Check logs first
- Review TESTING_GUIDE.md
- Review PROBLEM_RESOLUTION.md
- Review IMPROVEMENTS.md

### Updating the System
1. Test changes locally
2. Build new Docker images
3. Update version tags
4. Deploy to staging
5. Run tests
6. Deploy to production
7. Monitor for issues

Your Smart Auditor is ready for production deployment! 🚀
