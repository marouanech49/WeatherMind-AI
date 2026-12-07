
package com.weathermind.controller;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.weathermind.dto.WeatherDTO;
import com.weathermind.service.WeatherService;

@RestController
@RequestMapping("/api/weather")
public class WeatherController {

    private final WeatherService weatherService;

    public WeatherController(WeatherService weatherService) {
        this.weatherService = weatherService;
    }

    // Récupérer la météo actuelle de Fès
    @GetMapping("/current")
    public ResponseEntity<WeatherDTO> getCurrentWeather() {

        WeatherDTO weather = weatherService.getCurrentWeather();

        return ResponseEntity.ok(weather);
    }
}
