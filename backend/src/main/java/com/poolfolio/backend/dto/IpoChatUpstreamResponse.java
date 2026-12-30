package com.poolfolio.backend.dto;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;

// Shape returned by the Python POST /chat. Extra fields (e.g. pred_low/mid/high) are
// ignored for now so the Python side can add them later without breaking this client.
@JsonIgnoreProperties(ignoreUnknown = true)
public record IpoChatUpstreamResponse(
        String reply
) {}