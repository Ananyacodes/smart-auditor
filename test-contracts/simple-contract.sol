// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * Simple Storage Contract
 * A basic contract for testing the analysis engine
 */
contract SimpleStorage {
    uint256 private storedData;
    address public owner;
    
    constructor() {
        owner = msg.sender;
    }
    
    function set(uint256 x) public {
        storedData = x;
    }
    
    function get() public view returns (uint256) {
        return storedData;
    }
}
