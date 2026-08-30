import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from aes_algebraic_structure import gf_mul, gf_pow, verify_sbox

class TestAESAlgebraicStructure(unittest.TestCase):
    def test_gf_mul_identity(self):
        for x in range(256):
            self.assertEqual(gf_mul(x, 1), x)
            self.assertEqual(gf_mul(1, x), x)
            self.assertEqual(gf_mul(x, 0), 0)

    def test_fermat_little_theorem(self):
        for x in range(1, 256):
            self.assertEqual(gf_mul(x, gf_pow(x, 254)), 1)

    def test_sbox_derivation(self):
        self.assertTrue(verify_sbox())

if __name__ == "__main__":
    unittest.main()
