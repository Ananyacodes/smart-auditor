package com.ananya.smartauditor.controller;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.reactive.function.client.WebClient;
import java.util.Map;

@RestController
@RequestMapping("/api")
public class AnalyzeController {

    private final WebClient webClient = WebClient.create("http://localhost:5000");

    @PostMapping("/analyze")
    public ResponseEntity<String> analyzeContract(@RequestBody Map<String, String> requestBody) {
        String solidityCode = requestBody.get("code");

        return webClient.post()
                .uri("/analyze")
                .bodyValue(Map.of("code", solidityCode))
                .retrieve()
                .bodyToMono(String.class)
                .map(ResponseEntity::ok)
                .block();
    }
}
