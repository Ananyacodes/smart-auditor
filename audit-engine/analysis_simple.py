"""
Simple Analysis Engine (Without Slither/Mythril)
This is a fallback version that works without external tools.
"""

import hashlib
import json
import re

_analysis_cache = {}


def run_analysis(code):
    """
    Perform basic pattern-matching security analysis.
    This is a simplified version that doesn't require Slither or Mythril.
    """
    # Ensure code is a string
    if isinstance(code, dict):
        code = str(code)
    elif not isinstance(code, str):
        code = str(code)
    
    code_hash = hashlib.sha256(code.encode('utf-8')).hexdigest()
    
    # Check cache
    if code_hash in _analysis_cache:
        return _analysis_cache[code_hash]
    
    findings = []
    
    # Basic pattern-based vulnerability detection
    findings.append(f"Analysis completed for contract (hash: {code_hash[:8]}...)")
    findings.append("Note: Using basic pattern matching (Slither/Mythril require additional setup)")
    
    # Check for tx.origin usage
    if 'tx.origin' in code:
        findings.append("VULNERABILITY: tx.origin used - Use msg.sender instead to prevent phishing attacks")
    
    # Check for selfdestruct
    if 'selfdestruct' in code or 'suicide' in code:
        findings.append("WARNING: selfdestruct found - Ensure proper access control")
    
    # Check for delegatecall
    if 'delegatecall' in code:
        findings.append("WARNING: delegatecall found - Ensure delegatecall target is trusted")
    
    # Check for call with value
    if re.search(r'\.call\{.*value.*\}', code):
        findings.append("WARNING: External call with value transfer - Check for reentrancy vulnerability")
    
    # Check for transfer/send
    if '.transfer(' in code or '.send(' in code:
        findings.append("INFO: Using transfer/send - Consider using call for more gas-flexible transfers")
    
    # Check for assembly
    if 'assembly' in code:
        findings.append("WARNING: Inline assembly found - Requires careful security review")
    
    # Check for pragma version
    if 'pragma solidity' in code:
        version_match = re.search(r'pragma solidity\s+([^;]+)', code)
        if version_match:
            version = version_match.group(1)
            findings.append(f"INFO: Solidity version: {version}")
            if '^0.4' in version or '^0.5' in version or '^0.6' in version or '^0.7' in version:
                findings.append("WARNING: Old Solidity version - Consider upgrading to 0.8+ for built-in overflow protection")
    
    # Check for visibility modifiers
    function_pattern = r'function\s+\w+\s*\([^)]*\)\s*(?:public|external|internal|private)?'
    functions = re.findall(function_pattern, code)
    if functions:
        findings.append(f"INFO: Found {len(functions)} functions")
    
    # Cache results
    _analysis_cache[code_hash] = findings
    return findings


def generate_report(code, findings):
    """Generate a Markdown report from analysis findings."""
    import datetime
    
    report = f"# Smart Contract Audit Report\n\n"
    report += f"**Generated:** {datetime.datetime.now().strftime('%Y-%m-% %H:%M:%S')}\n\n"
    report += f"## Analysis Results\n\n"
    
    for finding in findings:
        report += f"- {finding}\n"
    
    report += f"\n## Contract Code\n\n```solidity\n{code[:500]}...\n```\n"
    
    return report
