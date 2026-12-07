
package com.weathermind.service;

import java.time.LocalDateTime;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

import tools.jackson.databind.JsonNode;
import com.weathermind.dto.WeatherDTO;

@Service
public class WeatherService {

    private final RestClient restClient;

    @Value("${weather.api.latitude:34.03}")
    private double latitude;

    @Value("${weather.api.longitude:-5.00}")
    private double longitude;

    public WeatherService(RestClient.Builder builder) {
        this.restClient = builder
                .baseUrl("https://api.open-meteo.com")
                .build();
    }

    // Récupérer la météo actuelle depuis Open-Meteo
    public WeatherDTO getCurrentWeather() {

        try {
            JsonNode response = restClient.get()
                    .uri(uriBuilder -> uriBuilder
                            .path("/v1/forecast")
                            .queryParam("latitude", latitude)
                            .queryParam("longitude", longitude)
                            .queryParam("current",
                                    "temperature_2m,relative_humidity_2m,"
                                    + "precipitation,wind_speed_10m,"
                                    + "surface_pressure")
                            .queryParam("timezone", "Africa/Casablanca")
                            .build())
                    .retrieve()
                    .body(JsonNode.class);

            if (response == null || !response.hasNonNull("current")) {
                throw new IllegalStateException(
                        "Aucune donnée météo reçue depuis Open-Meteo.");
            }

            JsonNode current = response.get("current");

            return new WeatherDTO(
                    "Fes",
                    "Morocco",
                    LocalDateTime.parse(current.get("time").asText()),
                    current.get("temperature_2m").asDouble(),
                    current.get("relative_humidity_2m").asDouble(),
                    current.get("precipitation").asDouble(),
                    current.get("wind_speed_10m").asDouble(),
                    current.get("surface_pressure").asDouble()
            );

        } catch (RestClientException exception) {
            throw new RuntimeException(
                    "Erreur lors de la récupération de la météo : "
                    + exception.getMessage(), exception);
        }
    }
}
