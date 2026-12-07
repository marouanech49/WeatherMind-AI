
package com.weathermind.config;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.client.RestClient;

@Configuration
public class RestClientConfig {

    @Value("${python.api.base-url:http://127.0.0.1:8000}")
    private String pythonApiBaseUrl;

    @Bean
    public RestClient.Builder restClientBuilder() {
        return RestClient.builder();
    }

    @Bean
    public RestClient pythonMlRestClient(RestClient.Builder builder) {
        return builder
                .baseUrl(pythonApiBaseUrl)
                .build();
    }
}
