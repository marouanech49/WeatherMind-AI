
package com.weathermind.repository;

import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import com.weathermind.entity.WeatherPrediction;

@Repository
public interface WeatherPredictionRepository
        extends JpaRepository<WeatherPrediction, Long> {

    List<WeatherPrediction> findByCity(String city);

    List<WeatherPrediction> findByModel(String model);

    List<WeatherPrediction> findByVariable(String variable);

    List<WeatherPrediction> findByCityAndModel(
            String city, String model);

    // Vérifier si une prévision existe déjà
    boolean existsByCityAndVariableAndModelAndForecastTime(
            String city,
            String variable,
            String model,
            java.time.LocalDateTime forecastTime);
}

