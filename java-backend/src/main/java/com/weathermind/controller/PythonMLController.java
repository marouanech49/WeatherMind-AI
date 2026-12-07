
package com.weathermind.controller;

import java.util.Map;
import com.weathermind.dto.PredictionDTO;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.weathermind.service.PythonMLService;

@RestController
@RequestMapping("/api/python")
public class PythonMLController {

    private final PythonMLService pythonMLService;

    public PythonMLController(PythonMLService pythonMLService) {
        this.pythonMLService = pythonMLService;
    }

    @GetMapping("/health")
    public ResponseEntity<Map<String, Object>> checkPythonHealth() {
        return ResponseEntity.ok(
                pythonMLService.checkPythonHealth()
        );
    }

    @GetMapping("/predictions")
    public ResponseEntity<PredictionDTO> getPredictions() {
        return ResponseEntity.ok(pythonMLService.getPredictions());
    }
}
