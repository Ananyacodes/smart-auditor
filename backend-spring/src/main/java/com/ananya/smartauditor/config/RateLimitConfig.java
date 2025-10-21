package com.ananya.smartauditor.config;

import java.time.Duration;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.server.WebFilter;

import io.github.bucket4j.Bandwidth;
import io.github.bucket4j.Bucket;

/**
 * Rate Limiting Configuration using Token Bucket Algorithm.
 * 
 * This configuration implements per-IP rate limiting to protect the analysis
 * service from abuse, DoS attacks, and resource exhaustion. Uses the Bucket4j
 * library which provides high-performance, thread-safe rate limiting.
 * 
 * Rate Limit Policy:
 * - 10 requests per minute per IP address
 * - Token bucket algorithm with interval refill
 * - Requests exceeding limit receive HTTP 429 (Too Many Requests)
 * 
 * Token Bucket Algorithm Explained:
 * - Each IP gets a "bucket" that holds tokens (capacity: 10)
 * - Each request consumes 1 token from the bucket
 * - Bucket refills at fixed rate (10 tokens per minute)
 * - If bucket is empty (no tokens), request is rejected
 * - Allows bursts up to capacity, then throttles to refill rate
 * 
 * Benefits:
 * - Prevents API abuse and brute force attacks
 * - Ensures fair resource allocation across users
 * - Protects backend Python service from overload
 * - Improves service stability under high load
 * 
 * Production Enhancements:
 * - Use distributed cache (Redis) for multi-instance deployments
 * - Implement tiered limits (free: 10/min, premium: 100/min)
 * - Add rate limit headers (X-RateLimit-Remaining, X-RateLimit-Reset)
 * - Whitelist internal services or monitoring systems
 * - Configure limits via environment variables
 */
@Configuration
public class RateLimitConfig {

    /**
     * In-memory cache storing rate limit buckets per IP address.
     * 
     * ConcurrentHashMap provides thread-safe access without locking overhead.
     * Key: IP address (String)
     * Value: Bucket4j Bucket instance (token bucket)
     * 
     * Memory Considerations:
     * - Each bucket: ~200 bytes
     * - 10,000 IPs: ~2 MB memory usage
     * - No automatic cleanup - consider LRU eviction for long-running instances
     * 
     * Multi-instance Deployment:
     * This in-memory cache works only for single instance. For horizontal scaling:
     * - Replace with Redis cache (Bucket4j supports Redis backend)
     * - Use Hazelcast or other distributed cache
     * - Implement sticky sessions (not recommended)
     */
    private final Map<String, Bucket> cache = new ConcurrentHashMap<>();

    /**
     * Create a new rate limit bucket for an IP address.
     * 
     * Bucket Configuration:
     * - Capacity: 10 tokens (max burst size)
     * - Refill: 10 tokens every 1 minute (interval refill strategy)
     * 
     * Refill Strategy:
     * "Interval refill" means bucket refills completely at fixed intervals.
     * Alternative: "Greedy refill" adds tokens gradually (10 tokens/min = 1 token/6s)
     * 
     * Example Behavior:
     * - New IP: Bucket starts full with 10 tokens
     * - After 10 requests in 10 seconds: Bucket empty, requests blocked
     * - After 1 minute: Bucket refills to 10 tokens, requests allowed again
     * 
     * @return Configured Bucket instance for rate limiting
     */
    private Bucket createNewBucket() {
        // Define rate limit bandwidth (capacity + refill rate)
        Bandwidth limit = Bandwidth.builder()
                .capacity(10)  // Max tokens in bucket (burst allowance)
                .refillIntervally(10, Duration.ofMinutes(1))  // Refill 10 tokens every 1 minute
                .build();
        
        // Create bucket with defined bandwidth
        return Bucket.builder()
                .addLimit(limit)  // Apply bandwidth limit
                .build();
    }

    /**
     * Create WebFilter bean for rate limiting.
     * 
     * This filter executes for every request after authentication but before
     * controller processing. It enforces per-IP rate limits using token buckets.
     * 
     * Filter Logic:
     * 1. Extract client IP address from request
     * 2. Get or create rate limit bucket for this IP
     * 3. Attempt to consume 1 token from bucket
     * 4. If successful (tokens available) -> continue to controller
     * 5. If failed (bucket empty) -> return 429 Too Many Requests
     * 
     * @return WebFilter bean for rate limiting
     * 
     * Execution Order:
     * Request -> apiKeyAuthFilter -> rateLimitFilter (this) -> controller
     * 
     * IP Extraction:
     * Uses RemoteAddress from ServerHttpRequest. In production behind proxies:
     * - Check X-Forwarded-For header for real client IP
     * - Configure trusted proxy IPs to prevent spoofing
     * - Use exchange.getRequest().getHeaders().getFirst("X-Forwarded-For")
     */
    @Bean
    public WebFilter rateLimitFilter() {
        return (exchange, chain) -> {
            // Extract client IP address
            // Default to "unknown" if IP cannot be determined (should never happen in practice)
            String ip = "unknown";
            if (exchange.getRequest().getRemoteAddress() != null 
                && exchange.getRequest().getRemoteAddress().getAddress() != null) {
                // Get IP address string (e.g., "192.168.1.1")
                ip = exchange.getRequest().getRemoteAddress().getAddress().getHostAddress();
            }
            
            // Get or create bucket for this IP
            // computeIfAbsent: thread-safe "get or create" operation
            // If IP exists in cache -> return existing bucket
            // If new IP -> create bucket via createNewBucket() and store in cache
            Bucket bucket = cache.computeIfAbsent(ip, k -> createNewBucket());
            
            // Try to consume 1 token from bucket
            // tryConsume(1): non-blocking operation, returns true if token available
            if (bucket.tryConsume(1)) {
                // Token consumed successfully - request allowed
                return chain.filter(exchange);  // Continue to next filter/controller
            } else {
                // No tokens available - rate limit exceeded
                exchange.getResponse().setRawStatusCode(429);  // HTTP 429 Too Many Requests
                // setComplete() sends response and terminates request processing
                return exchange.getResponse().setComplete();
            }
        };
    }
}
