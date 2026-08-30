# AES-128 Möbius Quotient Cryptanalysis Engine

**SNAPKITTYWEST / BEL-ESPRIT-D-ACCORD-TRUST-HOLDINGS**  
**Sovereign Source License v3.0 | EIN: 42-697643 | Prior Art: PAR-001 through PAR-018**

---

## Overview

This repository provides the formal theory, Python verification engine, and machine-checked Lean 4 proofs for AES-128 cryptanalysis in discrete-logarithm quotient spaces and Möbius fractional linear transformations over GF(2^8).

### Key Mathematical Results

1. **Discrete-Log Gauge Quotient Operator Qg(X)**:
   - Rijndael primitive element g = 0x03 in GF(2^8)* (order 255).
   - gamma = 64 * sum(e_i) mod 255 using modular inverse 4^-1 = 64 mod 255.
   - Exact gauge invariant: sum(e_tilde_i) = 0 mod 255.

2. **256x Fingerprint Compression**:
   - Proves a 256x reduction in Meet-in-the-Middle (MITM) table memory by factoring through the projective quotient.

3. **10-Round Intractability & The Black-Hole B_A Proof**:
   - Machine-checked proof in Lean 4 demonstrating that any algebraic linearization of AES destroys injectivity through rank deficiency in the Jacobian operator (rank(D B_A) < 128).
   - Terminal result: Complete structural explanation of why global algebraic solving fails against full 10-round AES.

---

## Repository Structure

`
├── docs/
│   ├── AHMAD_CRYPTANALYSIS_PAPER.md
│   ├── AES_CLAIM_REGISTRY.md
│   ├── AES_10ROUND_TERMINAL_RESULT.md
│   ├── AES_NOVEL_CONTRIBUTION_ANALYSIS.md
│   └── TRAIL_RESULTS.md
├── lean4/
│   ├── lakefile.lean
│   ├── lean-toolchain
│   ├── AES_Algebraic_Structure.lean
│   ├── AES_Mobius_Bridge_Theorems.lean
│   ├── AES_Trail_Invariants.lean
│   ├── AES_10Round_Terminal_Result.lean
│   └── Rhythmic_Fibonacci_Phase_Engine.lean
├── src/
│   ├── __init__.py
│   ├── gf256_log_gauge.py
│   ├── aes_mobius_bridge_attack.py
│   ├── aes_algebraic_structure.py
│   ├── aes_differential_trail_search.py
│   └── rhythmic_fibonacci_phase.py
├── tests/
│   ├── test_algebraic.py
│   ├── test_log_gauge.py
│   └── test_mobius_mitm.py
├── LICENSE
└── README.md
`

---

## Running Verification

### Python Test Suite
```bash
python -m unittest discover tests/
```

### Running Individual Cryptanalysis Engines
```bash
python src/gf256_log_gauge.py
python src/aes_mobius_bridge_attack.py
python src/aes_algebraic_structure.py
```

### Lean 4 Proof Verification
```bash
cd lean4
lake build
```

---

## Provenance & Attribution

- **Trust**: Bel Esprit D'Accord Irrevocable Trust (EIN: 42-697643)
- **License**: Sovereign Source License v3.0
- **Author**: Ahmad Ali Parr / SnapKitty Collective (Jessica)
- **HashCommit**: SHA3-512:AES_MOBIUS_QUOTIENT_CANONICAL_v2026
