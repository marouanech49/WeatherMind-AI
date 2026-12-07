
package com.weathermind.service;

import java.util.Map;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.http.HttpStatusCode;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

import com.weathermind.dto.PredictionDTO;

@Service
public class PythonMLService {

    private final RestClient pythonMlRestClient;

    public PythonMLService(
            @Qualifier("pythonMlRestClient") RestClient pythonMlRestClient) {
        this.pythonMlRestClient = pythonMlRestClient;
    }

    // Vérifier l'état de l'API Python
    public Map<String, Object> checkPythonHealth() {
        try {
            return pythonMlRestClient.get()
                    .uri("/api/v1/health")
                    .retrieve()
                    .body(Map.class);

        } catch (RestClientException exception) {
            throw new RuntimeException(
                    "Impossible de contacter l'API Python : "
                    + exception.getMessage(), exception);
        }
    }

    // Récupérer les prédictions météo avec le DTO
    public PredictionDTO getPredictions() {
        try {
            return pythonMlRestClient.get()
                    .uri("/api/v1/predictions")
                    .retrieve()
                    .onStatus(HttpStatusCode::isError, (request, response) -> {
                        throw new RuntimeException(
                                "Erreur de l'API Python : "
                                + response.getStatusCode());
                    })
                    .body(PredictionDTO.class);

        } catch (RestClientException exception) {
            throw new RuntimeException(
                    "Erreur lors de la récupération des prédictions : "
                    + exception.getMessage(), exception);
        }
    }
}
