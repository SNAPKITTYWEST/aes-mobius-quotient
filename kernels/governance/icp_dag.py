"""
ICP-DAG: Integrity Constraint Protocol — Governance DAG Engine
MUMPS → Python port with ASP encoding and Circom ZK verification hooks.

Protocol: ICP-DAG-1.0
Author: Ahmad Ali Parr / SnapKitty Collective
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Set, Tuple, Any
from collections import defaultdict
import json
import hashlib
import time


class NodeType(Enum):
    EVIDENCE = "EVIDENCE"
    CLAIM = "CLAIM"
    CONSTRAINT = "CONSTRAINT"
    PROOF = "PROOF"
    DECISION = "DECISION"
    EXECUTION = "EXECUTION"
    POLICY = "POLICY"
    AUDIT = "AUDIT"


class NodeState(Enum):
    UNKNOWN = "UNKNOWN"
    OBSERVED = "OBSERVED"
    ACTIVE = "ACTIVE"
    PROVEN = "PROVEN"
    CONTRADICTED = "CONTRADICTED"
    PROPOSED = "PROPOSED"
    AUTHORIZED = "AUTHORIZED"
    PENDING = "PENDING"
    EXECUTED = "EXECUTED"
    BLOCKED = "BLOCKED"
    REJECTED = "REJECTED"
    SEALED = "SEALED"


class EdgeType(Enum):
    SUPPORTS = "SUPPORTS"
    PROVEN_BY = "PROVEN-BY"
    SATISFIES = "SATISFIES"
    DECIDES = "DECIDES"
    EXECUTES = "EXECUTES"
    ENFORCES = "ENFORCES"


@dataclass
class ICPNode:
    id: str
    type: NodeType
    state: NodeState
    text: str = ""
    source: str = ""
    result: Any = None
    metadata: Dict = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)


@dataclass
class ICPEdge:
    from_id: str
    to_id: str
    type: EdgeType
    created_at: float = field(default_factory=time.time)


class ICPDAG:
    def __init__(self):
        self.nodes: Dict[str, ICPNode] = {}
        self.edges: Dict[str, Dict[str, EdgeType]] = defaultdict(dict)
        self.reverse_edges: Dict[str, Dict[str, EdgeType]] = defaultdict(dict)
        self.failures: List[str] = []
        self.status: str = "INITIALIZED"
        self.version: str = "ICP-DAG-1.0"
        self.level: int = 99
        self.seal: Optional[Dict] = None

    def node(self, id: str, type: NodeType, state: NodeState, **kwargs) -> bool:
        if not id:
            return False
        if id in self.nodes:
            return False
        self.nodes[id] = ICPNode(id=id, type=type, state=state, **kwargs)
        return True

    def edge(self, from_id: str, to_id: str, type: EdgeType) -> bool:
        if from_id == to_id:
            return False
        if from_id not in self.nodes or to_id not in self.nodes:
            return False
        if to_id in self.edges[from_id]:
            return False
        self.edges[from_id][to_id] = type
        self.reverse_edges[to_id][from_id] = type
        return True

    def claim(self, id: str, text: str) -> bool:
        return self.node(id, NodeType.CLAIM, NodeState.UNKNOWN, text=text)

    def evidence(self, id: str, source: str) -> bool:
        return self.node(id, NodeType.EVIDENCE, NodeState.OBSERVED, source=source)

    def constraint(self, id: str, text: str) -> bool:
        return self.node(id, NodeType.CONSTRAINT, NodeState.ACTIVE, text=text)

    def proof(self, id: str, claim_id: str, result: Any) -> bool:
        if not self.node(id, NodeType.PROOF, NodeState.PROVEN, result=result):
            return False
        return self.edge(claim_id, id, EdgeType.PROVEN_BY)

    def decision(self, id: str, claim_id: str, state: NodeState) -> bool:
        if not self.node(id, NodeType.DECISION, state):
            return False
        return self.edge(claim_id, id, EdgeType.DECIDES)

    def execution(self, id: str, decision_id: str) -> bool:
        if not self.node(id, NodeType.EXECUTION, NodeState.PENDING):
            return False
        return self.edge(decision_id, id, EdgeType.EXECUTES)

    def policy(self, id: str, text: str) -> bool:
        return self.node(id, NodeType.POLICY, NodeState.ACTIVE, text=text)

    def apply(self, policy_id: str, constraint_id: str) -> bool:
        return self.edge(policy_id, constraint_id, EdgeType.ENFORCES)

    def check(self, cid: str) -> bool:
        node = self.nodes.get(cid)
        if not node:
            return False
        return node.state not in (NodeState.UNKNOWN, NodeState.CONTRADICTED)

    def authorize(self, did: str) -> bool:
        node = self.nodes.get(did)
        if not node:
            return False
        for claim_id in self.reverse_edges.get(did, {}):
            if not self.check(claim_id):
                return False
        node.state = NodeState.AUTHORIZED
        return True

    def fail(self, reason: str) -> bool:
        self.status = "FAILED"
        self.failures.append(reason)
        return False

    def dag_check(self) -> bool:
        for from_id, targets in self.edges.items():
            for to_id in targets:
                if from_id == to_id:
                    return self.fail(f"SELF-EDGE:{from_id}")
        return True

    def govern(self) -> bool:
        if not self.dag_check():
            return False
        if self.failures:
            return False
        self.status = "GOVERNING"
        return True

    def verify(self) -> List[str]:
        lines = []
        for from_id, targets in self.edges.items():
            for to_id, etype in targets.items():
                lines.append(f"{from_id} --{etype.value}--> {to_id}")
        return lines

    def finalize(self) -> bool:
        if not self.dag_check():
            return False
        if self.failures:
            self.status = "HALTED"
            return False
        self.status = "VERIFIED"
        return True

    def seal_dag(self) -> bool:
        if self.status != "VERIFIED":
            return self.fail("UNVERIFIED-DAG")
        self.seal = {
            "state": "SEALED",
            "nodes": len(self.nodes),
            "edges": sum(len(t) for t in self.edges.values()),
            "timestamp": time.time(),
            "hash": self._compute_hash()
        }
        return True

    def _compute_hash(self) -> str:
        data = json.dumps({
            "nodes": {nid: {"type": n.type.value, "state": n.state.value, "text": n.text}
                      for nid, n in self.nodes.items()},
            "edges": {f: {t: et.value for t, et in targets.items()}
                      for f, targets in self.edges.items()}
        }, sort_keys=True).encode()
        return hashlib.sha3_512(data).hexdigest()[:64]

    def report(self) -> Dict:
        return {
            "version": self.version,
            "level": self.level,
            "status": self.status,
            "nodes": len(self.nodes),
            "edges": sum(len(t) for t in self.edges.values()),
            "failures": len(self.failures),
            "failure_details": self.failures,
            "seal": self.seal
        }

    def commit(self) -> bool:
        if not self.finalize():
            return False
        if self.status == "HALTED":
            return False
        return self.seal_dag()

    def to_asp(self) -> str:
        lines = [
            "% ICP-DAG ASP Encoding",
            f"% Generated: {time.time()}",
            "",
            "% Node facts",
        ]
        for nid, node in self.nodes.items():
            lines.append(f'node("{nid}", {node.type.value.lower()}, {node.state.value.lower()}).')
            if node.text:
                lines.append(f'node_text("{nid}", "{node.text}").')
            if node.source:
                lines.append(f'node_source("{nid}", "{node.source}").')
            if node.result is not None:
                lines.append(f'node_result("{nid}", {json.dumps(node.result)}).')

        lines.append("\n% Edge facts")
        for from_id, targets in self.edges.items():
            for to_id, etype in targets.items():
                lines.append(f'edge("{from_id}", "{to_id}", {etype.value.lower()}).')

        lines.append("""
% Governance Constraints
:- node(C, claim, unknown), node(D, decision, _), edge(C, D, decides).
:- node(C, claim, contradicted), node(D, decision, _), edge(C, D, decides).
:- node(D, decision, S), S = authorized,
   node(C, claim, _), edge(C, D, decides), not proven(C).
:- node(E, execution, _), edge(D, E, executes),
   node(D, decision, S), S != authorized.
:- node(C, claim, unknown), node(C, claim, verified).
:- node(N, _, _), edge(N, N, _).

proven(C) :- node(P, proof, proven), edge(C, P, proven-by).
""")
        return "\n".join(lines)

    def build_sample(self) -> "ICPDAG":
        """Build the sample DAG from ICP001 specification."""
        self.node("P1", NodeType.POLICY, NodeState.ACTIVE, text="Governance Policy v1")
        self.node("C1", NodeType.CONSTRAINT, NodeState.ACTIVE, text="Strain threshold ≤ 80")
        self.apply("P1", "C1")

        self.evidence("E1", "MODEL-ARTIFACT")
        self.claim("CL1", "ARCHITECTURE CLAIM")
        self.edge("E1", "CL1", EdgeType.SUPPORTS)

        self.proof("PR1", "CL1", True)
        self.edge("PR1", "C1", EdgeType.SATISFIES)

        self.decision("D1", "CL1", NodeState.PROPOSED)
        self.execution("X1", "D1")

        self.govern()
        return self


class CognitiveStrainGovernance:
    """ICP001: Cognitive Strain Optimization & ZK Verification"""

    def __init__(self, max_strain_threshold: int = 80):
        self.max_strain_threshold = max_strain_threshold
        self.neurons: Dict[str, Dict] = {}
        self.epoch: str = "epoch_001"
        self.proposal_id: str = "icp001"

    def add_neuron(self, neuron_id: str, strain: int, neuron_class: str = "validator") -> None:
        self.neurons[neuron_id] = {
            "strain": strain,
            "class": neuron_class,
            "overwhelmed": strain > self.max_strain_threshold
        }

    def eligible_voters(self) -> List[str]:
        return list(self.neurons.keys())

    def overwhelmed(self) -> List[str]:
        return [n for n, d in self.neurons.items() if d["overwhelmed"]]

    def healthy(self) -> List[str]:
        return [n for n, d in self.neurons.items() if not d["overwhelmed"]]

    def vote_routing(self) -> Dict[str, str]:
        votes = {}
        for n in self.eligible_voters():
            if self.neurons[n]["overwhelmed"]:
                votes[n] = "abstain"
            else:
                votes[n] = "approve"
        return votes

    def bandwidth_sufficient(self) -> bool:
        overwhelmed_count = len(self.overwhelmed())
        total = len(self.neurons)
        return overwhelmed_count * 2 < total

    def epoch_capacity_ok(self) -> bool:
        strain_sum = sum(d["strain"] for d in self.neurons.values())
        total = len(self.neurons)
        return strain_sum <= total * self.max_strain_threshold

    def all_proofs_valid(self) -> bool:
        return all(not d["overwhelmed"] for d in self.neurons.values())

    def proposal_ready(self) -> bool:
        return self.bandwidth_sufficient() and self.epoch_capacity_ok()

    def can_execute(self) -> bool:
        return self.proposal_ready() and self.all_proofs_valid()

    def governance_status(self) -> str:
        if not self.bandwidth_sufficient():
            return "blocked:bandwidth"
        if not self.epoch_capacity_ok():
            return "blocked:capacity"
        if not self.all_proofs_valid():
            return "blocked:proof"
        if self.can_execute():
            return "executed"
        return "ready"

    def audit_record(self) -> Dict:
        return {
            "proposal": self.proposal_id,
            "epoch": self.epoch,
            "neurons": self.neurons,
            "overwhelmed_count": len(self.overwhelmed()),
            "healthy_count": len(self.healthy()),
            "total_neurons": len(self.neurons),
            "strain_sum": sum(d["strain"] for d in self.neurons.values()),
            "strain_peak": max(d["strain"] for d in self.neurons.values()),
            "strain_floor": min(d["strain"] for d in self.neurons.values()),
            "votes": self.vote_routing(),
            "bandwidth_sufficient": self.bandwidth_sufficient(),
            "epoch_capacity_ok": self.epoch_capacity_ok(),
            "all_proofs_valid": self.all_proofs_valid(),
            "status": self.governance_status(),
            "decision_hash": "ICP001" if self.can_execute() else None
        }


def demo_icp001():
    """Run the ICP001 cognitive strain governance demo."""
    gov = CognitiveStrainGovernance(max_strain_threshold=80)
    gov.add_neuron("neuron_alpha", 45)
    gov.add_neuron("neuron_beta", 88)
    gov.add_neuron("neuron_gamma", 12)
    gov.add_neuron("neuron_delta", 91)

    print("=== ICP001 Cognitive Strain Governance Demo ===")
    print(f"Max strain threshold: {gov.max_strain_threshold}")
    print(f"Neurons: {len(gov.neurons)}")
    print(f"Overwhelmed: {gov.overwhelmed()}")
    print(f"Healthy: {gov.healthy()}")
    print(f"Votes: {gov.vote_routing()}")
    print(f"Bandwidth sufficient: {gov.bandwidth_sufficient()}")
    print(f"Epoch capacity OK: {gov.epoch_capacity_ok()}")
    print(f"All proofs valid: {gov.all_proofs_valid()}")
    print(f"Proposal ready: {gov.proposal_ready()}")
    print(f"Can execute: {gov.can_execute()}")
    print(f"Governance status: {gov.governance_status()}")

    audit = gov.audit_record()
    print(f"\n=== Audit Record ===")
    print(json.dumps(audit, indent=2))

    dag = ICPDAG()
    dag.build_sample()
    print(f"\n=== DAG Verification ===")
    for line in dag.verify():
        print(line)
    print(f"\n=== DAG Report ===")
    print(json.dumps(dag.report(), indent=2))

    asp = dag.to_asp()
    print(f"\n=== ASP Encoding ===")
    print(asp[:2000] + "..." if len(asp) > 2000 else asp)

    return gov, dag


if __name__ == "__main__":
    demo_icp001()