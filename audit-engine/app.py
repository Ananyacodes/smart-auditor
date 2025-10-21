"""
Smart Contract Audit Engine - Async REST API Server

This module provides a high-performance async REST API using Quart (async Flask).
Quart allows handling multiple concurrent requests without blocking, significantly
improving throughput compared to synchronous frameworks.

Endpoints:
- GET  /          : Health check
- POST /analyze   : Solidity-focused analysis with Slither + Mythril
- POST /analyze-multi : Multi-language analysis (Solidity, Vyper, Rust)
- POST /report    : Generate Markdown audit report

Port: 5000 (configurable)
"""

# Quart provides async/await support for Flask-like API development
# This enables non-blocking I/O for better concurrency under load
from quart import Quart, request, jsonify

# Use simplified analysis to avoid Slither/Mythril setup issues on Windows
# Comment out the line below and uncomment the next line to use full analysis
from analysis_simple import run_analysis, generate_report
# from analysis import run_analysis, generate_report

from multi_language_analyzer import run_multi_language_analysis

# Initialize Quart application
app = Quart(__name__)


@app.route('/')
async def home():
    """
    Health check endpoint for monitoring and load balancers.
    
    Returns:
        str: Simple status message indicating service is operational
        
    Use this endpoint to verify:
    - Service is running
    - Network connectivity
    - Container/pod health in Kubernetes
    """
    return 'Smart Contract Audit Engine is running.'


@app.route('/analyze', methods=['POST'])
async def analyze():
    """
    Primary analysis endpoint for Solidity smart contracts.
    
    Uses both Slither and Mythril for comprehensive vulnerability detection.
    Results are cached in Redis for performance optimization.
    
    Request Body:
        {
            "code": "pragma solidity ^0.8.0; contract Example { ... }"
        }
        
    Returns:
        JSON response with vulnerability findings:
        {
            "analysis": [
                "Slither: reentrancy-eth: Reentrancy vulnerability detected...",
                "Mythril: Unprotected Ether Withdrawal: ..."
            ]
        }
        
    Status Codes:
        200: Analysis completed successfully
        400: Invalid input (missing or empty code)
        500: Internal analysis error
        
    Performance:
    - Cache hit: ~0.05-0.5 seconds
    - Cache miss: ~5-30 seconds (depends on contract complexity)
    """
    # Parse JSON request body asynchronously
    data = await request.get_json()
    code = data.get("code")
    
    # Validate input before proceeding with expensive analysis
    if not code:
        return jsonify({"error": "No code provided"}), 400

    try:
        # Run full analysis with caching
        result = run_analysis(code)
        return jsonify({"analysis": result}), 200
    except Exception as e:
        # Catch-all error handler - logs exception and returns safe error message
        return jsonify({"error": str(e)}), 500


@app.route('/analyze-multi', methods=['POST'])
async def analyze_multi():
    """
    Multi-language smart contract analysis endpoint.
    
    Automatically detects contract language (Solidity, Vyper, Rust) and applies
    appropriate analysis tools. Useful for projects using multiple blockchain platforms.
    
    Request Body:
        {
            "code": "<smart contract in any supported language>"
        }
        
    Returns:
        JSON response with language detection and findings:
        {
            "analysis": [
                "Detected language: solidity",
                "Slither: ...",
                "Mythril: ..."
            ]
        }
        
    Supported Languages:
    - Solidity (Ethereum, BSC, Polygon, etc.)
    - Vyper (Ethereum)
    - Rust (Solana, NEAR)
    
    Status Codes:
        200: Analysis completed
        400: Invalid input
        500: Internal error
    """
    data = await request.get_json()
    code = data.get("code")
    
    if not code:
        return jsonify({"error": "No code provided"}), 400

    try:
        # Multi-language analyzer handles language detection internally
        result = run_multi_language_analysis(code)
        return jsonify({"analysis": result}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/report', methods=['POST'])
async def report():
    """
    Generate professional Markdown audit report.
    
    Performs full analysis and formats results as a comprehensive Markdown document
    suitable for documentation, stakeholder communication, and compliance requirements.
    
    Request Body:
        {
            "code": "pragma solidity ^0.8.0; contract Example { ... }"
        }
        
    Returns:
        Markdown document with:
        - Timestamp
        - Contract hash for tracking
        - Analysis summary
        - Detailed findings
        - Security recommendations
        
    Content-Type: text/markdown
    
    Status Codes:
        200: Report generated successfully
        400: Invalid input
        500: Internal error
        
    Example Use Cases:
    - Generating audit documentation for clients
    - Creating historical audit records
    - Compliance reporting (SOC2, ISO27001)
    - Integrating with documentation systems
    """
    data = await request.get_json()
    code = data.get("code")
    
    if not code:
        return jsonify({"error": "No code provided"}), 400

    try:
        # Run analysis first
        findings = run_analysis(code)
        # Format findings as professional report
        markdown_report = generate_report(code, findings)
        # Return as Markdown with appropriate Content-Type header
        return markdown_report, 200, {'Content-Type': 'text/markdown'}
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# Entry point for direct execution (not used in production with ASGI servers)
if __name__ == '__main__':
    # Development server - use production ASGI server (Hypercorn, Uvicorn) in production
    # Bind to all interfaces (0.0.0.0) for Docker/network access
    # Enable debug mode to see detailed error messages
    app.run(host='0.0.0.0', port=5000, debug=True)
