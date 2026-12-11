package ec.unl.distribuidos.coordinator.controller;

import ec.unl.distribuidos.coordinator.model.BftDecisionRequest;
import ec.unl.distribuidos.coordinator.model.VoteMessage;
import ec.unl.distribuidos.coordinator.model.VotePlan;
import ec.unl.distribuidos.coordinator.service.BftService;
import org.springframework.http.ResponseEntity;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api/bft")
public class BftController {
    private final BftService service;
    public BftController(BftService service) { this.service = service; }
    @PostMapping("/emit") public ResponseEntity<Map<String, Object>> emit(@RequestBody VotePlan plan) { return ResponseEntity.ok(service.emit(plan)); }
    @PostMapping("/receive") public ResponseEntity<Map<String, Object>> receive(@RequestBody VoteMessage vote) { return ResponseEntity.ok(service.receive(vote)); }
    @GetMapping("/round/{roundId}") public Map<String, Object> view(@PathVariable String roundId, @RequestParam(defaultValue = "0") int participants) { return service.view(roundId, participants); }
    @PostMapping("/decide") public ResponseEntity<Map<String, Object>> decide(@RequestBody BftDecisionRequest request) { return ResponseEntity.ok(service.decide(request)); }
    @PostMapping("/round/{roundId}/publish") public Map<String, Object> publish(@PathVariable String roundId, @RequestBody Map<String, Object> decision) { return service.publish(roundId, decision); }
    @ExceptionHandler(IllegalArgumentException.class)
    public ResponseEntity<Map<String, Object>> invalid(IllegalArgumentException e) {
        return ResponseEntity.status(HttpStatus.BAD_REQUEST).body(Map.of("error", "INVALID", "message", String.valueOf(e.getMessage())));
    }
    @ExceptionHandler(IllegalStateException.class)
    public ResponseEntity<Map<String, Object>> conflict(IllegalStateException e) {
        return ResponseEntity.status(HttpStatus.CONFLICT).body(Map.of("error", "STATE", "message", String.valueOf(e.getMessage())));
    }
}
