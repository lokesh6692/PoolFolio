package com.poolfolio.backend.controller;

import com.poolfolio.backend.dto.IpoChatRequest;
import com.poolfolio.backend.dto.IpoChatResponse;
import com.poolfolio.backend.service.IpoAssistantService;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

// Not under permitAll in SecurityConfig, so the JWT filter protects this like every other /api/v1 route.
@RestController
@RequestMapping("/api/v1/ipo-assistant")
public class IpoAssistantController {

    private final IpoAssistantService ipoAssistantService;

    public IpoAssistantController(IpoAssistantService ipoAssistantService) {
        this.ipoAssistantService = ipoAssistantService;
    }

    @PostMapping("/chat")
    public ResponseEntity<IpoChatResponse> chat(@Valid @RequestBody IpoChatRequest request) {
        return ResponseEntity.ok(ipoAssistantService.chat(request.message(), request.history()));
    }
}