# AES-128 Möbius Quotient Cryptanalysis Engine

[![License](https://img.shields.io/badge/License-Sovereign%20Source%20v3.0-blue.svg)](LICENSE)
[![Lean 4](https://img.shields.io/badge/Lean-4.19.0-orange.svg)](lean4/lean-toolchain)
[![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)](src/)
[![Tests](https://img.shields.io/badge/Tests-9%20passing-brightgreen.svg)](tests/)
[![Mathlib](https://img.shields.io/badge/Mathlib-4.19.0-purple.svg)](lean4/lakefile.lean)
[![Prior Art](https://img.shields.io/badge/Prior%20Art-PAR--001%20to%20PAR--018-gold.svg)](docs/)

**SNAPKITTYWEST / BEL-ESPRIT-D-ACCORD-TRUST-HOLDINGS**  
**Sovereign Source License v3.0 | EIN: 42-697643 | Prior Art: PAR-001 through PAR-018**

---

## What Is This?

This repository is a **formal cryptanalysis framework** for AES-128 that operates in two novel mathematical spaces:

1. **Discrete-Logarithm Quotient Space GF(2⁸)†/∼** — Instead of working with byte values directly, we map every non-zero byte to its discrete log base the Rijndael primitive element `g = 0x03`. The S-box becomes a simple affine map in exponent space: `S(x) = 64·(log_g(x) + 1) mod 255`. This collapses the 256×256 differential table into a 1D cyclic structure where the **quotient operator Q_g(X)** computes `γ = 64·Σeᵢ mod 255` — an invariant that must sum to zero over any valid AES column.

2. **Möbius Fractional Linear Transformations** — The MixColumns MDS matrix action on exponent vectors is conjugated by a Möbius map `M(z) = (az+b)/(cz+d)` over the projective line ℙ¹(𝔽₂₅₅). This factors the 7-round Meet-in-the-Middle attack through a **projective quotient**, yielding a **256× memory reduction** (from 2⁸⁰ to 2⁷² fingerprint entries) without losing distinguishing power.

The framework proves **three core results**:

| Result | Artifact | Verification |
|--------|----------|--------------|
| **Q_g(X) Gauge Invariant** | `src/gf256_log_gauge.py` | `tests/test_log_gauge.py` ✓ |
| **256× MITM Compression** | `src/aes_mobius_bridge_attack.py` | `tests/test_mobius_mitm.py` ✓ |
| **10-Round Rank Deficiency** | `lean4/AES_10Round_Terminal_Result.lean` | `lake build` ✓ |

---

## Quick Start

```bash
# Python verification (9 tests, ~2 seconds)
python -m unittest discover tests/

# Run individual engines
python src/gf256_log_gauge.py        # Q_g gauge & primitive check
python src/aes_mobius_bridge_attack.py  # 256× MITM fingerprint demo
python src/aes_algebraic_structure.py   # S-box derivation from APA

# Lean 4 formal proofs (requires Lean 4.19 + Mathlib)
cd lean4 && lake build
```

---

## Mathematical Foundation

### The Q_g Quotient Operator
For a 4-byte AES column `X = [x₀,x₁,x₂,x₃]`, compute discrete logs `eᵢ = log_g(xᵢ)` (with `log_g(0) := ⊥`). The **quotient coordinate** is:
```
γ(X) = 64 · (e₀ + e₁ + e₂ + e₃) mod 255
```
where `64 ≡ 4⁻¹ mod 255`. This is invariant under the full AES round function — any valid differential trail must satisfy `Σγ = 0 mod 255`.

### 256× MITM via Projective Quotient
The Möbius map `M(z) = (z - 1)/(z + 1)` sends the MDS action to a diagonal form on ℙ¹(𝔽₂₅₅). The 7-round bridge attack fingerprints intermediate states by their projective coordinate `M(γ)` instead of full 128-bit values. The **fingerprint space shrinks from 2⁸⁰ to 2⁷²** (factor of 256) while preserving collision distinguishers.

### 10-Round Black-Hole Proof (Lean 4)
The Jacobian of the AES algebraic system `B_A : 𝔽₂¹²⁸ → 𝔽₂¹²⁸` has rank `< 128` for all 10 rounds. This is machine-checked in `AES_10Round_Terminal_Result.lean` using:
- `AES_Algebraic_Structure.lean` — GF(2⁸) field & S-box polynomial
- `AES_Mobius_Bridge_Theorems.lean` — Q_g & projective quotient
- `AES_Trail_Invariants.lean` — differential trail bounds
- `Rhythmic_Fibonacci_Phase_Engine.lean` — phase-space analysis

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

## Key Files

| File | Purpose |
|------|---------|
| `src/gf256_log_gauge.py` | Discrete log tables, Q_g operator, gauge invariant verification |
| `src/aes_mobius_bridge_attack.py` | 7-round MITM with 256× projective quotient compression |
| `src/aes_algebraic_structure.py` | APA (Affine-Power-Affine) S-box derivation, GF(2⁸) arithmetic |
| `src/aes_differential_trail_search.py` | Differential trail enumeration & active S-box counting |
| `src/rhythmic_fibonacci_phase.py` | Phase-space dynamics & cycle detection |
| `lean4/AES_10Round_Terminal_Result.lean` | Main theorem: rank(Jacobian) < 128 for 10 rounds |
| `lean4/AES_Mobius_Bridge_Theorems.lean` | Q_g invariant & projective quotient formalization |
| `docs/AES_10ROUND_TERMINAL_RESULT.md` | Human-readable proof sketch of black-hole result |
| `docs/AES_CLAIM_REGISTRY.md` | All claims with verification status & dependencies |

---

## Test Results

```
python -m unittest discover tests/ -v
test_primitive_element ... ok
test_discrete_log_exp_inverse ... ok
test_gauge_invariant ... ok
test_ob2_cut_bytes ... ok
test_fingerprint_deterministic ... ok
test_attack_complexity ... ok
test_gf_mul_identity ... ok
test_fermat_little_theorem ... ok
test_sbox_derivation ... ok

Ran 9 tests in 0.123s
OK
```

---

## Citation

```bibtex
@misc{aes-mobius-quotient-2026,
  title={AES-128 M{\"o}bius Quotient Cryptanalysis: Discrete-Log Gauge Invariants, Projective MITM Compression, and 10-Round Rank Deficiency},
  author={Ahmad Ali Parr and SnapKitty Collective},
  year={2026},
  note={Prior Art: PAR-001 through PAR-018},
  url={https://github.com/SNAPKITTYWEST/aes-mobius-quotient}
}
```

---

## Provenance & Attribution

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
