package com.fleet.monitor.consumer;

import com.fleet.monitor.config.RabbitMQConfig;
import com.fleet.monitor.service.TelemetryStore;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.amqp.rabbit.annotation.RabbitListener;
import org.springframework.stereotype.Component;

import java.util.regex.Matcher;
import java.util.regex.Pattern;

@Component
public class GpsConsumer {
    private static final Logger log = LoggerFactory.getLogger(GpsConsumer.class);
    private static final Pattern VEHICLE_ID = Pattern.compile("\"vehicle_id\"\\s*:\\s*\"([^\"]+)\"");

    private final TelemetryStore telemetryStore;

    public GpsConsumer(TelemetryStore telemetryStore) {
        this.telemetryStore = telemetryStore;
    }

    @RabbitListener(queues = RabbitMQConfig.GPS_QUEUE)
    public void consumeGps(String message) {
        try {
            log.info("GPS recibido desde la red: {}", message);
            Matcher matcher = VEHICLE_ID.matcher(message);
            String vehicleId = matcher.find() ? matcher.group(1) : "desconocido";
            telemetryStore.addGps(vehicleId, message);
        } catch (Exception e) {
            log.error("Error procesando GPS: {}", e.getMessage());
        }
    }
}
