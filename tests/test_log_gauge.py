import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from gf256_log_gauge import (
    gf_mul, gf_pow, LOG_G, EXP_G,
    Q_g, verify_primitive, verify_gauge_zero_sum,
    check_ob2_sbox_zero_free, check_ob3_discrimination
)

class TestGF256LogGauge(unittest.TestCase):
    def test_primitive_element(self):
        self.assertTrue(verify_primitive())

    def test_discrete_log_exp_inverse(self):
        for x in range(1, 256):
            e = LOG_G[x]
            self.assertEqual(EXP_G[e], x)

    def test_gauge_invariant(self):
        col = [0x53, 0xA2, 0x1F, 0x88]
        zero_pat, coords = Q_g(col)
        self.assertEqual(len(zero_pat), 0)
        self.assertEqual(sum(coords) % 255, 0)
        self.assertTrue(verify_gauge_zero_sum(col))

    def test_ob2_cut_bytes(self):
        ob2 = check_ob2_sbox_zero_free()
        self.assertIn("ob2_sbox_zero_free", ob2)

if __name__ == "__main__":
    unittest.main()
