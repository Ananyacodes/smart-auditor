#!/usr/bin/env python3
"""
Threat Intelligence Updater for Smart Auditor

This module downloads and updates vulnerability patterns from external threat feeds.
It provides automated updates to the vulnerability database used by the analysis engine.

Key Features:
- Fetches latest vulnerability patterns from SWC Registry (Smart Contract Weakness Classification)
- Stores patterns in JSON format for fast lookup during analysis
- Tracks update timestamps and source attribution
- Extensible architecture for adding multiple threat feeds

Execution:
Run this script manually or via cron/scheduler to keep vulnerability patterns up-to-date:
    python update_threats.py

Output:
Creates/updates 'threat_patterns.json' with structured vulnerability data
"""

import json
import requests
from datetime import datetime

# External threat intelligence sources
# SWC Registry: Comprehensive smart contract vulnerability database maintained by community
THREAT_FEEDS = {
    "swc_registry": "https://swcregistry.io/docs/SWC-Registry.json",
}

# Local storage file for vulnerability patterns
PATTERNS_FILE = "threat_patterns.json"

def download_swc_registry():
    """
    Download Smart Contract Weakness Registry from official source.
    
    The SWC Registry is the de facto standard for smart contract vulnerabilities,
    similar to CVE for traditional software. It covers common weakness types like
    reentrancy, integer overflow, access control issues, etc.
    
    Returns:
        dict: Parsed JSON data containing SWC entries, or None if download fails
        
    Error Handling:
    - HTTP errors (non-200 status codes) return None with error message
    - Network exceptions (timeout, connection errors) caught and logged
    - 10-second timeout prevents hanging on slow/dead servers
    
    Data Structure (SWC Registry format):
    {
        "SWC-107": {
            "title": "Reentrancy",
            "description": "...",
            "severity": "high"
        },
        ...
    }
    """
    try:
        # HTTP GET with timeout to prevent hanging
        response = requests.get(THREAT_FEEDS["swc_registry"], timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Failed to download SWC Registry: {response.status_code}")
            return None
    except Exception as e:
        print(f"Error downloading SWC Registry: {e}")
        return None

def update_threat_patterns():
    """
    Update local threat patterns database from all configured external feeds.
    
    This function orchestrates the complete update process:
    1. Initialize empty patterns structure with metadata
    2. Download data from each threat feed (currently: SWC Registry)
    3. Transform feed data into standardized pattern format
    4. Save patterns to JSON file for use by analysis engine
    
    Pattern Structure:
    {
        "updated_at": "2024-01-15T10:30:00",  # ISO timestamp
        "sources": [                           # Feed attribution
            {
                "name": "SWC Registry",
                "url": "https://...",
                "updated": "2024-01-15T10:30:00"
            }
        ],
        "patterns": [                          # Standardized vulnerabilities
            {
                "id": "SWC-107",
                "title": "Reentrancy",
                "description": "...",
                "severity": "high",             # high/medium/low
                "source": "SWC Registry"
            },
            ...
        ]
    }
    
    Usage:
    - Call this function to refresh vulnerability database
    - Patterns are cached in threat_patterns.json
    - Analysis engine loads patterns from this file
    
    Error Handling:
    - Individual feed failures don't stop overall update
    - Missing fields in feed data use defaults (e.g., severity="medium")
    - File write errors propagate as exceptions
    """
    patterns = {
        "updated_at": datetime.now().isoformat(),
        "sources": [],
        "patterns": []
    }
    
    # Download and process SWC Registry data
    # SWC Registry provides structured vulnerability definitions with IDs like SWC-107
    swc_data = download_swc_registry()
    if swc_data:
        # Record source metadata for attribution and debugging
        patterns["sources"].append({
            "name": "SWC Registry",
            "url": THREAT_FEEDS["swc_registry"],
            "updated": datetime.now().isoformat()
        })
        
        # Transform SWC entries into standardized pattern format
        # Each SWC ID becomes a pattern with title, description, severity
        for swc_id, swc_info in swc_data.items():
            patterns["patterns"].append({
                "id": swc_id,                                    # e.g., "SWC-107"
                "title": swc_info.get("title"),                  # Human-readable name
                "description": swc_info.get("description"),      # Detailed explanation
                "severity": swc_info.get("severity", "medium"),  # Default to medium if missing
                "source": "SWC Registry"                         # Attribution
            })
    
    # Persist patterns to disk for analysis engine consumption
    # JSON format enables fast loading and human readability
    with open(PATTERNS_FILE, "w") as f:
        json.dump(patterns, f, indent=2)
    
    # Log update statistics for monitoring
    print(f"Threat patterns updated: {len(patterns['patterns'])} patterns from {len(patterns['sources'])} sources")
    print(f"Saved to {PATTERNS_FILE}")

if __name__ == "__main__":
    update_threat_patterns()
