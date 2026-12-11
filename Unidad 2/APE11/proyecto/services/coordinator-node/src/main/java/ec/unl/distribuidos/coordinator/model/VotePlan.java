package ec.unl.distribuidos.coordinator.model;

import java.util.Map;

public record VotePlan(
        String roundId,
        String transactionId,
        String proposal,
        Map<Integer, String> recipients) {
}
