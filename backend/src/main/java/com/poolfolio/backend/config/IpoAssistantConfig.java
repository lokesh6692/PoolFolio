package com.poolfolio.backend.config;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.client.JdkClientHttpRequestFactory;
import org.springframework.web.client.RestClient;

import java.net.http.HttpClient;
import java.time.Duration;

/**
 * RestClient for the separate Python ipo-gmp service (FastAPI).
 * The read timeout is long on purpose: the agent does a Neon lookup, a web search and an
 * LLM call before it answers, and any of those can be slow.
 */
@Configuration
public class IpoAssistantConfig {

    @Bean
    public RestClient ipoAssistantRestClient(
            @Value("${ipo-assistant.base-url:http://localhost:8000}") String baseUrl,
            @Value("${ipo-assistant.read-timeout-seconds:60}") long readTimeoutSeconds) {

        HttpClient httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofSeconds(5))
                .build();
        JdkClientHttpRequestFactory factory = new JdkClientHttpRequestFactory(httpClient);
        factory.setReadTimeout(Duration.ofSeconds(readTimeoutSeconds));

        return RestClient.builder()
                .baseUrl(baseUrl)
                .requestFactory(factory)
                .build();
    }
}