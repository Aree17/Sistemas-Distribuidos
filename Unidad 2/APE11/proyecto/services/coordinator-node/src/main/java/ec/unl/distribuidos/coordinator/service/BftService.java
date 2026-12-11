package ec.unl.distribuidos.coordinator.service;

import ec.unl.distribuidos.coordinator.model.BftDecisionRequest;
import ec.unl.distribuidos.coordinator.model.CoordinatorStatus;
import ec.unl.distribuidos.coordinator.model.VoteMessage;
import ec.unl.distribuidos.coordinator.model.VotePlan;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentMap;

@Service
public class BftService {
    public static final String PROPOSAL = "Aprobar Transacción";
    private static final Logger log = LoggerFactory.getLogger(BftService.class);
    private final int nodeId;
    private final Map<Integer, Node> nodes;
    private final BullyElectionService election;
    private final HttpClient client = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(2)).build();
    private final ConcurrentMap<String, ConcurrentMap<Integer, ConcurrentMap<Integer, Set<String>>>> rounds = new ConcurrentHashMap<>();
    private final ConcurrentMap<String, Map<String, Object>> published = new ConcurrentHashMap<>();
    private final ConcurrentMap<String, String> transactionByRound = new ConcurrentHashMap<>();

    public BftService(@Value("${coordinator.node-id}") int nodeId,
                      @Value("${coordinator.cluster-nodes}") String clusterNodes,
                      BullyElectionService election) {
        this.nodeId = nodeId;
        this.election = election;
        Map<Integer, Node> parsed = new HashMap<>();
        for (String entry : clusterNodes.split(",")) {
            String[] part = entry.trim().split(":");
            if (part.length == 4) parsed.put(Integer.parseInt(part[0]), new Node(part[1], part[2], Integer.parseInt(part[3])));
        }
        this.nodes = Map.copyOf(parsed);
    }

    public Map<String, Object> emit(VotePlan plan) {
        validateRound(plan.roundId(), plan.transactionId(), plan.proposal());
        bindTransaction(plan.roundId(), plan.transactionId());
        if (plan.recipients() == null || plan.recipients().isEmpty()) throw new IllegalArgumentException("recipients must not be empty");
        List<Map<String, Object>> sent = new ArrayList<>();
        for (Map.Entry<Integer, String> target : plan.recipients().entrySet().stream().sorted(Map.Entry.comparingByKey()).toList()) {
            Node receiver = nodes.get(target.getKey());
            String vote = normalizeVote(target.getValue());
            if (receiver == null) throw new IllegalArgumentException("unknown recipient " + target.getKey());
            VoteMessage message = new VoteMessage(plan.roundId(), plan.transactionId(), plan.proposal(), nodeId, target.getKey(), vote);
            String response = post(receiver, "/api/bft/receive", json(message));
            log.info("BFT SEND round={} sender={} recipient={} vote={} response={}", plan.roundId(), nodeId, target.getKey(), vote, response);
            sent.add(Map.of("senderId", nodeId, "recipientId", target.getKey(), "vote", vote, "response", response));
        }
        return Map.of("nodeId", nodeId, "roundId", plan.roundId(), "sent", sent);
    }

    public Map<String, Object> receive(VoteMessage vote) {
        validateRound(vote.roundId(), vote.transactionId(), vote.proposal());
        bindTransaction(vote.roundId(), vote.transactionId());
        if (vote.recipientId() != nodeId) throw new IllegalArgumentException("recipientId does not match this node");
        if (!nodes.containsKey(vote.senderId())) throw new IllegalArgumentException("unknown sender");
        String normalized = normalizeVote(vote.vote());
        Set<String> votes = rounds.computeIfAbsent(vote.roundId(), ignored -> new ConcurrentHashMap<>())
                .computeIfAbsent(nodeId, ignored -> new ConcurrentHashMap<>())
                .computeIfAbsent(vote.senderId(), ignored -> ConcurrentHashMap.newKeySet());
        boolean fresh = votes.add(normalized);
        String result = fresh ? (votes.size() == 1 ? "ACCEPTED" : "CONTRADICTION") : "DUPLICATE";
        log.info("BFT RECEIVE round={} recipient={} sender={} vote={} result={}", vote.roundId(), nodeId, vote.senderId(), normalized, result);
        return Map.of("result", result, "roundId", vote.roundId(), "recipientId", nodeId, "senderId", vote.senderId(), "votes", votes.stream().sorted().toList());
    }

    public Map<String, Object> view(String roundId, int participants) {
        ConcurrentMap<Integer, ConcurrentMap<Integer, Set<String>>> byReceiver = rounds.get(roundId);
        Map<Integer, List<Map<String, Object>>> view = new HashMap<>();
        if (byReceiver != null) byReceiver.forEach((receiver, senders) -> {
            List<Map<String, Object>> observations = new ArrayList<>();
            senders.forEach((sender, votes) -> votes.forEach(vote -> observations.add(Map.of("senderId", sender, "recipientId", receiver, "vote", vote))));
            observations.sort(Comparator.comparing((Map<String, Object> x) -> (Integer) x.get("senderId")).thenComparing(x -> (String) x.get("vote")));
            view.put(receiver, observations);
        });
        List<Map<String, Object>> localObservations = view.values().stream().flatMap(List::stream).toList();
        Map<Integer, Set<String>> local = byReceiver(localObservations, nodeId);
        Map<Integer, String> localVotes = new HashMap<>();
        local.forEach((sender, values) -> { if (sender <= participants && values.size() == 1) localVotes.put(sender, values.iterator().next()); });
        long yes = localVotes.values().stream().filter("SI"::equals).count();
        long no = localVotes.values().stream().filter("NO"::equals).count();
        int threshold = participants > 0 ? participants / 2 + 1 : 0;
        String tentative = threshold == 0 ? "SIN_EVALUAR" : yes >= threshold ? "APROBADA" : no >= threshold ? "RECHAZADA" : "SIN_CONSENSO";
        return Map.of("nodeId", nodeId, "roundId", roundId, "observations", view,
                "localVotes", localVotes, "tentativeDecision", tentative,
                "decision", published.getOrDefault(roundId, Map.of()));
    }

    public Map<String, Object> decide(BftDecisionRequest request) {
        if (request.participants() < 1 || request.participants() > nodes.size()) throw new IllegalArgumentException("participants out of range");
        if (request.timeoutMs() < 0 || request.timeoutMs() > 5000) throw new IllegalArgumentException("timeoutMs must be 0..5000");
        if (request.mode() == null || !(request.mode().equalsIgnoreCase("simple") || request.mode().equalsIgnoreCase("reinforced")))
            throw new IllegalArgumentException("mode must be simple or reinforced");
        CoordinatorStatus status = election.status();
        if (status.coordinatorId() == null || status.coordinatorId() != nodeId || status.electionInProgress())
            throw new IllegalStateException("BFT decision must run on the stable Bully coordinator");

        long deadline = System.nanoTime() + Duration.ofMillis(request.timeoutMs()).toNanos();
        while (coordinatorSenderCount(request.roundId(), request.participants()) < request.participants() && System.nanoTime() < deadline) {
            try { Thread.sleep(25); } catch (InterruptedException e) { Thread.currentThread().interrupt(); break; }
        }

        List<Map<String, Object>> all = new ArrayList<>();
        int n = request.participants();
        for (int id = 1; id <= n; id++) {
            Node target = nodes.get(id);
            if (target == null) throw new IllegalArgumentException("missing configured node " + id);
            try {
                String body = get(target, "/api/bft/round/" + request.roundId() + "?participants=" + n);
                all.addAll(extractObservations(body));
            } catch (Exception e) {
                log.warn("BFT VIEW missing round={} node={} error={}", request.roundId(), id, e.getMessage());
            }
        }
        Map<Integer, Set<String>> bySender = new HashMap<>();
        for (Map<String, Object> observation : all) {
            int sender = ((Number) observation.get("senderId")).intValue();
            if (sender <= n) bySender.computeIfAbsent(sender, ignored -> new HashSet<>()).add((String) observation.get("vote"));
        }
        List<Integer> equivocators = bySender.entrySet().stream().filter(e -> e.getValue().size() > 1).map(Map.Entry::getKey).sorted().toList();
        Map<Integer, Set<String>> coordinatorVotes = byReceiver(all, nodeId);
        boolean reinforced = request.mode().equalsIgnoreCase("reinforced");
        Set<Integer> excluded = reinforced ? new HashSet<>(equivocators) : Set.of();
        Map<Integer, String> counted = new HashMap<>();
        Map<Integer, Set<String>> source = reinforced ? bySender : coordinatorVotes;
        source.forEach((sender, votes) -> {
            if (sender >= 1 && sender <= n && !excluded.contains(sender) && votes.size() == 1) counted.put(sender, votes.iterator().next());
        });
        long yes = counted.values().stream().filter("SI"::equals).count();
        long no = counted.values().stream().filter("NO"::equals).count();
        int q = reinforced ? (n + (n - 1) / 3) / 2 + 1 : n / 2 + 1;
        String decision = yes >= q ? "APROBADA" : no >= q ? "RECHAZADA" : "SIN_CONSENSO";
        Map<String, Object> result = new HashMap<>();
        result.put("roundId", request.roundId()); result.put("coordinatorId", nodeId); result.put("participants", n);
        result.put("mode", reinforced ? "reinforced" : "simple"); result.put("threshold", q);
        int observedSenders = reinforced
                ? (int) bySender.keySet().stream().filter(id -> id >= 1 && id <= n).count()
                : coordinatorSenderCount(request.roundId(), n);
        result.put("yes", yes); result.put("no", no); result.put("missing", n - observedSenders);
        result.put("equivocators", equivocators); result.put("excluded", reinforced ? equivocators : List.of());
        result.put("decision", decision); result.put("counted", counted); result.put("views", all);
        result.put("timedOut", observedSenders < n);
        result.put("identityAuthenticated", false);
        result.put("meetsN3f1", n >= 3 * ((n - 1) / 3) + 1);
        published.put(request.roundId(), Map.copyOf(result));
        log.info("BFT DECISION round={} coordinator={} mode={} n={} q={} yes={} no={} equivocators={} result={}", request.roundId(), nodeId, request.mode(), n, q, yes, no, equivocators, decision);
        return result;
    }

    private int coordinatorSenderCount(String roundId, int n) {
        var receivers = rounds.get(roundId);
        if (receivers == null) return 0;
        var senders = receivers.get(nodeId);
        if (senders == null) return 0;
        return (int) senders.keySet().stream().filter(id -> id >= 1 && id <= n).count();
    }

    private void bindTransaction(String roundId, String transactionId) {
        String existing = transactionByRound.putIfAbsent(roundId, transactionId);
        if (existing != null && !existing.equals(transactionId)) throw new IllegalArgumentException("transactionId cannot change within a round");
    }

    public Map<String, Object> publish(String roundId, Map<String, Object> decision) {
        if (!nodes.containsKey(((Number) decision.getOrDefault("coordinatorId", -1)).intValue())) throw new IllegalArgumentException("invalid coordinator");
        published.put(roundId, Map.copyOf(decision));
        log.info("BFT PUBLISH round={} node={} result={}", roundId, nodeId, decision.get("decision"));
        return Map.of("nodeId", nodeId, "roundId", roundId, "decision", decision.get("decision"));
    }

    private static Map<Integer, Set<String>> byReceiver(List<Map<String, Object>> observations, int receiver) {
        Map<Integer, Set<String>> result = new HashMap<>();
        for (Map<String, Object> x : observations) if (((Number) x.get("recipientId")).intValue() == receiver)
            result.computeIfAbsent(((Number) x.get("senderId")).intValue(), ignored -> new HashSet<>()).add((String) x.get("vote"));
        return result;
    }

    @SuppressWarnings("unchecked")
    private static List<Map<String, Object>> extractObservations(String json) {
        try {
            var mapper = new tools.jackson.databind.ObjectMapper();
            Map<String, Object> response = mapper.readValue(json, Map.class);
            Map<String, List<Map<String, Object>>> observations = (Map<String, List<Map<String, Object>>>) response.get("observations");
            return observations.values().stream().flatMap(List::stream).toList();
        } catch (Exception e) { throw new IllegalStateException("invalid peer view", e); }
    }

    private void validateRound(String round, String transaction, String proposal) {
        if (round == null || round.isBlank() || transaction == null || transaction.isBlank()) throw new IllegalArgumentException("roundId and transactionId are required");
        if (!PROPOSAL.equals(proposal)) throw new IllegalArgumentException("unsupported proposal");
    }
    private static String normalizeVote(String vote) {
        if (vote == null || !(vote.equalsIgnoreCase("SI") || vote.equalsIgnoreCase("NO"))) throw new IllegalArgumentException("vote must be SI or NO");
        return vote.toUpperCase();
    }
    private static String json(Object value) { try { return new tools.jackson.databind.ObjectMapper().writeValueAsString(value); } catch (Exception e) { throw new IllegalStateException(e); } }
    private String post(Node node, String path, String body) {
        HttpRequest request = HttpRequest.newBuilder(URI.create(node.url() + path)).timeout(Duration.ofSeconds(3)).header("Content-Type", "application/json").POST(HttpRequest.BodyPublishers.ofString(body)).build();
        try { return client.send(request, HttpResponse.BodyHandlers.ofString()).body(); } catch (Exception e) { throw new IllegalStateException("delivery to node failed: " + node.name(), e); }
    }
    private String get(Node node, String path) throws Exception {
        HttpRequest request = HttpRequest.newBuilder(URI.create(node.url() + path)).timeout(Duration.ofSeconds(3)).GET().build();
        HttpResponse<String> response = client.send(request, HttpResponse.BodyHandlers.ofString());
        if (response.statusCode() >= 300) throw new IllegalStateException("peer returned " + response.statusCode());
        return response.body();
    }
    private record Node(String name, String host, int port) { String url() { return "http://" + host + ":" + port; } }
}
