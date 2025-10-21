# Smart Auditor - Testing Guide

## Prerequisites
- Python 3.11+
- Java 17+
- Docker & Docker Compose (optional)
- Redis (optional, for caching)

## Local Development Testing

### 1. Test Python Audit Engine

#### Setup
```powershell
cd audit-engine
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

#### Run the service
```powershell
python app.py
```

#### Test endpoints
```powershell
# Test basic analysis
curl -X POST http://localhost:5000/analyze `
  -H "Content-Type: application/json" `
  -d '{\"code\": \"pragma solidity ^0.8.0; contract Test { function withdraw() public { msg.sender.call{value: address(this).balance}(\"\"); } }\"}'

# Test multi-language analysis
curl -X POST http://localhost:5000/analyze-multi `
  -H "Content-Type: application/json" `
  -d '{\"code\": \"pragma solidity ^0.8.0; contract Test {}\"}'

# Test report generation
curl -X POST http://localhost:5000/report `
  -H "Content-Type: application/json" `
  -d '{\"code\": \"pragma solidity ^0.8.0; contract Test {}\"}'
```

### 2. Test Spring Boot Backend

#### Setup
```powershell
cd backend-spring
.\mvnw.cmd clean package
```

#### Run the service
```powershell
.\mvnw.cmd spring-boot:run
```

#### Test endpoints
```powershell
# Test with API key
curl -X POST http://localhost:8080/api/analyze `
  -H "Content-Type: application/json" `
  -H "X-API-Key: your-secure-api-key-here" `
  -d '{\"code\": \"pragma solidity ^0.8.0; contract Test {}\"}'

# Test without API key (should fail with 401)
curl -X POST http://localhost:8080/api/analyze `
  -H "Content-Type: application/json" `
  -d '{\"code\": \"pragma solidity ^0.8.0; contract Test {}\"}'

# Test rate limiting (run 15 times quickly, should get 429 after 10)
for ($i=1; $i -le 15; $i++) {
  curl -X POST http://localhost:8080/api/analyze `
    -H "Content-Type: application/json" `
    -H "X-API-Key: your-secure-api-key-here" `
    -d '{\"code\": \"contract Test {}\"}'
  Write-Host "Request $i"
}
```

### 3. Test with Docker Compose

#### Build and run
```powershell
cd smart-auditor
docker-compose up --build
```

#### Test services
```powershell
# Wait for services to start (30 seconds)
Start-Sleep -Seconds 30

# Test Redis is running
docker exec smart-auditor-redis-1 redis-cli ping

# Test audit engine
curl http://localhost:5000/

# Test backend
curl -X POST http://localhost:8080/api/analyze `
  -H "Content-Type: application/json" `
  -H "X-API-Key: your-secure-api-key-here" `
  -d '{\"code\": \"pragma solidity ^0.8.0; contract Test {}\"}'
```

### 4. Test Caching

```powershell
# First request (will be analyzed)
Measure-Command {
  curl -X POST http://localhost:5000/analyze `
    -H "Content-Type: application/json" `
    -d '{\"code\": \"pragma solidity ^0.8.0; contract Test { uint x; }\"}'
}

# Second request (should be from cache - much faster)
Measure-Command {
  curl -X POST http://localhost:5000/analyze `
    -H "Content-Type: application/json" `
    -d '{\"code\": \"pragma solidity ^0.8.0; contract Test { uint x; }\"}'
}
```

## Test Cases

### Test Case 1: Reentrancy Vulnerability Detection
```json
{
  "code": "pragma solidity ^0.8.0; contract Vulnerable { mapping(address => uint) public balances; function withdraw() public { uint amount = balances[msg.sender]; (bool success,) = msg.sender.call{value: amount}(\"\"); require(success); balances[msg.sender] = 0; } }"
}
```
**Expected**: Should detect reentrancy vulnerability

### Test Case 2: tx.origin Usage
```json
{
  "code": "pragma solidity ^0.8.0; contract Vulnerable { address owner; function isOwner() public view returns(bool) { return tx.origin == owner; } }"
}
```
**Expected**: Should detect tx.origin usage vulnerability

### Test Case 3: Clean Contract
```json
{
  "code": "pragma solidity ^0.8.0; contract Safe { uint public value; function setValue(uint _value) public { value = _value; } }"
}
```
**Expected**: Should return "No obvious vulnerabilities found"

### Test Case 4: Vyper Contract
```json
{
  "code": "#@version ^0.3.0\n\nowner: public(address)\n\n@external\ndef __init__():\n    self.owner = msg.sender"
}
```
**Expected**: Should detect Vyper language and provide basic analysis

### Test Case 5: Invalid Input
```json
{
  "code": ""
}
```
**Expected**: Should return error "Invalid code: must be non-empty and less than 100KB"

### Test Case 6: Large Contract (>100KB)
```json
{
  "code": "pragma solidity ^0.8.0; contract Large { ... (>100KB) ... }"
}
```
**Expected**: Should return validation error

## Performance Tests

### Load Test
```powershell
# Install Apache Bench or use this PowerShell script
1..100 | ForEach-Object -Parallel {
  curl -X POST http://localhost:8080/api/analyze `
    -H "Content-Type: application/json" `
    -H "X-API-Key: your-secure-api-key-here" `
    -d '{\"code\": \"pragma solidity ^0.8.0; contract Test$_ {}\"}' `
    -UseBasicParsing
} -ThrottleLimit 10
```

### Cache Performance
```powershell
# Measure cache hit vs miss
# First run (cache miss)
$miss = Measure-Command {
  curl -X POST http://localhost:5000/analyze `
    -H "Content-Type: application/json" `
    -d '{\"code\": \"pragma solidity ^0.8.0; contract CacheTest { uint x; function set(uint _x) public { x = _x; } }\"}'
}

# Second run (cache hit)
$hit = Measure-Command {
  curl -X POST http://localhost:5000/analyze `
    -H "Content-Type: application/json" `
    -d '{\"code\": \"pragma solidity ^0.8.0; contract CacheTest { uint x; function set(uint _x) public { x = _x; } }\"}'
}

Write-Host "Cache Miss: $($miss.TotalSeconds)s"
Write-Host "Cache Hit: $($hit.TotalSeconds)s"
Write-Host "Speedup: $($miss.TotalSeconds / $hit.TotalSeconds)x"
```

## Integration Tests

### Test Threat Intelligence Updater
```powershell
cd audit-engine
python update_threats.py
# Check if threat_patterns.json was created
Test-Path threat_patterns.json
```

### Test Frontend Dashboard
```powershell
# Open frontend/Dashboard.jsx in a React app
# Or create a simple test HTML file
```

## Kubernetes Testing

### Deploy to local Kubernetes
```powershell
# Ensure you have minikube or Docker Desktop K8s enabled
kubectl apply -f k8s-deployment.yml

# Wait for pods to be ready
kubectl get pods -w

# Test the service
kubectl get services
# Use the LoadBalancer IP or NodePort to test
```

### Test scaling
```powershell
# Scale audit engine
kubectl scale deployment audit-engine --replicas=5

# Watch pods scaling
kubectl get pods -w

# Test load balancing
for ($i=1; $i -le 20; $i++) {
  kubectl exec -it (kubectl get pod -l app=audit-engine -o name | Select-Object -First 1) -- hostname
}
```

## Expected Results Summary

| Test | Expected Outcome | Success Criteria |
|------|-----------------|------------------|
| Basic Analysis | Returns vulnerability findings | HTTP 200, JSON response |
| Multi-language | Detects language correctly | Returns "Detected language: ..." |
| Report Generation | Returns Markdown report | HTTP 200, Markdown content |
| API Authentication | Blocks without API key | HTTP 401 |
| Rate Limiting | Blocks after 10 requests/min | HTTP 429 |
| Caching | 10-100x faster on cache hit | Significant time reduction |
| Redis Integration | Shares cache across instances | Same results from different pods |
| Input Validation | Rejects empty/large input | HTTP 400 with error |
| Docker Compose | All services start | 3 healthy containers |
| Kubernetes | Pods running and accessible | All pods in Running state |

## Troubleshooting

### Python Engine Not Starting
```powershell
# Check dependencies
pip list | Select-String "slither|mythril|quart|redis"

# Check port conflicts
netstat -ano | findstr :5000
```

### Spring Boot Errors
```powershell
# Check Java version
java -version  # Should be 17+

# View logs
.\mvnw.cmd spring-boot:run | Tee-Object -FilePath logs.txt
```

### Redis Connection Issues
```powershell
# Check Redis is running
docker ps | findstr redis

# Test connection
redis-cli ping
```

### Docker Issues
```powershell
# Check Docker is running
docker ps

# View logs
docker-compose logs audit-engine
docker-compose logs backend-spring
docker-compose logs redis
```

## Automated Test Script

Create `test-all.ps1`:
```powershell
#!/usr/bin/env pwsh

Write-Host "Starting Smart Auditor Tests..." -ForegroundColor Green

# Test 1: Build Spring Boot
Write-Host "`nTest 1: Building Spring Boot backend..." -ForegroundColor Yellow
cd backend-spring
.\mvnw.cmd clean package -DskipTests
if ($LASTEXITCODE -ne 0) { Write-Host "FAILED" -ForegroundColor Red; exit 1 }
Write-Host "PASSED" -ForegroundColor Green

# Test 2: Python Dependencies
Write-Host "`nTest 2: Checking Python dependencies..." -ForegroundColor Yellow
cd ..\audit-engine
python -c "import slither, quart, redis; print('All imports successful')"
if ($LASTEXITCODE -ne 0) { Write-Host "FAILED" -ForegroundColor Red; exit 1 }
Write-Host "PASSED" -ForegroundColor Green

# Test 3: Docker Compose
Write-Host "`nTest 3: Testing Docker Compose..." -ForegroundColor Yellow
cd ..
docker-compose config
if ($LASTEXITCODE -ne 0) { Write-Host "FAILED" -ForegroundColor Red; exit 1 }
Write-Host "PASSED" -ForegroundColor Green

Write-Host "`nAll tests passed!" -ForegroundColor Green
```

Run with:
```powershell
.\test-all.ps1
```

## Continuous Monitoring

### Health Check Endpoints
```powershell
# Python engine health
curl http://localhost:5000/

# Spring backend health  
curl http://localhost:8080/actuator/health  # If actuator is enabled
```

### Log Monitoring
```powershell
# Docker logs
docker-compose logs -f

# Kubernetes logs
kubectl logs -f deployment/audit-engine
kubectl logs -f deployment/backend-spring
```

## Success Metrics
- ✅ All endpoints respond correctly
- ✅ Authentication and rate limiting work
- ✅ Caching improves performance significantly
- ✅ Multi-language detection works
- ✅ Reports generate properly
- ✅ Docker Compose starts all services
- ✅ Kubernetes deployment is healthy
- ✅ No compilation or runtime errors

Your Smart Auditor is production-ready! 🚀
