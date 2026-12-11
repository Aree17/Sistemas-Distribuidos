package ec.unl.distribuidos.coordinator.model;

import java.time.Instant;

public record CoordinatorStatus(
        int nodeId,
        String nodeName,
        boolean active,
        Integer coordinatorId,
        String coordinatorName,
        Instant electedAt,
        boolean electionInProgress
) {
}
