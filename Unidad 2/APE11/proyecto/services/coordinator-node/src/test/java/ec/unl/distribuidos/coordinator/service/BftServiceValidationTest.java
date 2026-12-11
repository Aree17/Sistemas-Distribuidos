package ec.unl.distribuidos.coordinator.service;

import com.sun.net.httpserver.HttpServer;
import ec.unl.distribuidos.coordinator.model.BftDecisionRequest;
import ec.unl.distribuidos.coordinator.model.CoordinatorStatus;
import ec.unl.distribuidos.coordinator.model.VoteMessage;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import java.util.stream.IntStream;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

/**
 * Decision-level checks for BftService: N in-process nodes expose their real
 * views over local HTTP (JDK HttpServer) so the coordinator gathers them exactly
 * as it does in Docker. Votes are injected with receive(), i.e. the same entry
 * point that /api/bft/receive uses.
 */
class BftServiceValidationTest {
    private final List<HttpServer> servers = new ArrayList<>();

    @AfterEach
    void stopServers() { servers.forEach(s -> s.stop(0)); }

    /** Starts n nodes on loopback; node n is the stable Bully coordinator. */
    private BftService[] cluster(int n) throws IOException {
        int[] ports = new int[n + 1];
        HttpServer[] created = new HttpServer[n + 1];
        for (int id = 1; id <= n; id++) {
            created[id] = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
            ports[id] = created[id].getAddress().getPort();
        }
        String nodes = IntStream.rangeClosed(1, n).mapToObj(id -> id + ":n" + id + ":127.0.0.1:" + ports[id]).collect(Collectors.joining(","));
        BftService[] services = new BftService[n + 1];
        for (int id = 1; id <= n; id++) {
            BullyElectionService election = mock(BullyElectionService.class);
            when(election.status()).thenReturn(new CoordinatorStatus(id, "n" + id, true, n, "n" + n, Instant.now(), false));
            services[id] = new BftService(id, nodes, election);
            BftService self = services[id];
            created[id].createContext("/api/bft/round/", exchange -> {
                String round = exchange.getRequestURI().getPath().substring("/api/bft/round/".length());
                byte[] body = new tools.jackson.databind.ObjectMapper().writeValueAsString(self.view(round, 0)).getBytes(StandardCharsets.UTF_8);
                exchange.getResponseHeaders().add("Content-Type", "application/json");
                exchange.sendResponseHeaders(200, body.length);
                try (OutputStream out = exchange.getResponseBody()) { out.write(body); }
            });
            created[id].start();
            servers.add(created[id]);
        }
        return services;
    }

    private static void send(BftService[] nodes, String round, int sender, int recipient, String vote) {
        nodes[recipient].receive(new VoteMessage(round, "tx-" + round, BftService.PROPOSAL, sender, recipient, vote));
    }

    /** Honest sender: same vote to every recipient. */
    private static void honest(BftService[] nodes, String round, int sender, String vote) {
        for (int r = 1; r < nodes.length; r++) send(nodes, round, sender, r, vote);
    }

    /** Byzantine sender: SI to the coordinator (last node), NO to everyone else. */
    private static void equivocate(BftService[] nodes, String round, int sender) {
        int n = nodes.length - 1;
        for (int r = 1; r <= n; r++) send(nodes, round, sender, r, r == n ? "SI" : "NO");
    }

    private static Map<String, Object> decide(BftService[] nodes, String round, String mode, int timeoutMs) {
        int n = nodes.length - 1;
        return nodes[n].decide(new BftDecisionRequest(round, n, mode, timeoutMs));
    }

    @Test
    void allYesApprovesWithStrictMajority() throws IOException {
        BftService[] nodes = cluster(4);
        for (int s = 1; s <= 4; s++) honest(nodes, "yes", s, "SI");
        Map<String, Object> r = decide(nodes, "yes", "simple", 0);
        assertEquals("APROBADA", r.get("decision"));
        assertEquals(3, r.get("threshold"));
        assertEquals(4L, r.get("yes"));
        assertEquals(0, r.get("missing"));
        assertEquals(List.of(), r.get("equivocators"));
    }

    @Test
    void allNoRejects() throws IOException {
        BftService[] nodes = cluster(4);
        for (int s = 1; s <= 4; s++) honest(nodes, "no", s, "NO");
        Map<String, Object> r = decide(nodes, "no", "simple", 0);
        assertEquals("RECHAZADA", r.get("decision"));
        assertEquals(4L, r.get("no"));
    }

    @Test
    void twoToTwoTieHasNoConsensus() throws IOException {
        BftService[] nodes = cluster(4);
        honest(nodes, "tie", 1, "NO");
        honest(nodes, "tie", 2, "SI");
        honest(nodes, "tie", 3, "NO");
        honest(nodes, "tie", 4, "SI");
        Map<String, Object> r = decide(nodes, "tie", "simple", 0);
        assertEquals("SIN_CONSENSO", r.get("decision"));
        assertEquals(2L, r.get("yes"));
        assertEquals(2L, r.get("no"));
    }

    @Test
    void duplicateRetransmissionIsNotCountedTwiceNorAsEquivocation() throws IOException {
        BftService[] nodes = cluster(4);
        for (int s = 1; s <= 4; s++) honest(nodes, "dup", s, s == 1 ? "NO" : "SI");
        send(nodes, "dup", 1, 4, "NO"); // retransmission
        Map<String, Object> r = decide(nodes, "dup", "reinforced", 0);
        assertEquals(1L, r.get("no"));
        assertEquals(List.of(), r.get("equivocators"));
        assertEquals("APROBADA", r.get("decision"));
    }

    @Test
    void honestDifferentVotesAreNotEquivocation() throws IOException {
        BftService[] nodes = cluster(4);
        for (int s = 1; s <= 4; s++) honest(nodes, "mixed", s, s <= 2 ? "SI" : "NO");
        assertEquals(List.of(), decide(nodes, "mixed", "reinforced", 0).get("equivocators"));
    }

    @Test
    void roundsAreIsolated() throws IOException {
        BftService[] nodes = cluster(4);
        for (int s = 1; s <= 4; s++) honest(nodes, "ra", s, "SI");
        for (int s = 1; s <= 4; s++) honest(nodes, "rb", s, "NO");
        assertEquals("APROBADA", decide(nodes, "ra", "simple", 0).get("decision"));
        assertEquals("RECHAZADA", decide(nodes, "rb", "simple", 0).get("decision"));
    }

    @Test
    void timeoutReportsMissingVotesWithoutConsensus() throws IOException {
        BftService[] nodes = cluster(4);
        honest(nodes, "slow", 1, "SI");
        honest(nodes, "slow", 4, "SI");
        long start = System.nanoTime();
        Map<String, Object> r = decide(nodes, "slow", "simple", 200);
        long elapsedMs = (System.nanoTime() - start) / 1_000_000;
        assertTrue(elapsedMs >= 200, "decide must wait for the timeout before closing the round");
        assertEquals(true, r.get("timedOut"));
        assertEquals(2, r.get("missing"));
        assertEquals("SIN_CONSENSO", r.get("decision"));
    }

    @Test
    void equivocationIsDetectedAcrossReceiversAndExcludedOnlyInReinforcedMode() throws IOException {
        BftService[] nodes = cluster(4);
        equivocate(nodes, "eq", 1);
        for (int s = 2; s <= 4; s++) honest(nodes, "eq", s, "SI");
        Map<String, Object> simple = decide(nodes, "eq", "simple", 0);
        Map<String, Object> reinforced = decide(nodes, "eq", "reinforced", 0);
        assertEquals(List.of(1), simple.get("equivocators"));
        assertEquals(List.of(), simple.get("excluded"));
        assertEquals(4L, simple.get("yes"));
        assertEquals(List.of(1), reinforced.get("excluded"));
        assertEquals(3L, reinforced.get("yes"));
        assertEquals("APROBADA", reinforced.get("decision"));
    }

    @Test
    void twoByzantineWithSplitHonestDivergeBetweenModes() throws IOException {
        // N=4, f=2 (outside N>=3f+1): byzantine 1 and 2 tell the coordinator SI.
        BftService[] nodes = cluster(4);
        equivocate(nodes, "f2", 1);
        equivocate(nodes, "f2", 2);
        honest(nodes, "f2", 3, "SI");
        honest(nodes, "f2", 4, "NO");
        Map<String, Object> simple = decide(nodes, "f2", "simple", 0);
        Map<String, Object> reinforced = decide(nodes, "f2", "reinforced", 0);
        assertEquals("APROBADA", simple.get("decision"), "simple majority is fooled by the equivocators");
        // Local views of receivers diverge: honest node 3 saw NO from both equivocators.
        assertEquals("RECHAZADA", nodes[3].view("f2", 4).get("tentativeDecision"));
        assertEquals("APROBADA", nodes[4].view("f2", 4).get("tentativeDecision"));
        assertEquals(List.of(1, 2), reinforced.get("excluded"));
        assertEquals("SIN_CONSENSO", reinforced.get("decision"));
    }

    @Test
    void reinforcedQuorumIsFiveForSevenNodesAndToleratesTwoByzantine() throws IOException {
        BftService[] nodes = cluster(7);
        equivocate(nodes, "n7", 1);
        equivocate(nodes, "n7", 2);
        for (int s = 3; s <= 7; s++) honest(nodes, "n7", s, "SI");
        Map<String, Object> r = decide(nodes, "n7", "reinforced", 0);
        assertEquals(5, r.get("threshold"));
        assertEquals(5L, r.get("yes"));
        assertEquals("APROBADA", r.get("decision"));
        assertEquals(4, decide(nodes, "n7", "simple", 0).get("threshold"));
    }

    @Test
    void decisionRequiresStableCoordinatorAndValidParameters() throws IOException {
        BftService[] nodes = cluster(4);
        assertThrows(IllegalStateException.class, () -> nodes[1].decide(new BftDecisionRequest("x", 4, "simple", 0)));
        assertThrows(IllegalArgumentException.class, () -> nodes[4].decide(new BftDecisionRequest("x", 4, "pbft", 0)));
        assertThrows(IllegalArgumentException.class, () -> nodes[4].decide(new BftDecisionRequest("x", 4, "simple", 9000)));
        assertThrows(IllegalArgumentException.class, () -> nodes[4].decide(new BftDecisionRequest("x", 9, "simple", 0)));
        assertThrows(IllegalArgumentException.class, () -> nodes[1].receive(new VoteMessage("x", "tx", BftService.PROPOSAL, 99, 1, "SI")));
        assertThrows(IllegalArgumentException.class, () -> nodes[1].receive(new VoteMessage(" ", "tx", BftService.PROPOSAL, 2, 1, "SI")));
        assertFalse(nodes[4].view("never", 4).get("observations").toString().contains("senderId"));
    }
}
