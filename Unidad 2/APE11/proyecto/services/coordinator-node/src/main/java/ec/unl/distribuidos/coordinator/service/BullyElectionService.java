package ec.unl.distribuidos.coordinator.service;

import ec.unl.distribuidos.coordinator.model.CoordinatorMessage;
import ec.unl.distribuidos.coordinator.model.CoordinatorStatus;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.context.event.ApplicationReadyEvent;
import org.springframework.context.event.EventListener;
import org.springframework.stereotype.Service;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.time.Instant;
import java.util.Arrays;
import java.util.Comparator;
import java.util.List;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicReference;

@Service
public class BullyElectionService {

    private static final Logger log = LoggerFactory.getLogger(BullyElectionService.class);
    private static final String ELECTION = "ELECTION";
    private static final String COORDINATOR = "COORDINATOR";
    private static final String OK = "OK";
    private static final long REANNOUNCE_MS = 10_000;

    private final HttpClient httpClient = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(2))
            .build();
    private final int nodeId;
    private final String nodeName;
    private final List<Node> nodes;
    private final AtomicReference<Node> coordinator = new AtomicReference<>();
    private final AtomicReference<Instant> electedAt = new AtomicReference<>();
    private final AtomicBoolean electionInProgress = new AtomicBoolean();

    public BullyElectionService(
            @Value("${coordinator.node-id}") int nodeId,
            @Value("${coordinator.node-name}") String nodeName,
            @Value("${coordinator.cluster-nodes}") String clusterNodes) {
        this.nodeId = nodeId;
        this.nodeName = nodeName;
        this.nodes = Arrays.stream(clusterNodes.split(","))
                .map(String::trim)
                .filter(value -> !value.isBlank())
                .map(Node::parse)
                .sorted(Comparator.comparingInt(Node::id))
                .toList();
    }

    /**
     * APE11: the initial election starts only once the HTTP server accepts requests, so
     * announcements and ELECTION messages to this node are not lost during startup. The
     * coordinator then re-announces itself periodically so late or restarted nodes converge.
     */
    @EventListener(ApplicationReadyEvent.class)
    void startInitialElection() {
        Thread.startVirtualThread(() -> {
            sleep(1000);
            startElection();
            while (!Thread.currentThread().isInterrupted()) {
                sleep(REANNOUNCE_MS);
                Node current = coordinator.get();
                if (current != null && current.id() == nodeId) {
                    announce(true);
                }
            }
        });
    }

    public CoordinatorStatus status() {
        Node current = coordinator.get();
        return new CoordinatorStatus(
                nodeId,
                nodeName,
                true,
                current == null ? null : current.id(),
                current == null ? null : current.name(),
                electedAt.get(),
                electionInProgress.get());
    }

    public String startElection() {
        if (!electionInProgress.compareAndSet(false, true)) {
            return "Election already in progress";
        }

        try {
            log.info("Starting Bully election. Node id={}", nodeId);
            boolean higherNodeAnswered = false;
            for (Node node : higherNodes()) {
                if (send(node, new CoordinatorMessage(ELECTION, nodeId, 0, null)).contains(OK)) {
                    higherNodeAnswered = true;
                }
            }

            if (!higherNodeAnswered) {
                becomeCoordinator();
                return "Node " + nodeName + " elected as coordinator";
            }

            // APE11: if the higher node's COORDINATOR announcement never arrives, retry.
            Thread.startVirtualThread(() -> {
                sleep(5000);
                if (coordinator.get() == null) {
                    log.info("No COORDINATOR received after delegating; retrying election. Node id={}", nodeId);
                    startElection();
                }
            });
            return "Election delegated to a higher active node";
        } finally {
            electionInProgress.set(false);
        }
    }

    public String receive(CoordinatorMessage message) {
        if (ELECTION.equalsIgnoreCase(message.type())) {
            log.info("Received ELECTION from node {}", message.senderId());
            Node current = coordinator.get();
            if (current != null && current.id() == nodeId) {
                // APE11: already coordinator -> re-announce to the late node instead of ignoring it.
                Node sender = findNode(message.senderId());
                if (sender != null) {
                    Thread.startVirtualThread(() -> send(sender, new CoordinatorMessage(COORDINATOR, nodeId, nodeId, nodeName)));
                }
            } else {
                Thread.startVirtualThread(this::startElection);
            }
            return OK;
        }

        if (COORDINATOR.equalsIgnoreCase(message.type())) {
            if (message.coordinatorId() < nodeId) {
                // APE11 (Bully): a higher node never accepts a lower coordinator. Late/stale
                // announcements are rejected; the highest node re-announces itself to everyone.
                Node current = coordinator.get();
                log.info("Rejected COORDINATOR id={} (lower than this node {})", message.coordinatorId(), nodeId);
                if (current != null && current.id() == nodeId) {
                    Thread.startVirtualThread(() -> announce(false));
                } else if (current == null || current.id() < nodeId) {
                    Thread.startVirtualThread(this::startElection);
                }
                return OK;
            }
            Node elected = findNode(message.coordinatorId());
            Node previous = coordinator.getAndSet(elected == null
                    ? new Node(message.coordinatorId(), message.coordinatorName(), "unknown")
                    : elected);
            if (previous == null || previous.id() != message.coordinatorId()) {
                electedAt.set(Instant.now());
                log.info("Coordinator accepted: id={}, name={}", message.coordinatorId(), message.coordinatorName());
            }
            return OK;
        }

        return "Unknown message type";
    }

    private void becomeCoordinator() {
        Node self = findNode(nodeId);
        coordinator.set(self == null ? new Node(nodeId, nodeName, "self") : self);
        electedAt.set(Instant.now());
        log.info("Node {} is now the coordinator", nodeId);
        announce(false);
    }

    private void announce(boolean quiet) {
        CoordinatorMessage message = new CoordinatorMessage(COORDINATOR, nodeId, nodeId, nodeName);
        for (Node node : nodes) {
            if (node.id() != nodeId) {
                send(node, message, quiet);
            }
        }
    }

    private List<Node> higherNodes() {
        return nodes.stream().filter(node -> node.id() > nodeId).toList();
    }

    private Node findNode(int id) {
        return nodes.stream().filter(node -> node.id() == id).findFirst().orElse(null);
    }

    private String send(Node node, CoordinatorMessage message) {
        return send(node, message, false);
    }

    private String send(Node node, CoordinatorMessage message, boolean quiet) {
        String body = "{\"type\":\"" + message.type() + "\",\"senderId\":" + message.senderId()
                + ",\"coordinatorId\":" + message.coordinatorId() + ",\"coordinatorName\":"
                + jsonValue(message.coordinatorName()) + "}";
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create("http://" + node.host() + "/api/coordinator/message"))
                .timeout(Duration.ofSeconds(3))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        try {
            return httpClient.send(request, HttpResponse.BodyHandlers.ofString()).body();
        } catch (Exception exception) {
            if (!quiet) {
                log.warn("Node {} is unavailable: {}", node.id(), exception.getMessage());
            }
            return "";
        }
    }

    private static String jsonValue(String value) {
        return value == null ? "null" : "\"" + value.replace("\"", "\\\"") + "\"";
    }

    private static void sleep(long milliseconds) {
        try {
            Thread.sleep(milliseconds);
        } catch (InterruptedException exception) {
            Thread.currentThread().interrupt();
        }
    }

    private record Node(int id, String name, String host) {
        private static Node parse(String value) {
            String[] parts = value.split(":", 3);
            if (parts.length != 3) {
                throw new IllegalArgumentException("CLUSTER_NODES must use id:name:host format");
            }
            return new Node(Integer.parseInt(parts[0]), parts[1], parts[2]);
        }
    }
}
