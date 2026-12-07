
package com.weathermind.dto;

import java.time.OffsetDateTime;
import java.util.List;

public record PredictionDTO(

        String city,
        String country,
        OffsetDateTime generated_at,
        OffsetDateTime last_observation_time,
        Integer forecast_horizon,
        List<ModelPredictionsDTO> predictions

) {

    public record ModelPredictionsDTO(
            String model,
            List<HourlyPredictionDTO> forecasts
    ) {
    }

    public record HourlyPredictionDTO(
            OffsetDateTime forecast_time,
            Integer horizon,
            String variable,
            Double predicted_value,
            String model
    ) {
    }
}
