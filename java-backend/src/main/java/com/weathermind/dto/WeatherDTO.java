
package com.weathermind.dto;

import java.time.LocalDateTime;

public record WeatherDTO(

        String city,

        String country,

        LocalDateTime observationTime,

        Double temperature,

        Double humidity,

        Double precipitation,

        Double windSpeed,

        Double surfacePressure

) {
}
