package ec.unl.distribuidos.coordinator.service;

import ec.unl.distribuidos.coordinator.model.VoteMessage;
import ec.unl.distribuidos.coordinator.model.VotePlan;
import org.junit.jupiter.api.Test;

import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.Mockito.mock;

class BftServiceTest {
    private static final String NODES = "1:n1:n1:8080,2:n2:n2:8080,3:n3:n3:8080,4:n4:n4:8080";

    @Test
    void receiverDistinguishesDuplicateAndContradictionAndIsolatesRounds() {
        BftService service = new BftService(1, NODES, mock(BullyElectionService.class));
        VoteMessage first = new VoteMessage("r1", "tx-1", BftService.PROPOSAL, 2, 1, "SI");
        assertEquals("ACCEPTED", service.receive(first).get("result"));
        assertEquals("DUPLICATE", service.receive(first).get("result"));
        assertEquals("CONTRADICTION", service.receive(new VoteMessage("r1", "tx-1", BftService.PROPOSAL, 2, 1, "NO")).get("result"));
        assertEquals("ACCEPTED", service.receive(new VoteMessage("r2", "tx-2", BftService.PROPOSAL, 2, 1, "NO")).get("result"));
        assertEquals("r2", service.view("r2", 4).get("roundId"));
    }

    @Test
    void rejectsInvalidVotesWrongRecipientAndProposal() {
        BftService service = new BftService(1, NODES, mock(BullyElectionService.class));
        assertThrows(IllegalArgumentException.class, () -> service.receive(new VoteMessage("r", "tx", BftService.PROPOSAL, 2, 1, "MAYBE")));
        assertThrows(IllegalArgumentException.class, () -> service.receive(new VoteMessage("r", "tx", BftService.PROPOSAL, 2, 3, "SI")));
        assertThrows(IllegalArgumentException.class, () -> service.emit(new VotePlan("r", "tx", "Other proposal", Map.of(1, "SI"))));
    }
}
