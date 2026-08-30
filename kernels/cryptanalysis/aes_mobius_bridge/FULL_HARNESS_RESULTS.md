# Full algorithm harness results — 30 August 2026

This is the execution record for the complete test sweep requested for the
public repository. Commands were run from the repository root. A process
exit of zero means the program completed; it does not promote a heuristic
claim into a proof.

## Python algorithms and benchmarks

| Artifact | Command | Result |
| --- | --- | --- |
| Square/cardinality audit | `python kernels/cryptanalysis/aes_mobius_bridge/aes_cardinality_audit.py` | **PASS** — all four MixColumns rows are `256 / 256`. |
| Information-theoretic benchmark | `python kernels/cryptanalysis/aes_mobius_bridge/information_barrier_benchmark.py` | **PASS** — 1,024 local completion evaluations, toy `I(K;R)=0`, posterior deviation `0`, leakage vectors emitted. Observed local timing: `3.296 ms`; timing is host-specific. |
| Algebraic structure | `python kernels/cryptanalysis/aes_mobius_bridge/aes_algebraic_structure.py` | **EXECUTED** — S-box and MixColumns checks pass; reported one-round GF(2) Jacobian rank is `112`, not full `128`. The script's Mobius interpretation remains a research claim, not a demonstrated inversion. |
| Reduced-round Mobius demo | `python kernels/cryptanalysis/aes_mobius_bridge/aes_mobius_bridge_attack.py` | **EXECUTED** — reduced 7-round demonstration exits zero; output explicitly says full-AES impact is none and end-to-end runnable validation is unavailable. |
| Corrected differential trail search | `python kernels/cryptanalysis/aes_mobius_bridge/aes_differential_trail_search.py` | **PASS** — solver reports optimal results for 4–8 rounds: active S-box counts `25, 26, 30, 34, 50`, with weights `150, 156, 180, 204, 300` bits. |
| GF(256) log-gauge harness | `python -X utf8 kernels/cryptanalysis/aes_mobius_bridge/gf256_log_gauge.py` | **OPEN** — discrete-log and zero-sum checks pass; OB2 is open because zero S-box output `[82]` is found; OB1 is open with `256` classes in all three simplified probes; OB3 is preliminary good. Plain Windows `cp1252` execution fails before checks on a Unicode output character. |

The `gf256_log_gauge.py` result is the key falsification boundary: the
proposed one-byte collapse is not confirmed by its simplified parameterization
and the zero-free obligation is contradicted by the exhaustive result it
prints.

## Lean artifacts

All ten Lean files were invoked individually:

```text
formal/lean/ClusterQuotient.lean
formal/lean/ExactCohomology.lean
formal/lean/LaplacianDeterminant.lean
formal/lean/MixColumnsBranch.lean
formal/lean/MobiusNonCancel.lean
formal/lean/VerifierHamiltonian.lean
kernels/cryptanalysis/aes_mobius_bridge/AES_10Round_Terminal_Result.lean
kernels/cryptanalysis/aes_mobius_bridge/AES_Algebraic_Structure.lean
kernels/cryptanalysis/aes_mobius_bridge/AES_Mobius_Bridge_Theorems.lean
kernels/cryptanalysis/aes_mobius_bridge/AES_Trail_Invariants.lean
```

