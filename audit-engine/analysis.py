"""
Smart Contract Analysis Engine
This module provides core vulnerability analysis functionality using Slither and Mythril,
with intelligent caching to improve performance on repeated analyses.
"""

import hashlib
import subprocess
import json
import redis
import os

# Environment-based Redis configuration
# Allows flexible deployment across local development, Docker, and Kubernetes environments
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
USE_REDIS = os.getenv('USE_REDIS', 'false').lower() == 'true'

# Global cache clients - initialized once at module load
# _redis_client: Distributed cache for multi-instance deployments
# _analysis_cache: In-memory fallback for single-instance or Redis-unavailable scenarios
_redis_client = None
_analysis_cache = {}

# Initialize Redis connection with graceful degradation
# If Redis is unavailable, the system continues using in-memory cache
if USE_REDIS:
    try:
        _redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
        _redis_client.ping()  # Verify connectivity
    except Exception as e:
        print(f"Redis connection failed: {e}. Falling back to in-memory cache.")
        _redis_client = None


def run_analysis(code):
    """
    Perform comprehensive smart contract analysis using Slither and Mythril.
    
    This function implements a multi-layer caching strategy:
    1. Check Redis for distributed cache hits (shared across instances)
    2. Check in-memory cache for local hits
    3. If cache miss, perform full analysis and cache results
    
    Args:
        code (str): Solidity smart contract source code to analyze
        
    Returns:
        list: Array of vulnerability findings with tool attribution
        
    Performance:
    - Cache hit: ~0.05-0.5 seconds (100x faster)
    - Cache miss: ~5-30 seconds (depends on contract complexity)
    """
    # Generate unique hash for cache key
    # Using SHA256 ensures identical contracts return cached results
    code_hash = hashlib.sha256(code.encode()).hexdigest()
    
    # Layer 1: Check Redis distributed cache
    # This enables cache sharing across multiple service instances in production
    if _redis_client:
        try:
            cached = _redis_client.get(f"audit:{code_hash}")
            if cached:
                return json.loads(cached)  # Return cached analysis results
        except Exception as e:
            print(f"Redis get error: {e}")  # Log but continue - degraded performance is better than failure
    
    # Layer 2: Check in-memory cache
    # Fast local lookup for repeated analyses in the same instance
    if code_hash in _analysis_cache:
        return _analysis_cache[code_hash]

    # Cache miss - perform full analysis
    import tempfile
    import os
    from slither import Slither
    findings = []

    # Create temporary file for analysis tools
    # Both Slither and Mythril require file input, not string input
    with tempfile.NamedTemporaryFile(delete=False, suffix=".sol", mode="w") as tmp:
        tmp.write(code)
        tmp_path = tmp.name

    try:
        # Step 1: Slither Analysis
        # Slither performs fast static analysis using AST traversal
        # Detects common vulnerabilities like reentrancy, tx.origin usage, etc.
        slither = Slither(tmp_path)
        for vuln in slither.vulnerabilities:
            findings.append(f"Slither: {vuln['check']}: {vuln['description']}")

        # Step 2: Mythril Analysis via subprocess
        # Mythril performs deeper symbolic execution analysis
        # Runs as subprocess to isolate execution and enforce timeout
        try:
            result = subprocess.run([
                "mythril", "analyze", tmp_path, "--json"
            ], capture_output=True, text=True, timeout=60)  # 60s timeout prevents hanging
            
            if result.returncode == 0 and result.stdout:
                # Parse JSON output from Mythril
                mythril_output = json.loads(result.stdout)
                for issue in mythril_output.get("issues", []):
                    # Include SWC ID for vulnerability classification
                    findings.append(f"Mythril: {issue.get('title')}: {issue.get('description')} ({issue.get('swcID')})")
            elif result.stderr:
                # Capture Mythril errors but don't fail the entire analysis
                findings.append(f"Mythril error: {result.stderr.strip()}")
        except Exception as mythril_err:
            # Handle timeout or other Mythril execution errors
            findings.append(f"Mythril analysis error: {str(mythril_err)}")

        # Provide user-friendly message when no vulnerabilities detected
        if not findings:
            findings.append("No obvious vulnerabilities found.")
            
    except Exception as e:
        # Catch-all for unexpected analysis errors
        findings.append(f"Analysis error: {str(e)}")
    finally:
        # Always clean up temporary file to prevent disk space leaks
        os.remove(tmp_path)

    # Store results in Redis with 1-hour TTL (Time To Live)
    # Balances cache efficiency with ensuring results don't become stale
    if _redis_client:
        try:
            _redis_client.setex(f"audit:{code_hash}", 3600, json.dumps(findings))
        except Exception as e:
            print(f"Redis set error: {e}")  # Log but don't fail
    
    # Always store in in-memory cache as backup
    # Ensures subsequent requests in same instance are fast even if Redis fails
    _analysis_cache[code_hash] = findings
    return findings


def generate_report(code, findings):
    """
    Generate a professional Markdown audit report.
    
    Creates a comprehensive audit report suitable for:
    - Documentation
    - Stakeholder communication
    - Compliance requirements
    - Historical record keeping
    
    Args:
        code (str): Original smart contract source code
        findings (list): Array of vulnerability findings from run_analysis()
        
    Returns:
        str: Formatted Markdown report with timestamp, hash, and recommendations
    """
    from datetime import datetime
    
    # Generate unique contract identifier for tracking
    contract_hash = hashlib.sha256(code.encode()).hexdigest()
    
    # Count actual vulnerabilities (exclude informational messages)
    vulnerability_count = len([f for f in findings if not f.startswith('No obvious')])
    
    # Build structured Markdown report
    report = f"""# Smart Contract Audit Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Contract Hash
`{contract_hash}`

## Analysis Summary
Total findings: {vulnerability_count}

## Detailed Findings
"""
    # List each finding with numbered sections for easy reference
    if findings:
        for idx, finding in enumerate(findings, 1):
            report += f"\n### Finding {idx}\n{finding}\n"
    else:
        report += "\nNo vulnerabilities detected.\n"
    
    # Add standard security recommendations
    report += f"""
## Recommendation
Review all findings and apply necessary security patches. Consider additional manual code review for critical contracts.

---
*Generated by Smart Auditor*
"""
    return report
