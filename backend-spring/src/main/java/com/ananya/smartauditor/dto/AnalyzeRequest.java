package com.ananya.smartauditor.dto;

/**
 * Data Transfer Object (DTO) for smart contract analysis requests.
 * 
 * This class represents the request body for the /api/analyze endpoint.
 * It encapsulates the contract source code submitted by clients for analysis.
 * 
 * Design Pattern: DTO (Data Transfer Object)
 * - Separates external API contract from internal domain models
 * - Enables validation and transformation at API boundary
 * - Provides type safety for JSON serialization/deserialization
 * 
 * JSON Mapping:
 * Spring Boot's Jackson library automatically converts JSON to/from this class.
 * 
 * Example Request:
 * POST /api/analyze
 * {
 *   "code": "pragma solidity ^0.8.0; contract Example { ... }"
 * }
 * 
 * Validation:
 * Custom validation logic in isValid() method (alternative to Jakarta annotations).
 */
public class AnalyzeRequest {
    
    /**
     * Smart contract source code to analyze.
     * 
     * Supported formats:
     * - Solidity (.sol)
     * - Vyper (.vy)
     * - Rust (.rs for Solana programs)
     * 
     * Language is auto-detected by Python analysis engine.
     */
    private String code;

    /**
     * Get the contract source code.
     * 
     * @return Contract code string, may be null if not set
     */
    public String getCode() {
        return code;
    }

    /**
     * Set the contract source code.
     * 
     * @param code Contract source code to analyze
     */
    public void setCode(String code) {
        this.code = code;
    }
    
    /**
     * Validate the request data.
     * 
     * Custom validation approach (simpler than Jakarta Bean Validation).
     * 
     * Validation Rules:
     * 1. Code must not be null
     * 2. Code must not be empty (after trimming whitespace)
     * 3. Code must not exceed 100KB (100,000 characters)
     * 
     * Rationale for Size Limit:
     * - Prevents denial-of-service via extremely large inputs
     * - Most real-world contracts are 1-10KB
     * - 100KB allows for large contracts with extensive comments
     * - Protects analysis engine from memory exhaustion
     * 
     * @return true if request is valid, false otherwise
     * 
     * Usage:
     * Controller calls this before processing request:
     * if (!request.isValid()) {
     *     return badRequest(...);
     * }
     */
    public boolean isValid() {
        return code != null                 // Not null
            && !code.trim().isEmpty()       // Not empty/whitespace-only
            && code.length() <= 100000;     // Not too large (100KB limit)
    }
}
