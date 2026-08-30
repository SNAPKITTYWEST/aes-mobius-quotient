"""Reproducible finite benchmarks for the information-theoretic boundary.

The benchmark deliberately uses small finite models for the information
checks and delegates the AES local-model check to aes_cardinality_audit.py.
It never attempts to enumerate the AES-256 key space.
"""

from __future__ import annotations

import math
import time

from aes_cardinality_audit import row_outputs


def independent_toy_model(bits: int = 8) -> tuple[float, float]:
    """Return mutual information and maximum posterior deviation.

    K and R are independent uniform variables over a finite toy domain. The
    exact product distribution makes the independence claim executable
    without pretending that 2^256 states were enumerated.
    """
    size = 1 << bits
    probability = 1.0 / (size * size)
    marginal = 1.0 / size
    mutual_information = 0.0
    maximum_deviation = 0.0

    for _k in range(size):
        for _r in range(size):
            joint = probability
            mutual_information += joint * math.log2(joint / (marginal * marginal))
            maximum_deviation = max(maximum_deviation, abs(joint / marginal - marginal))
    return mutual_information, maximum_deviation


def leakage_vectors() -> list[tuple[int, int, int]]:
    """Return (leaked bits, classical exponent, Grover exponent*2)."""
    vectors = []
    for leaked_bits in (0, 32, 64, 128, 256):
        residual_bits = 256 - leaked_bits
        vectors.append((leaked_bits, residual_bits, residual_bits))
    return vectors


def main() -> int:
    started = time.perf_counter()
    outputs = row_outputs((0x00, 0x11, 0x22, 0x33))
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    cardinalities = [len(values) for values in outputs]

    print(
        "[CARDINALITY] rows=4 completions=256 "
        f"evaluations={4 * 256} cardinalities={cardinalities} "
        f"elapsed_ms={elapsed_ms:.3f}"
    )
    if cardinalities != [256, 256, 256, 256]:
        return 1

    mutual_information, posterior_deviation = independent_toy_model()
    print(
        "[INDEPENDENCE] toy_bits=8 "
        f"mutual_information_bits={mutual_information:.12g} "
        f"max_posterior_deviation={posterior_deviation:.12g}"
    )
    if abs(mutual_information) > 1e-12 or posterior_deviation > 1e-12:
        return 1

    for leaked_bits, classical_exponent, grover_exponent_twice in leakage_vectors():
        print(
            f"[LEAKAGE] ell={leaked_bits} "
            f"classical_residual=2^{classical_exponent} "
            f"grover_residual=2^({grover_exponent_twice}/2)"
        )

    print("[STATUS] BENCHMARKS PASSED: finite checks match the stated model.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
