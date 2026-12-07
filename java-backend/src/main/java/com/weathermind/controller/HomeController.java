
package com.weathermind.controller;

import java.util.Map;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class HomeController {

    @GetMapping("/")
    public Map<String, String> home() {
        return Map.of(
            "application", "WeatherMind AI",
            "status", "running",
            "message", "WeatherMind AI Backend is working!",
            "python_api", "/api/python/health",
            "weather_api", "/api/weather/current",
            "predictions_api", "/api/python/predictions"
        );
    }
}
