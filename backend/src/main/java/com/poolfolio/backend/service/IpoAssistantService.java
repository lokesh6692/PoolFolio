package com.poolfolio.backend.service;

import com.poolfolio.backend.dto.IpoChatMessage;
import com.poolfolio.backend.dto.IpoChatResponse;
import com.poolfolio.backend.dto.IpoChatUpstreamResponse;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

import java.util.List;
import java.util.Map;

/**
 * Thin proxy to the Python ipo-gmp service. All numbers come from that service's ML model;
 * this class never computes or alters a prediction.
 */
@Service
public class IpoAssistantService {

    private final RestClient ipoAssistantRestClient;

    public IpoAssistantService(RestClient ipoAssistantRestClient) {
        this.ipoAssistantRestClient = ipoAssistantRestClient;
    }

    public IpoChatResponse chat(String message, List<IpoChatMessage> history) {
        List<IpoChatMessage> safeHistory = history == null ? List.of() : history;

        IpoChatUpstreamResponse upstream;
        try {
            upstream = ipoAssistantRestClient.post()
                    .uri("/chat")
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(Map.of("message", message, "history", safeHistory))
                    .retrieve()
                    .body(IpoChatUpstreamResponse.class);
        } catch (RestClientException ex) {
            throw new IpoAssistantUnavailableException(
                    "The IPO assistant is not available right now. Please try again in a moment.", ex);
        }

        if (upstream == null || upstream.reply() == null || upstream.reply().isBlank()) {
            throw new IpoAssistantUnavailableException("The IPO assistant returned an empty answer.");
        }
        return new IpoChatResponse(upstream.reply());
    }
}