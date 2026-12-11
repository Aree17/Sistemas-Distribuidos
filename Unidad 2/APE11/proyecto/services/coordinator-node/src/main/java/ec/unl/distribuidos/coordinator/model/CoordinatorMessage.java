package ec.unl.distribuidos.coordinator.model;

public record CoordinatorMessage(
        String type,
        int senderId,
        int coordinatorId,
        String coordinatorName
) {
}
