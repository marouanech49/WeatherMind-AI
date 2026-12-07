
package com.weathermind.dto;

import java.time.LocalDateTime;

public record UserDTO(
        Long id,
        String username,
        String email,
        String role,
        LocalDateTime createdAt
) {
}
