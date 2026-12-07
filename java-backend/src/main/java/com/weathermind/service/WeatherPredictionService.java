
package com.weathermind.service;

import java.time.LocalDateTime;
import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.List;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.weathermind.dto.PredictionDTO;
import com.weathermind.dto.PredictionDTO.HourlyPredictionDTO;
import com.weathermind.dto.PredictionDTO.ModelPredictionsDTO;
import com.weathermind.entity.WeatherPrediction;
import com.weathermind.repository.WeatherPredictionRepository;

@Service
public class WeatherPredictionService {

    private final PythonMLService pythonMLService;
    private final WeatherPredictionRepository repository;

    public WeatherPredictionService(
            PythonMLService pythonMLService,
            WeatherPredictionRepository repository) {

        this.pythonMLService = pythonMLService;
        this.repository = repository;
    }

    // Récupérer les prédictions Python et les enregistrer dans MySQL
    @Transactional
    public List<WeatherPrediction> fetchAndSavePredictions() {

        PredictionDTO response = pythonMLService.getPredictions();

        List<WeatherPrediction> predictions = new ArrayList<>();

        for (ModelPredictionsDTO modelPrediction : response.predictions()) {

            for (HourlyPredictionDTO forecast : modelPrediction.forecasts()) {

                WeatherPrediction prediction = new WeatherPrediction();

                prediction.setCity(response.city());
                prediction.setCountry(response.country());
                prediction.setVariable(forecast.variable());
                prediction.setPredictedValue(forecast.predicted_value());
                prediction.setModel(forecast.model());
                prediction.setHorizon(forecast.horizon());

                prediction.setForecastTime(
                        toLocalDateTime(forecast.forecast_time()));

                prediction.setGeneratedAt(
                        toLocalDateTime(response.generated_at()));

                predictions.add(prediction);
            }
        }

        return repository.saveAll(predictions);
    }

    // Récupérer toutes les prévisions enregistrées
    public List<WeatherPrediction> getAllPredictions() {
        return repository.findAll();
    }

    // Récupérer les prévisions par ville
    public List<WeatherPrediction> getPredictionsByCity(String city) {
        return repository.findByCity(city);
    }

    // Récupérer les prévisions par modèle
    public List<WeatherPrediction> getPredictionsByModel(String model) {
        return repository.findByModel(model);
    }

    // Convertir OffsetDateTime en LocalDateTime
    private LocalDateTime toLocalDateTime(OffsetDateTime dateTime) {
        return dateTime.toLocalDateTime();
    }
}
