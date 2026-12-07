
package com.weathermind;

import org.junit.jupiter.api.Test;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;

import static org.junit.jupiter.api.Assertions.assertTrue;

class PasswordEncoderTest {

    @Test
    void testPasswordEncoding() {

        BCryptPasswordEncoder encoder =
                new BCryptPasswordEncoder();

        String password = "WeatherMind2026";

        String encodedPassword = encoder.encode(password);

        System.out.println("Encoded password: " + encodedPassword);

        assertTrue(encoder.matches(password, encodedPassword));
    }
}
