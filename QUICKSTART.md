# Quick Start - Smart Auditor

Get started with Smart Auditor in under 5 minutes!

## Prerequisites
- Docker Desktop installed and running
- PowerShell terminal

## Step 1: Navigate to Project
```powershell
cd "c:\Users\Ananya\OneDrive\Documents\smart-auditor\smart-auditor"
```

## Step 2: Start All Services
```powershell
docker-compose up --build
```

Wait ~30 seconds for all services to start. You should see:
```
✔ Container smart-auditor-redis-1          Started
✔ Container smart-auditor-audit-engine-1   Started
✔ Container smart-auditor-backend-spring-1 Started
```

## Step 3: Test the System
Open a new PowerShell terminal and run:

```powershell
# Test a vulnerable smart contract
curl -X POST http://localhost:8080/api/analyze `
  -H "Content-Type: application/json" `
  -H "X-API-Key: your-secure-api-key-here" `
  -d '{\"code\": \"pragma solidity ^0.8.0; contract Vulnerable { function withdraw() public payable { msg.sender.call{value: address(this).balance}(\\\"\\\"); } }\"}'
```

**Expected Result**: JSON response with vulnerability findings detecting reentrancy vulnerability.

## Step 4: Try Other Features

### Generate a Report
```powershell
curl -X POST http://localhost:5000/report `
  -H "Content-Type: application/json" `
  -d '{\"code\": \"pragma solidity ^0.8.0; contract Test { uint x; function set(uint _x) public { x = _x; } }\"}'
```

### Multi-Language Analysis
```powershell
curl -X POST http://localhost:5000/analyze-multi `
  -H "Content-Type: application/json" `
  -d '{\"code\": \"pragma solidity ^0.8.0; contract Test {}\"}'
```

## Step 5: View Logs (Optional)
```powershell
docker-compose logs -f
```

## Stop Services
```powershell
docker-compose down
```

---

## What's Running?

| Service | Port | Purpose |
|---------|------|---------|
| Redis | 6379 | Caching layer |
| Audit Engine | 5000 | Python analysis service |
| Spring Backend | 8080 | API gateway with security |

---

## Common Test Contracts

### 1. Reentrancy Vulnerability
```json
{
  "code": "pragma solidity ^0.8.0; contract Vuln { mapping(address => uint) balances; function withdraw() public { uint amt = balances[msg.sender]; (bool success,) = msg.sender.call{value: amt}(\"\"); require(success); balances[msg.sender] = 0; } }"
}
```

### 2. tx.origin Usage
```json
{
  "code": "pragma solidity ^0.8.0; contract Vuln { address owner; function isOwner() public view returns(bool) { return tx.origin == owner; } }"
}
```

### 3. Clean Contract
```json
{
  "code": "pragma solidity ^0.8.0; contract Safe { uint public value; function setValue(uint _value) public { value = _value; } }"
}
```

---

## Next Steps

1. **Read Full Documentation**: See [README.md](README.md)
2. **Learn Testing**: See [TESTING_GUIDE.md](TESTING_GUIDE.md)
3. **Deploy to Production**: See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)
4. **View All Features**: See [IMPROVEMENTS.md](IMPROVEMENTS.md)

---

## Troubleshooting

### Services won't start
```powershell
# Stop any existing containers
docker-compose down

# Clean up
docker system prune -f

# Try again
docker-compose up --build
```

### Port conflicts
```powershell
# Check what's using the ports
netstat -ano | findstr :5000
netstat -ano | findstr :8080
netstat -ano | findstr :6379

# Kill the process or change ports in docker-compose.yml
```

### Out of memory
```powershell
# Increase Docker memory limit in Docker Desktop settings
# Settings > Resources > Memory > Increase to 4GB+
```

---

**You're all set! Start analyzing smart contracts now! 🚀**
