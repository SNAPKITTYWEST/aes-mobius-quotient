import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from aes_mobius_bridge_attack import (
    compute_mobius_fingerprint,
    MobiusBridgeAttack
)

class TestMobiusMITM(unittest.TestCase):
    def test_fingerprint_deterministic(self):
        col = [0x01, 0x02, 0x03, 0x04]
        key = [0x55, 0x55, 0x55, 0x55]
        f1 = compute_mobius_fingerprint(col, key)
        f2 = compute_mobius_fingerprint(col, key)
        self.assertEqual(f1.invariant_value, f2.invariant_value)

    def test_attack_complexity(self):
        attack = MobiusBridgeAttack()
        self.assertEqual(attack.rounds, 7)
        self.assertEqual(attack.mobius_elimination_factor, 256)
        self.assertEqual(attack.memory_prior / attack.memory_mobius, 256.0)

if __name__ == "__main__":
    unittest.main()
