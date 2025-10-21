package com.ananya.smartauditor.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.server.WebFilter;

/**
 * API Key Authentication Configuration for Spring WebFlux.
 * 
 * This configuration implements a simple API key authentication mechanism using
 * Spring WebFlux filters. All incoming requests (except health checks) must
 * include a valid API key in the X-API-Key header.
 * 
 * Security Design:
 * - WebFilter runs before controller methods, providing gateway-level security
 * - Reactive/non-blocking implementation compatible with WebFlux architecture
 * - Failed authentication returns 401 immediately without processing request
 * 
 * Production Considerations:
 * - Replace VALID_API_KEY with environment variable or secret manager
 * - Consider JWT tokens for more sophisticated auth (user identity, expiration)
 * - Implement key rotation strategy for long-lived deployments
 * - Add logging/monitoring for failed authentication attempts
 * - Use HTTPS to prevent key interception
 * 
 * Alternative Approaches:
 * - Spring Security with custom filters (more overhead, more features)
 * - OAuth2/OIDC for user-based authentication
 * - mTLS for service-to-service authentication
 */
@Configuration
public class ApiKeyAuthConfig {

    /**
     * HTTP header name for API key transmission.
     * Standard convention: X-API-Key (custom headers prefixed with X-)
     */
    private static final String API_KEY_HEADER = "X-API-Key";
    
    /**
     * Valid API key for authentication.
     * 
     * IMPORTANT: This hardcoded value is for development only.
     * In production, load from:
     * - Environment variable: System.getenv("API_KEY")
     * - Spring config: @Value("${api.key}")
     * - Secrets manager: AWS Secrets Manager, HashiCorp Vault, etc.
     */
    private static final String VALID_API_KEY = "your-secure-api-key-here";

    /**
     * Create WebFilter bean for API key authentication.
     * 
     * WebFilter is Spring WebFlux's mechanism for request/response interception.
     * This filter executes for every HTTP request before reaching controllers.
     * 
     * Filter Logic:
     * 1. Extract request path
     * 2. If health check endpoint -> skip authentication (allow monitoring)
     * 3. Extract X-API-Key header from request
     * 4. Compare with valid API key
     * 5. If valid -> continue to next filter/controller
     * 6. If invalid/missing -> return 401 Unauthorized immediately
     * 
     * @return WebFilter bean registered in Spring context
     * 
     * Execution Flow:
     * Request -> apiKeyAuthFilter -> rateLimitFilter -> controller
     * 
     * Non-blocking Design:
     * - Returns Mono (reactive type) for async execution
     * - No thread blocking - filter returns immediately
     * - Compatible with WebFlux event loop model
     */
    @Bean
    public WebFilter apiKeyAuthFilter() {
        return (exchange, chain) -> {
            // Get request path for conditional logic
            String requestPath = exchange.getRequest().getURI().getPath();
            
            // Skip authentication for health check endpoints
            // Allows load balancers/monitoring systems to check service health
            // without requiring API keys (reduces operational complexity)
            if (requestPath.equals("/") || requestPath.equals("/health")) {
                return chain.filter(exchange);  // Continue to next filter
            }
            
            // Extract API key from request headers
            // getFirst() returns first value if header appears multiple times
            String apiKey = exchange.getRequest().getHeaders().getFirst(API_KEY_HEADER);
            
            // Validate API key
            // Checks both null (header missing) and value mismatch
            if (apiKey == null || !apiKey.equals(VALID_API_KEY)) {
                // Authentication failed - return 401 Unauthorized
                exchange.getResponse().setRawStatusCode(401);
                // setComplete() flushes response and terminates request processing
                return exchange.getResponse().setComplete();
            }
            
            // Authentication successful - continue filter chain
            return chain.filter(exchange);
        };
    }
}
