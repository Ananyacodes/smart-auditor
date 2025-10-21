# Test script to verify the analysis engine works
import sys
sys.path.append('.')
from analysis import run_analysis

# Simple test contract
test_code = """
pragma solidity ^0.8.0;

contract Test {
    uint public x;
    
    function set(uint _x) public {
        x = _x;
    }
}
"""

print("Testing analysis engine...")
print("="*50)

try:
    results = run_analysis(test_code)
    print(f"Analysis completed successfully!")
    print(f"Found {len(results)} findings:")
    for finding in results:
        print(f"  - {finding}")
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
