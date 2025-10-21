// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * Vulnerable Bank Contract
 * This contract contains intentional vulnerabilities for testing the analysis engine
 * 
 * VULNERABILITIES INCLUDED:
 * 1. Reentrancy vulnerability in withdraw function
 * 2. Use of tx.origin for authorization (should use msg.sender)
 * 3. Unprotected ether withdrawal
 * 4. Missing checks-effects-interactions pattern
 */
contract VulnerableBank {
    mapping(address => uint256) public balances;
    address public owner;

    constructor() {
        owner = msg.sender;
    }

    // Allows users to deposit ether
    function deposit() public payable {
        balances[msg.sender] += msg.value;
    }

    // VULNERABLE: Reentrancy attack possible
    // External call before state update
    function withdraw(uint256 amount) public {
        require(balances[msg.sender] >= amount, "Insufficient balance");
        
        // External call BEFORE state update (VULNERABLE!)
        (bool success, ) = msg.sender.call{value: amount}("");
        require(success, "Transfer failed");
        
        // State update AFTER external call (VULNERABLE!)
        balances[msg.sender] -= amount;
    }

    // VULNERABLE: Uses tx.origin instead of msg.sender
    // tx.origin can be exploited in phishing attacks
    function emergencyWithdraw() public {
        require(tx.origin == owner, "Not owner");  // WRONG! Should use msg.sender
        payable(owner).transfer(address(this).balance);
    }

    // VULNERABLE: No access control
    // Anyone can call this function
    function resetBalance(address user) public {
        balances[user] = 0;
    }

    // Check contract balance
    function getBalance() public view returns (uint256) {
        return address(this).balance;
    }

    // Get user balance
    function getUserBalance(address user) public view returns (uint256) {
        return balances[user];
    }
}
