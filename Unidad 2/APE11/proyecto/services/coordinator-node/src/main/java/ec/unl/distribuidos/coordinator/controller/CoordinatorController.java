package ec.unl.distribuidos.coordinator.controller;

import ec.unl.distribuidos.coordinator.model.CoordinatorMessage;
import ec.unl.distribuidos.coordinator.model.CoordinatorStatus;
import ec.unl.distribuidos.coordinator.service.BullyElectionService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/coordinator")
public class CoordinatorController {

    private final BullyElectionService electionService;

    public CoordinatorController(BullyElectionService electionService) {
        this.electionService = electionService;
    }

    @GetMapping("/status")
    public CoordinatorStatus status() {
        return electionService.status();
    }

    @PostMapping("/election")
    public ResponseEntity<String> election() {
        return ResponseEntity.accepted().body(electionService.startElection());
    }

    @PostMapping("/message")
    public ResponseEntity<String> message(@RequestBody CoordinatorMessage message) {
        return ResponseEntity.ok(electionService.receive(message));
    }
}
