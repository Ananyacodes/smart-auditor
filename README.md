# Smart Auditor

Smart Auditor is a production-ready, enterprise-grade automated smart contract security scanner. It uses advanced static analysis (Slither + Mythril) with async microservices for fast, scalable vulnerability detection across multiple blockchain platforms.

## Why Build This Project

The blockchain and smart contract ecosystem faces critical security challenges. Between 2016 and 2024, over $3 billion has been lost due to smart contract vulnerabilities, with attacks like The DAO hack (2016, $60M), Parity wallet freeze (2017, $280M), and numerous DeFi exploits demonstrating the urgent need for robust security tools.

**Key Problems This Project Solves:**

1. **Accessibility Gap**: Professional smart contract audits cost $10,000-$100,000+ and take weeks to complete, making them inaccessible to independent developers and small projects.

2. **Early Detection**: Most vulnerabilities are discovered post-deployment when exploitation costs are highest. This tool enables continuous integration testing to catch issues during development.

3. **Knowledge Barrier**: Understanding complex security tools like Slither and Mythril requires specialized expertise. This platform provides a unified, easy-to-use interface.

4. **Scalability**: Manual audits don't scale with the explosive growth of smart contracts. Automated analysis can scan thousands of contracts in the time it takes to manually review one.

5. **Multi-Chain Support**: Different blockchain platforms use different languages (Solidity, Vyper, Rust). This tool provides unified analysis across ecosystems.

6. **Real-Time Threat Intelligence**: Security vulnerabilities evolve constantly. The auto-updating threat intelligence system ensures protection against emerging attack vectors.

**Who Benefits:**
- **Developers**: Catch vulnerabilities during development, integrate into CI/CD pipelines
- **Security Researchers**: Analyze large codebases quickly, identify patterns
- **DeFi Protocols**: Continuous monitoring of contract security
- **Auditing Firms**: Automated first-pass screening before manual review
- **Educational Institutions**: Teaching secure smart contract development

**Business Value:**
- Reduce audit costs by 90% through automation
- Prevent financial losses from exploits
- Increase deployment confidence
- Enable faster development cycles
- Improve overall blockchain ecosystem security

This project democratizes smart contract security, making professional-grade analysis tools accessible to everyone while maintaining enterprise-level reliability and performance.

## Features
- **Multi-tool Analysis**: Slither + Mythril for comprehensive vulnerability detection
- **Multi-language Support**: Solidity, Vyper, Rust (Solana) contract analysis
- **Async Architecture**: Spring Boot WebFlux + Quart for non-blocking, high-throughput processing
- **Distributed Caching**: Redis for fast repeated analyses across instances
- **API Security**: API key authentication + rate limiting (10 requests/min per IP)
- **Report Generation**: Automated Markdown audit reports
- **Orchestration**: Docker Compose + Kubernetes deployment configs
- **CI/CD Ready**: GitHub Actions + GitLab CI integration examples
- **Threat Intelligence**: Auto-updating vulnerability patterns from SWC Registry
- **Frontend Dashboard**: React-based UI for easy contract submission

## Quick Start

### Prerequisites
- **Python 3.11+** - [Download Python](https://www.python.org/downloads/)
- **Java 17+** - [Download JDK](https://adoptium.net/)
- **Node.js 16+** - [Download Node.js](https://nodejs.org/)

### Easy Setup (Recommended) - 2 Steps Only!

**Step 1: Run Setup Script (One-time setup)**
```batch
setup.bat
```
This will:
- Create a Python virtual environment
- Install all Python dependencies
- Install Node.js dependencies for the frontend

**Step 2: Start All Services**
```batch
start-all.bat
```
This will open 3 windows and start:
- Python Analysis Engine on port 5000
- Spring Boot Backend on port 8081
- React Frontend on port 3000

**That's it!** Wait 20-30 seconds, then open your browser to:
```
http://localhost:3000
```

## One‑paste PowerShell: setup and run (Windows)

Paste the block below into a single PowerShell window from the repository root. It will:
- Create/upgrade the Python virtual environment and install dependencies
- Install frontend dependencies if missing
- Start Python (port 5000), Spring Boot (port 8081), and React (port 3000) in separate windows
- Open the dashboard in your browser

Prerequisites: Python 3.11+, Node.js 18+, Java 17+, Git, PowerShell 5.1+ (default on Windows)

```powershell
# Run from the repository root: smart-auditor

$ErrorActionPreference = 'Stop'
$root = Get-Location

# 1) Python venv + deps
Set-Location "$($root.Path)\audit-engine"
if (-not (Test-Path '.\venv\Scripts\Activate.ps1')) {
   Write-Host 'Creating Python venv...' -ForegroundColor Cyan
   python -m venv venv
}
Write-Host 'Activating venv and installing Python dependencies...' -ForegroundColor Cyan
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
& .\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install quart>=0.19.0 redis>=5.0.0 requests>=2.31.0
deactivate
Set-Location $root

# 2) Frontend deps (install if missing)
Set-Location "$($root.Path)\frontend"
if (-not (Test-Path 'node_modules')) {
   Write-Host 'Installing frontend dependencies...' -ForegroundColor Cyan
   npm install
}
Set-Location $root

# 3) Start all services in separate PowerShell windows
Write-Host 'Starting services in separate windows...' -ForegroundColor Green

# Python analysis engine (port 5000)
Start-Process -FilePath "powershell.exe" -ArgumentList @(
   '-NoExit','-Command',
   "Set-Location '$($root.Path)\audit-engine'; Set-ExecutionPolicy -Scope Process Bypass -Force; & .\venv\Scripts\Activate.ps1; python app.py"
)

Start-Sleep -Seconds 2

# Spring Boot backend (port 8081)
Start-Process -FilePath "powershell.exe" -ArgumentList @(
   '-NoExit','-Command',
   "Set-Location '$($root.Path)\backend-spring'; .\mvnw.cmd spring-boot:run -DskipTests"
)

Start-Sleep -Seconds 2

# React frontend (port 3000)
Start-Process -FilePath "powershell.exe" -ArgumentList @(
   '-NoExit','-Command',
   "Set-Location '$($root.Path)\frontend'; if (-not (Test-Path 'node_modules')) { npm install }; npm run dev"
)

# 4) Open the dashboard
Start-Sleep -Seconds 3
Start-Process "http://localhost:3000"

Write-Host "All services starting. Dashboard: http://localhost:3000" -ForegroundColor Green
```

Notes:




### Individual Service Scripts


If you prefer to start services individually:

```batch
start-python.bat    # Start Python Analysis Engine only
start-backend.bat   # Start Spring Boot Backend only
start-frontend.bat  # Start React Frontend only
```

### Manual Setup (Alternative)

**Step 1: Setup Python Virtual Environment**
```powershell
cd audit-engine
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
cd ..
```

**Step 2: Start Python Analysis Engine**
```powershell
cd audit-engine
venv\Scripts\activate
python app.py
```

**Step 3: Start Spring Boot Backend (New Terminal)**
```powershell
cd backend-spring
.\mvnw.cmd spring-boot:run
```

**Step 4: Start React Frontend (New Terminal)**
```powershell
cd frontend
npm install  # First time only
npm start
```

### Access the Application

- **Frontend Dashboard**: http://localhost:3000
- **Spring Boot API**: http://localhost:8081
- **Python Analysis API**: http://localhost:5000

### Test with Sample Contracts

Use one of the provided test contracts in the `test-contracts/` folder:
- `simple-contract.sol` - Basic storage contract
- `vulnerable-bank.sol` - Contains reentrancy and tx.origin vulnerabilities
- `vulnerable-token.sol` - Token with multiple security issues

Simply copy the contract code and paste it into the dashboard!

### Troubleshooting

**Python service fails to start:**
- Ensure Python 3.11+ is installed: `python --version`
- Check if port 5000 is already in use
- Run setup.bat again to reinstall dependencies

**Spring Boot fails to start:**
- Ensure Java 17+ is installed: `java -version`
- Check if port 8081 is already in use
- Maven wrapper (mvnw.cmd) handles all dependencies automatically

**Frontend fails to start:**
- Ensure Node.js 16+ is installed: `node --version`
- Delete `node_modules` folder and run `npm install` again
- Check if port 3000 is already in use

**"Cannot connect to analysis service" error:**
- Ensure all three services are running
- Check that Python service shows "Running on http://127.0.0.1:5000"
- Check that Spring Boot shows "Started SmartauditorApplication"

### Alternative: Docker Compose (Recommended for Production)
```powershell
docker-compose up --build
```
Services: Redis (6379), Audit Engine (5000), Spring Backend (8080)

### Kubernetes Deployment
```powershell
kubectl apply -f k8s-deployment.yml
```

## API Endpoints

### Analyze Smart Contract
```bash
curl -X POST http://localhost:8080/api/analyze \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-secure-api-key-here" \
  -d '{"code": "pragma solidity ^0.8.0; contract Test { ... }"}'
```

### Multi-Language Analysis
```bash
curl -X POST http://localhost:5000/analyze-multi \
  -H "Content-Type: application/json" \
  -d '{"code": "<solidity|vyper|rust code>"}'
```

### Generate Report
```bash
curl -X POST http://localhost:5000/report \
  -H "Content-Type: application/json" \
  -d '{"code": "pragma solidity ^0.8.0; ..."}'
```

## How It Works
1. Spring Boot backend receives requests with API key authentication and rate limiting
2. Requests are forwarded to Python Quart audit engine
3. Engine detects language (Solidity/Vyper/Rust) and runs appropriate analyzers
4. Slither + Mythril perform static analysis on Solidity contracts
5. Results are cached in Redis (1 hour TTL) for fast repeated queries
6. Findings returned as JSON or Markdown report

## Security Features Detected
- Reentrancy vulnerabilities (SWC-107)
- Unsafe authorization patterns (tx.origin)
- Integer overflow/underflow
- Unchecked external calls
- Delegatecall to untrusted callee
- Unprotected selfdestruct
- Front-running vulnerabilities
- Gas limit issues
- And 100+ more via Slither + Mythril

## Threat Intelligence
Update vulnerability patterns:
```powershell
cd audit-engine
python update_threats.py
```
Downloads latest patterns from SWC Registry and other threat feeds.

## CI/CD Integration Example

### GitHub Actions
Add this to `.github/workflows/audit.yml`:
```yaml
name: Smart Contract Audit
on: [push, pull_request]
jobs:
   audit:
      runs-on: ubuntu-latest
      steps:
         - uses: actions/checkout@v3
         - name: Set up Python
            uses: actions/setup-python@v4
            with:
               python-version: '3.11'
         - name: Install dependencies
            run: |
               cd smart-auditor/audit-engine
               python -m venv venv
               source venv/bin/activate
               pip install -r requirements.txt
         - name: Run audit
            run: |
               python app.py &
               sleep 5
               curl -X POST http://localhost:5000/analyze -H "Content-Type: application/json" -d '{"code": "<your_solidity_code_here>"}'
```

### GitLab CI
Add this to `.gitlab-ci.yml`:
```yaml
audit:
   image: python:3.11
   script:
      - cd smart-auditor/audit-engine
      - python -m venv venv
      - source venv/bin/activate
      - pip install -r requirements.txt
      - python app.py &
      - sleep 5
      - curl -X POST http://localhost:5000/analyze -H "Content-Type: application/json" -d '{"code": "<your_solidity_code_here>"}'
```

## No emojis are used anywhere in this project.

## Screenshots and Demo

### Creating Screenshots for Your Project

To document the application visually, follow these steps to capture screenshots and create a demo video:

#### Taking Screenshots

**1. Start All Services**
```powershell
# Option 1: Using Docker Compose (recommended)
docker-compose up --build

# Option 2: Manual startup
# Terminal 1: Start Redis
docker run -p 6379:6379 redis:7-alpine

# Terminal 2: Start Python service
cd audit-engine
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py

# Terminal 3: Start Spring Boot
cd backend-spring
mvn spring-boot:run

# Terminal 4: Start React frontend (if you have a React app set up)
cd frontend
npm install
npm start
```

**2. Capture Key Screens**

Use Windows Snipping Tool (Win + Shift + S) or any screenshot tool to capture:

- **Dashboard Landing Page**: The main UI showing the code input area
- **Code Input**: Screenshot with sample vulnerable contract pasted in the textarea
- **Analysis in Progress**: Loading state during analysis
- **Results Display**: Full analysis results with findings highlighted by severity
- **Error States**: Authentication failure (401), rate limit exceeded (429)
- **API Response**: Postman/cURL showing raw API response JSON

**3. Organize Screenshots**

Create a `screenshots` folder in your repository:
```
smart-auditor/
├── screenshots/
│   ├── 01-dashboard-home.png
│   ├── 02-code-input.png
│   ├── 03-analysis-loading.png
│   ├── 04-results-display.png
│   ├── 05-severity-highlighting.png
│   ├── 06-api-response.png
│   ├── 07-error-handling.png
│   └── README.md  (descriptions of each screenshot)
```

**4. Add to README**

Insert screenshots in relevant sections:
```markdown
## Frontend Dashboard

![Dashboard Home](screenshots/01-dashboard-home.png)

The dashboard provides an intuitive interface for contract submission and analysis.

![Analysis Results](screenshots/04-results-display.png)

Results are color-coded by severity with detailed vulnerability descriptions.
```

#### Creating a Demo Video

**Option 1: Screen Recording (Windows Built-in)**
1. Press `Win + G` to open Xbox Game Bar
2. Click the record button (or `Win + Alt + R`)
3. Perform these actions:
   - Navigate to the dashboard
   - Paste a sample vulnerable contract
   - Click "Analyze Contract"
   - Show loading state
   - Display results with severity highlighting
   - Test error handling (invalid input, rate limiting)
4. Stop recording (`Win + Alt + R` again)
5. Video saved to: `C:\Users\<Username>\Videos\Captures`

**Option 2: OBS Studio (Professional)**
1. Download OBS Studio: https://obsproject.com/
2. Add "Display Capture" source
3. Configure output settings (1080p, 30fps recommended)
4. Record demonstration showing:
   - Service startup logs
   - API endpoint testing with Postman/cURL
   - Frontend interaction
   - Real-time analysis
   - Report generation
5. Export video (MP4 format)

**Option 3: Cloud Recording (Loom)**
1. Install Loom browser extension or desktop app
2. Start recording (screen + webcam optional)
3. Record 3-5 minute demo covering key features
4. Loom provides shareable link automatically

**Demo Script (3-5 minutes)**
```
00:00 - Introduction: "Smart Auditor - Enterprise-grade smart contract security"
00:30 - Show architecture diagram
01:00 - Start services with docker-compose
01:30 - Open dashboard, explain features
02:00 - Paste vulnerable contract (e.g., reentrancy example)
02:30 - Click analyze, show loading state
03:00 - Explain results: high/medium/low severity findings
03:30 - Show API usage with cURL/Postman
04:00 - Demonstrate error handling (rate limit, auth)
04:30 - Closing: deployment options, CI/CD integration
```

**Sample Vulnerable Contract for Demo**
```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract VulnerableBank {
    mapping(address => uint256) public balances;

    function deposit() public payable {
        balances[msg.sender] += msg.value;
    }

    // VULNERABLE: Reentrancy attack possible
    function withdraw(uint256 amount) public {
        require(balances[msg.sender] >= amount, "Insufficient balance");
        
        // External call before state update
        (bool success, ) = msg.sender.call{value: amount}("");
        require(success, "Transfer failed");
        
        balances[msg.sender] -= amount;  // State update after external call
    }

    // VULNERABLE: tx.origin for authorization
    function emergencyWithdraw() public {
        require(tx.origin == owner, "Not owner");  // Should use msg.sender
        payable(owner).transfer(address(this).balance);
    }

    address public owner;
    
    constructor() {
        owner = msg.sender;
    }
}
```

**5. Host Demo Video**

Upload to one of these platforms:

- **YouTube**: Upload as unlisted, embed in README
  ```markdown
  [![Demo Video](https://img.youtube.com/vi/YOUR_VIDEO_ID/0.jpg)](https://www.youtube.com/watch?v=YOUR_VIDEO_ID)
  ```

- **Loom**: Direct shareable link
  ```markdown
  [Watch Demo Video](https://www.loom.com/share/YOUR_VIDEO_ID)
  ```

- **GitHub Releases**: Attach video file (<100MB for free accounts)
  ```markdown
  [Download Demo Video](https://github.com/username/smart-auditor/releases/download/v1.0/demo.mp4)
  ```

- **Repository (Git LFS for large files)**
  ```bash
  git lfs install
  git lfs track "*.mp4"
  git add .gitattributes demo.mp4
  git commit -m "Add demo video"
  git push
  ```

**6. Update README with Media**

Add a new section after "Quick Start":

```markdown
## Demo

### Video Walkthrough
[![Smart Auditor Demo](screenshots/video-thumbnail.png)](YOUR_VIDEO_LINK)

Watch a complete demonstration of the Smart Auditor platform in action, including:
- Service deployment with Docker Compose
- Analyzing vulnerable smart contracts
- Understanding severity-based findings
- API usage examples
- Error handling and rate limiting

### Screenshots

<details>
<summary>Click to view screenshots</summary>

**Dashboard Interface**
![Dashboard](screenshots/01-dashboard-home.png)

**Analysis Results**
![Results](screenshots/04-results-display.png)

**API Response**
![API](screenshots/06-api-response.png)

</details>
```

### Tips for High-Quality Demos

- Use a clean browser window (close unnecessary tabs)
- Set zoom to 100% for clarity
- Use dark mode or light mode consistently
- Prepare sample contracts beforehand
- Test the flow before recording
- Keep demo under 5 minutes (attention span)
- Add background music (optional, royalty-free)
- Include captions for accessibility
- Export in 1080p resolution
- Compress video for faster loading (HandBrake, FFmpeg)

### Example Screenshot Sizes

For optimal GitHub README display:
- Full-width screenshots: 1200px width
- Inline images: 600-800px width
- Thumbnails: 300px width
- Use PNG for UI screenshots (better quality)
- Use JPG for photos (smaller file size)
- Compress images: TinyPNG, ImageOptim

## Documentation

- **[TESTING_GUIDE.md](TESTING_GUIDE.md)** - Comprehensive testing instructions and test cases
- **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** - Production deployment guide for all platforms
- **[IMPROVEMENTS.md](IMPROVEMENTS.md)** - Complete list of advanced improvements made
- **[PROBLEM_RESOLUTION.md](PROBLEM_RESOLUTION.md)** - Solutions to common issues

## Architecture

```
┌─────────────┐         ┌──────────────────┐         ┌─────────────┐
│   Frontend  │────────>│  Spring Backend  │────────>│  Audit      │
│  Dashboard  │         │  (Port 8080)     │         │  Engine     │
│             │<────────│  - Auth & Rate   │<────────│ (Port 5000) │
└─────────────┘         │  - Validation    │         │  - Slither  │
                        └──────────────────┘         │  - Mythril  │
                                 │                   │  - Multi-   │
                                 ↓                   │    Language │
                        ┌──────────────────┐         └─────────────┘
                        │      Redis       │                 │
                        │  (Port 6379)     │←────────────────┘
                        │  - Caching       │
                        └──────────────────┘
```

## Project Structure

```
smart-auditor/
├── setup.bat                  # ONE-TIME SETUP - Creates venv and installs dependencies
├── start-all.bat              # START ALL SERVICES - Opens 3 windows with all services
├── start-python.bat           # Start Python service only
├── start-backend.bat          # Start Spring Boot only
├── start-frontend.bat         # Start React frontend only
│
├── audit-engine/              # Python analysis service
│   ├── venv/                  # Virtual environment (created by setup.bat)
│   ├── analysis.py            # Main analysis engine
│   ├── analysis_simple.py     # Simplified analysis (fallback)
│   ├── multi_language_analyzer.py  # Multi-language support
│   ├── update_threats.py      # Threat intelligence updater
│   ├── app.py                 # Quart async API server
│   ├── requirements.txt       # Python dependencies
│   └── DockerFile             # Docker build config
│
├── backend-spring/            # Spring Boot API gateway
│   ├── src/main/java/com/ananya/smartauditor/
│   │   ├── controller/        # REST controllers
│   │   ├── config/            # Security & rate limiting
│   │   └── dto/               # Data transfer objects
│   ├── pom.xml                # Maven dependencies
│   ├── mvnw.cmd               # Maven wrapper (Windows)
│   └── DockerFile             # Docker build config
│
├── frontend/                  # React dashboard
│   ├── src/
│   │   ├── App.jsx            # Main app component
│   │   ├── Dashboard.jsx      # Dashboard UI component
│   │   ├── index.jsx          # Entry point
│   │   └── index.css          # Global styles
│   ├── public/
│   │   └── index.html         # HTML template
│   ├── package.json           # Node dependencies
│   ├── vite.config.js         # Vite configuration
│   └── node_modules/          # Dependencies (created by setup.bat)
│
├── test-contracts/            # Sample Solidity contracts for testing
│   ├── simple-contract.sol    # Basic storage contract
│   ├── vulnerable-bank.sol    # Reentrancy & tx.origin vulnerabilities
│   └── vulnerable-token.sol   # Multiple token vulnerabilities
│
├── docker-compose.yml         # Multi-service orchestration
├── k8s-deployment.yml         # Kubernetes configuration
├── README.md                  # This file
├── TESTING_GUIDE.md           # Testing documentation
├── DEPLOYMENT_GUIDE.md        # Deployment documentation
├── IMPROVEMENTS.md            # Feature improvements
└── PROBLEM_RESOLUTION.md      # Troubleshooting guide
```

### Quick Reference

**First Time Setup:**
```batch
setup.bat
```

**Start Application:**
```batch
start-all.bat
```

**Access Dashboard:**
```
http://localhost:3000
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests (see TESTING_GUIDE.md)
5. Submit a pull request

## License

This project is open source and available for educational and commercial use.

## Acknowledgments

- **Slither** - Trail of Bits static analyzer
- **Mythril** - ConsenSys symbolic execution tool
- **SWC Registry** - Smart Contract Weakness Classification
- **Spring Boot** - Enterprise Java framework
- **Quart** - Async Python web framework

---

**Ready for production deployment!** See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for detailed deployment instructions.
