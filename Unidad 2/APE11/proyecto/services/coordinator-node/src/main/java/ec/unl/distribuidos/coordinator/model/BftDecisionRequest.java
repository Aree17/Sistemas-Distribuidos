package ec.unl.distribuidos.coordinator.model;

public record BftDecisionRequest(String roundId, int participants, String mode, int timeoutMs) {
}
