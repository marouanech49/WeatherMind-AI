package com.weathermind.config; // adjust to your project's package

import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.CorsRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

/**
 * OPTIONAL. Only needed if the frontend calls the backend directly
 * (VITE_API_BASE_URL=http://localhost:8080) instead of using the Vite proxy.
 * If Spring Security is enabled, also call http.cors(Customizer.withDefaults()) in the filter chain.
 */
@Configuration
public class CorsConfig implements WebMvcConfigurer {
    @Override
    public void addCorsMappings(CorsRegistry registry) {
        registry.addMapping("/api/**")
                .allowedOrigins("http://localhost:5173")
                .allowedMethods("GET", "POST", "OPTIONS");
    }
}
