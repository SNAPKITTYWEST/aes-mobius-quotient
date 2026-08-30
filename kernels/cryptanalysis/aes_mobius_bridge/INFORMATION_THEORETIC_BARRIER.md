# Information-theoretic barrier and benchmark record

This record incorporates the refined information-theoretic analysis supplied
by Ahmad Ali Parr on 30 August 2026. It states a model-conditional security
boundary; it does not claim a proof of every possible AES attack model.

## Big finding: independent reservoirs carry no key information

Let `K` be a uniformly selected AES-256 key and let `R` be measurements from
an uncoupled reservoir, such as thermal noise, vacuum fluctuations, or an
independent hardware-random source. Under the explicit independence assumption

```text
K ~ Uniform({0,1}^256),   R independent of K
```

the mutual information and posterior entropy are

```text
I(K; R) = 0
H(K | R) = H(K) = 256 bits
P(K = k | R = r) = 2^-256
```

Therefore independent reservoir data can provide randomness for local
sampling or nonce generation, but it cannot rank candidate keys, evaluate a
secret verifier, or reduce generic key-search query complexity. This is the
central information-theoretic finding.

The phrase **by itself** is essential. If a physical system is coupled to key
generation, storage, or execution and produces a key-correlated observation,
that observation is a leakage channel `L`, not an independent reservoir. Its
impact must be analyzed from the complete posterior distribution and attack
algorithm.

## Complexity boundary

For an ideal known-plaintext/ciphertext verifier over an unstructured
AES-256 key space:

| Method | Generic bound | Qualification |
| --- | ---: | --- |
| Classical exhaustive search | Worst case `2^256`; expected sequential work `(2^256 + 1) / 2` | Assumes a unique target under the selected verifier. |
| Explicit dense spectral filter | `Theta(2^256)` | A dense implementation requires a full-domain traversal or representation. |
| Grover search | `Theta(2^128)` oracle calls | Ideal black-box quantum query model; not an end-to-end runtime estimate. |
| Shor's algorithm | Polynomial for factoring/discrete-log targets | No known Shor-style polynomial-time AES key-recovery attack. |

Energy availability and logical query complexity are different resource
axes. Landauer's bound, `Q_min >= k_B T ln(2)` per erased bit in the ideal
isothermal formulation, concerns logically irreversible erasure. It is not a
universal lower bound on every operation or a replacement for an algorithmic
query bound. An energy or cooling subsidy may change joules per operation,
noise, or throughput without changing the generic search domain.

Likewise, uncoupled vacuum or Casimir-related measurements do not provide a
controllable nonlocal oracle. Relativistic causality and no-signaling do not
allow independent environmental fluctuations to reveal a key-correlated
verifier outcome. An uncoupled Fibonacci-anyon system is subject to the same
boundary: it may support fault-tolerant quantum computation, including a
Grover implementation, but it does not provide AES key information merely by
being topological.

## Leakage qualification

`I(K; L) > 0` alone does not imply a search cost of `2^(256-I(K;L))`. Mutual
information is an average Shannon measure; recovery cost also depends on the
shape of `P(K | L)`, the conditional min-entropy, and the algorithm that can
exploit the leakage.

The simple residual-space estimates are justified for a clean `ell`-bit leak
that leaves a uniform candidate set:

```text
classical search  ~= 2^(256 - ell)
Grover search     ~= 2^((256 - ell) / 2)
```

Noisy, biased, or structurally distributed leakage requires a concrete
posterior and decoding analysis.

## Benchmark record

The companion benchmark is
[`information_barrier_benchmark.py`](./information_barrier_benchmark.py).
It is intentionally finite and executable: it does not materialize the
AES-256 key space. It checks the following layers:

1. The local one-byte AES completion audit remains 256/256 for every
   MixColumns row.
2. A finite independent toy model has zero measured mutual information and
   an unchanged posterior.
3. Clean leakage exponents match the stated classical and Grover formulas.

Run from the repository root:

```bash
python kernels/cryptanalysis/aes_mobius_bridge/information_barrier_benchmark.py
```

The cardinality result is an exhaustive local-model check. The complexity
rows are analytical benchmark vectors, not measured AES-256 runtimes. No
benchmark here demonstrates a full-round break, a preimage recovery, or a
shortcut around the generic AES-256 work factor.

## Evidence labels

- **DERIVED:** `R independent of K` implies `I(K;R)=0` and an unchanged key
  posterior.
- **OBSERVED:** the finite harness reports 256 distinct outputs per
  MixColumns row for all 256 completion values.
- **MODEL BOUND:** the `Theta(2^256)` and `Theta(2^128)` statements describe
  generic classical and ideal black-box quantum search.
- **NOT ESTABLISHED:** any claim of practical full-round AES key recovery or
  a thermodynamic/vacuum shortcut.

## Attribution and source references

Supplied refinement: Ahmad Ali Parr, 30 August 2026. Relevant references from
the supplied material include the [Circom tutorial](https://rareskills.io/post/circom-tutorial),
[Circom language paper](https://upcommons.upc.edu/bitstreams/22002ca7-a4d6-404d-9ae3-f2c084312c53/download),
and [iden3/snarkjs](https://github.com/iden3/snarkjs).
