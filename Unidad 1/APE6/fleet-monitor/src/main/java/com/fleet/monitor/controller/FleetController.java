package com.fleet.monitor.controller;

import com.fleet.monitor.service.TelemetryStore;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Date;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/fleet")
public class FleetController {

    private final TelemetryStore telemetryStore;

    public FleetController(TelemetryStore telemetryStore) {
        this.telemetryStore = telemetryStore;
    }

    @GetMapping("/status")
    public ResponseEntity<Map<String, Object>> getFleetStatus() {
        Map<String, Object> status = new LinkedHashMap<>();
        status.put("totalVehicles", telemetryStore.totalVehicles());
        status.put("activeAlerts", telemetryStore.activeAlerts());
        status.put("timestamp", new Date());
        return ResponseEntity.ok(status);
    }

    @GetMapping("/vehicle/{id}/telemetria")
    public ResponseEntity<List<String>> getTelemetria(@PathVariable String id) {
        return ResponseEntity.ok(telemetryStore.gpsFor(id));
    }
}
