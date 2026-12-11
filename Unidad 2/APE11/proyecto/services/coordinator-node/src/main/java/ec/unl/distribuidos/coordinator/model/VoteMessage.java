package ec.unl.distribuidos.coordinator.model;

public record VoteMessage(
        String roundId,
        String transactionId,
        String proposal,
        int senderId,
        int recipientId,
        String vote) {
}
