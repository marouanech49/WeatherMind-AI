
package com.weathermind.controller;

import java.util.List;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.weathermind.entity.WeatherPrediction;
import com.weathermind.service.WeatherPredictionService;

@RestController
@RequestMapping("/api/weather")
public class WeatherPredictionController {

    private final WeatherPredictionService weatherPredictionService;

    public WeatherPredictionController(
            WeatherPredictionService weatherPredictionService) {
        this.weatherPredictionService = weatherPredictionService;
    }

    // Récupérer les prédictions Python et les enregistrer dans MySQL
    @PostMapping("/sync")
    public ResponseEntity<List<WeatherPrediction>> syncPredictions() {

        List<WeatherPrediction> predictions =
                weatherPredictionService.fetchAndSavePredictions();

        return ResponseEntity.ok(predictions);
    }

    // Consulter toutes les prévisions enregistrées
    @GetMapping("/predictions")
    public ResponseEntity<List<WeatherPrediction>> getAllPredictions() {

        return ResponseEntity.ok(
                weatherPredictionService.getAllPredictions());
    }
}
