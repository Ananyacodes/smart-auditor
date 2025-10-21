package com.ananya.smartauditor.controller;

import java.util.Map;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.reactive.function.client.WebClient;

import com.ananya.smartauditor.dto.AnalyzeRequest;

import reactor.core.publisher.Mono;

/**
 * REST controller for smart contract analysis endpoints.
 * 
 * This controller acts as an API gateway, providing secure access to the Python
 * analysis engine. It implements reactive patterns using Spring WebFlux for high
 * concurrency and non-blocking I/O.
 * 
 * Architecture:
 * - Client -> Spring Boot (this controller) -> Python/Quart analysis engine
 * - Async/reactive throughout the chain for optimal resource utilization
 * - WebClient provides non-blocking HTTP client for Python service calls
 * 
 * Security layers applied (see config package):
 * - API Key authentication (ApiKeyAuthConfig)
 * - Rate limiting (RateLimitConfig)
 * - CORS policies (CorsConfig)
 */
@RestController
@RequestMapping("/api")
public class AnalyzeController {

    /**
     * WebClient for non-blocking HTTP calls to Python analysis engine.
     * Configured to connect to localhost:5000 where the Quart server runs.
     * 
     * Non-blocking design means this Spring Boot instance can handle thousands
     * of concurrent requests without thread-per-request overhead.
     */
    private final WebClient webClient = WebClient.create("http://localhost:5000");

    /**
     * Analyze smart contract code for security vulnerabilities.
     * 
     * This endpoint receives contract code, validates it, and proxies the request
     * to the Python analysis engine. Results are returned asynchronously.
     * 
     * Request Flow:
     * 1. Receive POST request with contract code in body
     * 2. Validate code (non-empty, size < 100KB)
     * 3. Forward to Python service via non-blocking WebClient
     * 4. Return analysis results as JSON
     * 5. Handle errors gracefully with appropriate status codes
     * 
     * @param request AnalyzeRequest DTO containing contract code
     * @return Mono<ResponseEntity<String>> Async response with analysis results
     * 
     * Response Status Codes:
     * - 200 OK: Analysis completed successfully
     * - 400 Bad Request: Invalid input (empty code, size > 100KB)
     * - 500 Internal Server Error: Analysis engine failure
     * - 401 Unauthorized: Invalid API key (applied by ApiKeyAuthConfig)
     * - 429 Too Many Requests: Rate limit exceeded (applied by RateLimitConfig)
     * 
     * Example Request Body:
     * {
     *   "code": "pragma solidity ^0.8.0; contract Example { ... }"
     * }
     * 
     * Example Response (Success):
     * {
     *   "findings": [...],
     *   "timestamp": "2024-01-15T10:30:00Z"
     * }
     * 
     * Reactive Pattern Notes:
     * - Mono<T>: Represents 0 or 1 async result
     * - map(): Transform successful response
     * - onErrorResume(): Handle exceptions gracefully
     * - No blocking calls - thread returns immediately to pool
     */
    @PostMapping("/analyze")
    public Mono<ResponseEntity<String>> analyzeContract(@RequestBody AnalyzeRequest request) {
        // Validate input before expensive network call
        // Custom validation (isValid) checks for null, empty, and size constraints
        if (!request.isValid()) {
            return Mono.just(ResponseEntity.badRequest().body("{\"error\": \"Invalid code: must be non-empty and less than 100KB\"}"));
        }
        
        // Non-blocking HTTP POST to Python analysis engine
        return webClient.post()
                .uri("/analyze")  // Python endpoint: http://localhost:5000/analyze
                .bodyValue(Map.of("code", request.getCode()))  // JSON body
                .retrieve()  // Execute request
                .bodyToMono(String.class)  // Parse response as String (raw JSON)
                .map(ResponseEntity::ok)  // Wrap in 200 OK response
                .onErrorResume(e -> Mono.just(  // Catch network/analysis errors
                    ResponseEntity.internalServerError().body("{\"error\": \"" + e.getMessage() + "\"}")
                ));
    }
}
