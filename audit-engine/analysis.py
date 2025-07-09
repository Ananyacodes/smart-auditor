def run_analysis(code):
    findings = []

    if "call.value" in code:
        findings.append("[!] Possible reentrancy vulnerability (uses call.value)")
    if "tx.origin" in code:
        findings.append("[!] tx.origin used for authorization - phishing risk")

    return findings if findings else ["No obvious vulnerabilities found."]
