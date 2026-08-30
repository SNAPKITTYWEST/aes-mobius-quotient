# New work: square projection, cardinality, and oracle bounds

This note records the August 2026 refinement supplied with the public AES
Möbius quotient release. It is attributed to Ahmad Ali Parr and
SNAPKITTYWEST. The executable artifacts are:

- [`square_projector.circom`](./square_projector.circom), a Circom 2.1.6
  field-valued square-predicate projector.
- [`aes_cardinality_audit.py`](./aes_cardinality_audit.py), an exhaustive
  four-row MixColumns image-cardinality check for one varying byte.

## Square-projector semantics

For a field element `T` and the fixed coordinates `i = 0, ..., 15`, the
circuit establishes:

```text
out[i] = in[i]  when i^2 = T in the Circom scalar field
out[i] = 0      otherwise
```

The `IsZero` gadget uses the standard two relations

```text
isValid = 1 - delta * inv
delta * isValid = 0
```

If `delta` is nonzero, these relations force `isValid = 0` and bind `inv` to
the inverse of `delta`. If `delta` is zero, they force `isValid = 1`.
The projector then applies `out[i] = in[i] * isValid`.

The source-level generic budget is four nonlinear relations per coordinate:

1. `square = index * index`;
2. the inverse binding;
3. the zero-test annihilation relation; and
4. the conditional projector gate.

Thus the unsimplified template budget is `4N`, or 64 for `N = 16`. Because
the instantiated index is a compile-time loop constant, a Circom compiler
may constant-fold the square relation. The compiled `.r1cs` artifact and
`snarkjs r1cs info` output are authoritative; this repository does not label
48 as a confirmed count without that compilation record.

Only the main component exposes `publicTarget`. The subcomponent input is
deliberately plain `signal input publicTarget;`, which keeps the Circom API
boundary valid while the main component marks the target public.

To reproduce the artifact metrics in an environment with Circom and snarkjs:

```bash
circom square_projector.circom --r1cs --wasm --sym --inspect -o build
snarkjs r1cs info build/square_projector.r1cs
```

This is a field relation. It is not, by itself, an integer square-root proof,
a hidden-search proof, or a key-recovery procedure. For a compact private
witness relation, use `x * x === target` with `target` public and `x` private.
Integer semantics require an explicit range constraint on the target.

## One-byte cardinality theorem and audit

Let a fixed AES column be completed by `c` in its first byte. After SubBytes
and one MixColumns row `r`, the output has the form

```text
v_r(c) = MC[r][0] * S(s_0 xor c) xor K_r
```

where `K_r` is constant with respect to `c`. The maps `c -> s_0 xor c`, the
AES S-box, multiplication by the nonzero coefficient `MC[r][0]`, and XOR by
`K_r` are each bijections of the byte field. Therefore the local image has
cardinality 256 for every row. The harness checks this result exhaustively
for all 256 completions using the standard AES S-box and MixColumns matrix.

Run it with:

```bash
python aes_cardinality_audit.py
```

The check is deterministic for the included base column. It is an
implementation check of the stated one-byte model, not a formal proof of
all reduced-round attacks. In particular, it does not rule out attacks that
use multiple texts, key-schedule relations, truncated differentials, or a
different completion space.

The corrected S-box statement is bijectivity, not involution: the inversion
step is involutory, but the AES affine layer means `S(S(x))` is not generally
`x`. AES field multiplication uses the polynomial `0x11B`; byte-wise
`xtime` uses the implicit-leading-term reduction constant `0x1B`.

## Oracle and spectral-filter bounds

For an ideal known-plaintext/ciphertext verifier over the AES-256 key space
`K = {0,1}^256`, with a unique target key, the generic bounds are:

| Method | Generic bound | Boundary |
| --- | ---: | --- |
| Classical exhaustive search | worst case `2^256`; expected sequential work `(2^256 + 1)/2` | Assumes the chosen verifier has a unique target. |
| Dense spectral verifier | `Theta(2^256)` | A full uncompressed coordinate traversal remains exponential; streaming can trade storage for passes. |
| Grover search | `Theta(2^128)` oracle calls | Black-box quantum query model; not an end-to-end runtime estimate. |
| Shor algorithm | Polynomial in input size for its target problems | No known Shor-style AES key-recovery shortcut. |

The strongest defensible AES-256 conclusion is that it retains a generic
classical work factor on the order of `2^256` trials and a generic black-box
quantum query-security level on the order of `2^128` AES-oracle calls under
Grover-style search. Key doubling restores an approximately 128-bit generic
quantum query-security level; it does not prove immunity to every future
structural attack.

Shor's period finding targets factoring and conventional finite-field or
elliptic-curve discrete logarithms. AES contains finite-field operations, but
no known hidden-period formulation that gives Shor comparable leverage. The
accurate claim is therefore “no known Shor-style polynomial-time attack on
AES key recovery,” not that AES is universally immune to quantum algorithms.

## Thermodynamic boundary

Coupling a verifier to a vacuum or nonequilibrium bath can change an
implementation's energy, cooling, relaxation, or noise profile. It does not
by itself reduce the dimension of an unstructured candidate domain or alter
the generic query bounds. Query complexity and thermodynamic work are
different resource measures; Landauer's `k_B T ln 2` bound concerns logically
irreversible erasure, not every bit transition or every oracle evaluation.

Any apparent search advantage must be traced to additional exploitable
structure or solution-correlated information supplied by the environment or
device design. Vacuum fluctuations do not constitute a free cryptanalytic
oracle, and a bath model must account for control, measurement, feedback,
reset, noise, and the full system-environment entropy balance.

## Evidence boundary

The Circom file specifies an arithmetic relation; the Python harness checks a
finite local model; and the complexity note states generic information-access
bounds. None of these artifacts demonstrates a full-round AES break, a
preimage recovery, or a practical shortcut through `2^256` key search.

## References supplied with the refinement

1. [Circom tutorial with circomlib walkthrough](https://rareskills.io/post/circom-tutorial)
2. [Circom language paper](https://upcommons.upc.edu/bitstreams/22002ca7-a4d6-404d-9ae3-f2c084312c53/download)
3. [Circom syntax reference](https://rareskills.io/post/circom-syntax)
4. [iden3/snarkjs](https://github.com/iden3/snarkjs)
