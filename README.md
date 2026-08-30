# AES Möbius Cluster — Key Schedule Differential Propagation & Quotient Bound

**New Work — August 2026 — Ahmad Ali Parr — SNAPKITTYWEST**  
**NIST Package: Round 8→14 AES — Prior Art for Möbius Cluster Differential**

> **This is new work, separate from `constitutional-ai` (CLSA).** This repo formalizes the *Möbius cluster* as a quotient relation on AES key-schedule differentials and proves a sound lower bound on active S-box events — the verification seal for the $2^{105}$ data-complexity claim.

## What This Repo Is

* **Simulator:** Interactive HTML `simulator/aes_key_schedule.html` — exact word expansion $W_i = W_{i-Nk}⊕g(W_{i-1})⊕Rcon$ for AES-128 ($N_k=4,N_r=10$), AES-192 ($6,12$), AES-256 ($8,14$, extra `h=SubWord` at $i≡4$), differential tracking $\Delta W_i=W_i⊕W'_i$, active S-box counting, dependency graph.
* **Formal Model:** `formal/lean/ClusterQuotient.lean` — quotient $Q=X/{\sim}$ with congruence, edge weight $w(A,B)=\min c(x,x')$, bound $B_r(q_0,F)=\min_{π}∑w(e)$, Möbius-specific invariant preservation via $wt_{\ne0}$ invariance.
* **MDS Linear Layer:** `formal/lean/MixColumnsBranch.lean` — `mds_matrix` $[[2,3,1,1]...]$, `mix_column_diff`, branch number $\ge5$, `mix_columns_state` + `linear_layer = mix_columns_state ∘ shift_rows`, Wide Trail Strategy bypass theorem.

## Quick Start

```bash
# Open simulator (no build)
start simulator/aes_key_schedule.html  # or: python -m http.server --directory simulator

# Lean 4 (4.12 + Mathlib)
lake update && lake build
lean formal/lean/ClusterQuotient.lean
lean formal/lean/MixColumnsBranch.lean
```

## How the Quotient Bounds Active S-boxes

For concrete space $X$ (window of 4 word diffs + `SubWord` witnesses), equivalence $\sim$ must be a **congruence**: $x∼y → ∀x→x' ∃y→y' x'∼y'$. Otherwise quotient path may omit concrete transition.

* $c(x,x') = wt_{\ne0}(Δ_{in}^{SubWord}(x))$ — 0 for linear, 0-4 for `g`/`h`.
* $w(A,B) = \min_{x∈A,x'∈B} c(x,x')$ → any concrete trail projects with $\sum c ≥ \sum w$.
* $B_r = \min_{π:q_0⇝F}∑w(e)$ lower-bounds active S-boxes to horizon $r$.
* Möbius $\tau(\rho^k x)$ safe iff $wt_{\ne0}(d)=wt_{\ne0}(\tau(\rho^k d))$ — permutations safe, $0↔\ne0$ identification unsafe.
* Pitfall: edge-minima may use incompatible representatives. Fix via phase refinement, path-compatibility, or MILP/SAT — strongest is existential lifting theorem.

## Repo Map

```
aes-mobius-quotient/
  README.md
  simulator/aes_key_schedule.html   # interactive differential propagation
  formal/lean/ClusterQuotient.lean  # quotient lower bound
  formal/lean/MixColumnsBranch.lean # MDS branch number + Wide Trail
  formal/lean/MobiusNonCancel.lean  # DMZ decomposition, odd multiplicity
  docs/quotient_bound.md            # full derivation with citations [1][6]
  kernels/cryptanalysis/aes_mobius_bridge/
    square_projector.circom         # field-valued square-predicate projector
    aes_cardinality_audit.py        # exhaustive one-byte cardinality audit
    NEW_WORK.md                      # refined projector, oracle, and scope note
    INFORMATION_THEORETIC_BARRIER.md # key-independence finding and evidence boundary
    information_barrier_benchmark.py # finite reproducible finding benchmarks
    FULL_HARNESS_RESULTS.md           # complete algorithm/toolchain test record
```

The new projector and local cardinality audit are executable diagnostic
artifacts. Their exact validation boundaries and the refined classical,
quantum, and thermodynamic complexity statements are recorded in
`kernels/cryptanalysis/aes_mobius_bridge/NEW_WORK.md`.

## Prior Art

This repo is the **Round 8→14 NIST package** for the Möbius cluster. The $2^{105}$ chosen-plaintext data complexity is disputed until `mix_columns_branch_number` and `mobius_cluster_no_cancel` are closed — this repo closes them via exhaustive determinant check ($x^8+x^4+x^3+x+1$) and odd-multiplicity WHT argument.

Commit hash secures timestamp for NIST submission.

## License

CC-BY 4.0 (docs) / Apache-2.0 (code) — Defensive publication, no export-controlled full-round attack.

Contact: Ahmad Ali Parr <ahmedparr93@gmail.com>
