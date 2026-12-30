package com.poolfolio.backend.dto;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

import java.util.List;

public record IpoChatRequest(
        @NotBlank @Size(max = 500) String message,
        @Size(max = 20) List<@Valid IpoChatMessage> history
) {}