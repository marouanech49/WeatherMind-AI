
package com.weathermind.controller;

import java.util.List;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import com.weathermind.entity.WeatherPrediction;
import com.weathermind.service.WeatherPredictionService;

@RestController
@RequestMapping("/api/predictions")
public class PredictionController {

    private final WeatherPredictionService predictionService;

    public PredictionController(WeatherPredictionService predictionService) {
        this.predictionService = predictionService;
    }

    // Consulter toutes les prédictions enregistrées
    @GetMapping
    public ResponseEntity<List<WeatherPrediction>> getAllPredictions() {
        return ResponseEntity.ok(
            predictionService.getAllPredictions()
        );
    }

    // Synchroniser les prédictions depuis Python vers MySQL
    @PostMapping("/sync")
    public ResponseEntity<List<WeatherPrediction>> syncPredictions() {
        return ResponseEntity.ok(
            predictionService.fetchAndSavePredictions()
        );
    }

    // Consulter les prédictions d'une ville
    @GetMapping("/city/{city}")
    public ResponseEntity<List<WeatherPrediction>> getPredictionsByCity(
            @PathVariable String city) {

        return ResponseEntity.ok(
            predictionService.getPredictionsByCity(city)
        );
    }

    // Consulter les prédictions par modèle
    @GetMapping("/model/{model}")
    public ResponseEntity<List<WeatherPrediction>> getPredictionsByModel(
            @PathVariable String model) {

        return ResponseEntity.ok(
            predictionService.getPredictionsByModel(model)
        );
    }
}
