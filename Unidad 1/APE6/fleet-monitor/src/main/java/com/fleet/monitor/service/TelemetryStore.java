package com.fleet.monitor.service;

import org.springframework.stereotype.Component;

import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicInteger;

@Component
public class TelemetryStore {
    private final Map<String, List<String>> gpsByVehicle = new ConcurrentHashMap<>();
    private final AtomicInteger alertCount = new AtomicInteger();

    public void addGps(String vehicleId, String message) {
        gpsByVehicle
                .computeIfAbsent(vehicleId, key -> new CopyOnWriteArrayList<>())
                .add(message);
    }

    public List<String> gpsFor(String vehicleId) {
        return List.copyOf(gpsByVehicle.getOrDefault(vehicleId, List.of()));
    }

    public void addAlert(String message) {
        alertCount.incrementAndGet();
    }

    public int totalVehicles() {
        return gpsByVehicle.size();
    }

    public int activeAlerts() {
        return alertCount.get();
    }
}
