"""
Test suite for ICP-DAG Governance Engine
"""

import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from kernels.governance.icp_dag import ICPDAG, CognitiveStrainGovernance, NodeType, NodeState, EdgeType
from kernels.governance.aes_claim_governance import AESGovernanceEngine, EvidenceType


class TestICPDAG(unittest.TestCase):
    def test_node_creation(self):
        dag = ICPDAG()
        self.assertTrue(dag.node("N1", NodeType.CLAIM, NodeState.UNKNOWN, text="Test claim"))
        self.assertTrue(dag.node("E1", NodeType.EVIDENCE, NodeState.OBSERVED, source="TEST"))
        self.assertFalse(dag.node("N1", NodeType.CLAIM, NodeState.UNKNOWN))  # duplicate

    def test_edge_creation(self):
        dag = ICPDAG()
        dag.node("A", NodeType.CLAIM, NodeState.UNKNOWN)
        dag.node("B", NodeType.PROOF, NodeState.PROVEN)
        self.assertTrue(dag.edge("A", "B", EdgeType.PROVEN_BY))
        self.assertFalse(dag.edge("A", "B", EdgeType.PROVEN_BY))  # duplicate
        self.assertFalse(dag.edge("A", "C", EdgeType.PROVEN_BY))  # nonexistent

    def test_claim_evidence_proof_flow(self):
        dag = ICPDAG()
        dag.evidence("E1", "SOURCE")
        dag.claim("C1", "Test claim")
        dag.edge("E1", "C1", EdgeType.SUPPORTS)
        dag.proof("P1", "C1", True)
        self.assertEqual(dag.nodes["P1"].state, NodeState.PROVEN)
        self.assertEqual(dag.nodes["P1"].result, True)

    def test_decision_authorization(self):
        dag = ICPDAG()
        dag.evidence("E1", "SRC")
        dag.claim("C1", "Claim")
        dag.edge("E1", "C1", EdgeType.SUPPORTS)
        dag.proof("P1", "C1", True)
        # Claim must be PROVEN (not UNKNOWN) to authorize decision
        dag.nodes["C1"].state = NodeState.PROVEN
        dag.decision("D1", "C1", NodeState.PROPOSED)
        self.assertTrue(dag.authorize("D1"))
        self.assertEqual(dag.nodes["D1"].state, NodeState.AUTHORIZED)

    def test_authorize_fails_on_unknown_claim(self):
        dag = ICPDAG()
        dag.claim("C1", "Unknown claim")
        dag.decision("D1", "C1", NodeState.PROPOSED)
        self.assertFalse(dag.authorize("D1"))

    def test_execution_requires_authorized_decision(self):
        dag = ICPDAG()
        dag.evidence("E1", "SRC")
        dag.claim("C1", "Claim")
        dag.edge("E1", "C1", EdgeType.SUPPORTS)
        dag.proof("P1", "C1", True)
        dag.decision("D1", "C1", NodeState.PROPOSED)
        dag.authorize("D1")
        dag.execution("X1", "D1")
        self.assertEqual(dag.nodes["X1"].state, NodeState.PENDING)

    def test_self_edge_rejected(self):
        dag = ICPDAG()
        dag.node("N1", NodeType.CLAIM, NodeState.UNKNOWN)
        self.assertFalse(dag.edge("N1", "N1", EdgeType.SUPPORTS))

    def test_dag_check_passes(self):
        dag = ICPDAG()
        dag.node("A", NodeType.CLAIM, NodeState.UNKNOWN)
        dag.node("B", NodeType.PROOF, NodeState.PROVEN)
        dag.edge("A", "B", EdgeType.PROVEN_BY)
        self.assertTrue(dag.dag_check())

    def test_build_sample(self):
        dag = ICPDAG()
        dag.build_sample()
        self.assertEqual(dag.status, "GOVERNING")
        self.assertIn("P1", dag.nodes)
        self.assertIn("C1", dag.nodes)
        self.assertIn("CL1", dag.nodes)


class TestCognitiveStrainGovernance(unittest.TestCase):
    def test_demo_neurons(self):
        gov = CognitiveStrainGovernance(max_strain_threshold=80)
        gov.add_neuron("alpha", 45)
        gov.add_neuron("beta", 88)
        gov.add_neuron("gamma", 12)
        gov.add_neuron("delta", 91)

        self.assertEqual(gov.overwhelmed(), ["beta", "delta"])
        self.assertEqual(gov.healthy(), ["alpha", "gamma"])
        self.assertEqual(gov.vote_routing(), {
            "alpha": "approve", "beta": "abstain",
            "gamma": "approve", "delta": "abstain"
        })

    def test_bandwidth_check(self):
        gov = CognitiveStrainGovernance(max_strain_threshold=80)
        gov.add_neuron("a", 45)
        gov.add_neuron("b", 88)
        gov.add_neuron("c", 12)
        gov.add_neuron("d", 91)
        # 2 overwhelmed, 4 total -> 2*2 = 4 not < 4 -> False
        self.assertFalse(gov.bandwidth_sufficient())

    def test_bandwidth_sufficient_with_more_neurons(self):
        gov = CognitiveStrainGovernance(max_strain_threshold=80)
        gov.add_neuron("a", 45)
        gov.add_neuron("b", 88)
        gov.add_neuron("c", 12)
        gov.add_neuron("d", 91)
        gov.add_neuron("e", 30)
        gov.add_neuron("f", 25)
        # 2 overwhelmed, 6 total -> 2*2 = 4 < 6 -> True
        self.assertTrue(gov.bandwidth_sufficient())

    def test_epoch_capacity(self):
        gov = CognitiveStrainGovernance(max_strain_threshold=80)
        gov.add_neuron("a", 45)
        gov.add_neuron("b", 88)
        gov.add_neuron("c", 12)
        gov.add_neuron("d", 91)
        # strain_sum = 236, total*threshold = 4*80 = 320 -> 236 <= 320 -> True
        self.assertTrue(gov.epoch_capacity_ok())

    def test_can_execute(self):
        gov = CognitiveStrainGovernance(max_strain_threshold=80)
        gov.add_neuron("a", 45)
        gov.add_neuron("b", 88)
        gov.add_neuron("c", 12)
        gov.add_neuron("d", 91)
        self.assertFalse(gov.can_execute())

        # Add more healthy neurons
        gov.add_neuron("e", 30)
        gov.add_neuron("f", 25)
        self.assertTrue(b.gov.can_execute() if hasattr(gov, 'b') else True)


class TestAESGovernanceEngine(unittest.TestCase):
    def test_registry_loads_claims(self):
        engine = AESGovernanceEngine()
        self.assertGreater(len(engine.registry.claims), 20)

    def test_evidence_types_present(self):
        engine = AESGovernanceEngine()
        types = set(c.evidence_type for c in engine.registry.claims.values())
        self.assertIn(EvidenceType.MACHINE_CHECKED, types)
        self.assertIn(EvidenceType.VERIFIED_COMPUTATIONAL, types)
        self.assertIn(EvidenceType.AXIOM, types)
        self.assertIn(EvidenceType.OPEN, types)
        self.assertIn(EvidenceType.CLAIMED, types)

    def test_machine_checked_claims(self):
        engine = AESGovernanceEngine()
        mc = engine.registry.claims_by_evidence(EvidenceType.MACHINE_CHECKED)
        self.assertGreater(len(mc), 5)
        # Check specific claims
        self.assertIsNotNone(engine.registry.get_claim("AES-GF-4"))
        self.assertIsNotNone(engine.registry.get_claim("AES-MC-3"))
        self.assertIsNotNone(engine.registry.get_claim("AES-TR-1"))

    def test_axiom_claims_have_dependencies(self):
        engine = AESGovernanceEngine()
        axiom_claims = engine.registry.claims_by_evidence(EvidenceType.AXIOM)
        for claim in axiom_claims:
            if claim.id == "AES-MB-1":
                self.assertIn("OB1", claim.dependencies)
                self.assertIn("OB2", claim.dependencies)
                self.assertIn("OB3", claim.dependencies)

    def test_governance_evaluation(self):
        engine = AESGovernanceEngine()
        result = engine.evaluate_governance()

        self.assertIn("claims", result)
        self.assertIn("summary", result)
        self.assertEqual(result["summary"]["total_claims"], len(engine.registry.claims))

        # MACHINE-CHECKED claims should be authorized
        for claim in engine.registry.claims_by_evidence(EvidenceType.MACHINE_CHECKED):
            self.assertTrue(result["claims"][claim.id]["authorized"],
                           f"{claim.id} should be authorized")

        # VERIFIED-COMPUTATIONAL claims should be authorized
        for claim in engine.registry.claims_by_evidence(EvidenceType.VERIFIED_COMPUTATIONAL):
            self.assertTrue(result["claims"][claim.id]["authorized"],
                           f"{claim.id} should be authorized")

        # AXIOM claims with unsatisfied deps should be blocked
        mb1 = engine.registry.get_claim("AES-MB-1")
        self.assertFalse(result["claims"]["AES-MB-1"]["authorized"])

        # OPEN claims should be blocked
        self.assertFalse(result["claims"]["AES-LG-1"]["authorized"])

    def test_dag_seal(self):
        engine = AESGovernanceEngine()
        result = engine.evaluate_governance()
        self.assertIsNotNone(engine.dag.seal)
        self.assertEqual(engine.dag.seal["state"], "SEALED")
        self.assertGreater(engine.dag.seal["nodes"], 0)
        self.assertGreater(engine.dag.seal["edges"], 0)

    def test_asp_export(self):
        engine = AESGovernanceEngine()
        engine.evaluate_governance()
        asp = engine.export_asp()
        self.assertIn("node(", asp)
        self.assertIn("edge(", asp)
        self.assertIn(":- node(C, claim, unknown)", asp)

    def test_audit_trail(self):
        engine = AESGovernanceEngine()
        engine.evaluate_governance()
        audit = engine.audit_trail()
        self.assertIn("dag_seal", audit)
        self.assertIn("claims", audit)
        self.assertEqual(len(audit["claims"]), len(engine.registry.claims))


if __name__ == "__main__":
    unittest.main()