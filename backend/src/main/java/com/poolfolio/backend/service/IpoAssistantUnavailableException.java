package com.poolfolio.backend.service;

public class IpoAssistantUnavailableException extends RuntimeException {

    public IpoAssistantUnavailableException(String message) {
        super(message);
    }

    public IpoAssistantUnavailableException(String message, Throwable cause) {
        super(message, cause);
    }
}