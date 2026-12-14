"""Reproducible experiments motivating Candidate Research Question 003.

Verifies:
1. The generalized chi^{(k)} dichotomy (k = 2..5) comparing:
   - Far-negated:      chi^{(k)}_far(x)_i = x_i ^ (x_{i+1} & ... & x_{i+k-1} & ~x_{i+k})
     (for k=3, equal to the mixed-degree map discovered by local Qwen3-32B:
      x_i ^ (x_{i+1} & x_{i+2}) ^ (x_{i+1} & x_{i+2} & x_{i+3})),
   - Adjacent-negated: chi^{(k)}_adj(x)_i = x_i ^ (~x_{i+1} & x_{i+2} & ... & x_{i+k}).
   Demonstrates:
   - Both are bijections whenever k does not divide n.
   - When n = k*m (m >= 2), both have exact missing-output count k * 2^{m - 1} = (k/2) * 2^{n/k}
     (exponential growth base 2^{1/k}) and zero affine output components, while `chi^{(k)}_far`
     has max_preimages = k + 1 whereas `chi^{(k)}_adj` achieves max_preimages = 2 for all k >= 3!
2. Exhaustive sweep of all 65,536 4-consecutive-bit shift-equivariant local rules across
   dimensions n = 9, 10, 11, 12, confirming that the smallest non-zero missing-output count
   among all 65,536 rules is 12 at n=9, 32 at n=10, >32 (none <= 32) at n=11, and 24 at n=12
   (matching the 3 * 2^{n/3 - 1} exponential barrier of k=3, with zero O(1)-deficit almost liftings).
"""

from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np


def count_affine_components_gf2(y_table: np.ndarray, n: int) -> int:
    """Return dimension of nonzero output masks a != 0 for which a . F(x) is affine in x."""
    basis: dict[int, int] = {}
    total = 1 << n
    for x in range(total):
        row = (1 << (2 * n)) | (x << n) | int(y_table[x])
        while row:
            pivot = row.bit_length() - 1
            prev = basis.get(pivot)
            if prev is None:
                basis[pivot] = row
                break
            row ^= prev
    return (2 * n + 1) - len(basis)


def eval_chi_k(n: int, k: int, variant: str) -> tuple[int, int, np.ndarray]:
    """Evaluate chi^{(k)}_far or chi^{(k)}_adj on GF(2)^n."""
    total = 1 << n
    mask = total - 1
    x = np.arange(total, dtype=np.uint32)
    if variant == "far":
        term = (~((x >> k) | ((x << (n - k)) & mask))) & mask
        for j in range(1, k):
            term &= (x >> j) | ((x << (n - j)) & mask)
    elif variant == "adj":
        term = (~((x >> 1) | ((x << (n - 1)) & mask))) & mask
        for j in range(2, k + 1):
            term &= (x >> j) | ((x << (n - j)) & mask)
    else:
        raise ValueError(f"Unknown variant: {variant}")
    y = x ^ term
    counts = np.bincount(y, minlength=total)
    missing = int((counts == 0).sum())
    max_fiber = int(counts.max())
    return missing, max_fiber, y


def sweep_chi_k_hierarchy(max_n: int = 18, affine_max_n: int = 15) -> list[dict]:
    """Sweep k = 2..5 across dimensions n = k+1 .. max_n for both far and adj variants."""
    rows = []
    for k in (2, 3, 4, 5):
        for n in range(k + 1, max_n + 1):
            miss_far, mf_far, y_far = eval_chi_k(n, k, "far")
            miss_adj, mf_adj, y_adj = eval_chi_k(n, k, "adj")

            # Assert exact theoretical invariants discovered during screening
            if n % k != 0:
                assert miss_far == 0 and mf_far == 1, f"Expected bijection for far k={k}, n={n}"
                assert miss_adj == 0 and mf_adj == 1, f"Expected bijection for adj k={k}, n={n}"
            else:
                m = n // k
                expected_miss = k * (1 << (m - 1))
                assert miss_far == expected_miss, f"Expected miss={expected_miss}, got {miss_far}"
                assert miss_adj == expected_miss, f"Expected miss={expected_miss}, got {miss_adj}"
                assert mf_far == k + 1, f"Expected far max_fiber={k+1}, got {mf_far}"
                expected_adj_mf = 3 if k == 2 else 2
                assert mf_adj == expected_adj_mf, f"Expected adj max_fiber={expected_adj_mf}, got {mf_adj}"

            aff_far = None
            aff_adj = None
            if n % k == 0 and n <= affine_max_n:
                aff_far = count_affine_components_gf2(y_far, n)
                aff_adj = count_affine_components_gf2(y_adj, n)
                assert aff_far == 0, f"Expected 0 affine components for far k={k}, n={n}"
                assert aff_adj == 0, f"Expected 0 affine components for adj k={k}, n={n}"

            rows.append(
                {
                    "k": k,
                    "support_r": k + 1,
                    "n": n,
                    "divisible_by_k": (n % k == 0),
                    "missing_outputs_far": miss_far,
                    "max_preimages_far": mf_far,
                    "affine_components_far": aff_far,
                    "missing_outputs_adj": miss_adj,
                    "max_preimages_adj": mf_adj,
                    "affine_components_adj": aff_adj,
                }
            )
    return rows


def screen_4bit_minimum_nonzero_deficit(widths: tuple[int, ...] = (9, 10, 11, 12)) -> list[dict]:
    """Exhaustively compute the minimum non-zero missing-output count across all 65,536 4-bit rules."""
    summary = []
    expected_min = {9: 12, 10: 32, 11: None, 12: 24}
    for n in widths:
        tot = 1 << n
        msk = tot - 1
        x = np.arange(tot, dtype=np.uint32)
        b1 = (x >> 1) | ((x << (n - 1)) & msk)
        b2 = (x >> 2) | ((x << (n - 2)) & msk)
        b3 = (x >> 3) | ((x << (n - 3)) & msk)
        pm = np.zeros((16, tot), dtype=np.uint32)
        for p in range(16):
            m0 = x if (p & 1) else (~x & msk)
            m1 = b1 if (p & 2) else (~b1 & msk)
            m2 = b2 if (p & 4) else (~b2 & msk)
            m3 = b3 if (p & 8) else (~b3 & msk)
            pm[p] = m0 & m1 & m2 & m3

        small_nonzero = []
        bijective_count = 0
        for rule in range(65536):
            y = np.zeros(tot, dtype=np.uint32)
            for p in range(16):
                if (rule >> p) & 1:
                    y |= pm[p]
            c = np.bincount(y, minlength=tot)
            miss = int((c == 0).sum())
            if miss == 0:
                bijective_count += 1
            elif miss <= 32:
                small_nonzero.append((miss, int(c.max()), rule))

        small_nonzero.sort()
        min_nonzero_le_32 = small_nonzero[0][0] if small_nonzero else None
        assert min_nonzero_le_32 == expected_min[n], (
            f"At n={n}, expected min non-zero deficit <=32 to be {expected_min[n]}, got {min_nonzero_le_32}"
        )
        summary.append(
            {
                "n": n,
                "total_4bit_rules": 65536,
                "bijective_rules": bijective_count,
                "rules_with_0_lt_missing_le_32": len(small_nonzero),
                "min_nonzero_missing_le_32": min_nonzero_le_32,
                "attaining_examples": [
                    {"rule": r, "missing_outputs": ms, "max_preimages": mf}
                    for ms, mf, r in small_nonzero[:6]
                ],
            }
        )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-n", type=int, default=18, help="Max dimension n for chi^{(k)} sweep.")
    parser.add_argument(
        "--skip-4bit-screen",
        action="store_true",
        help="Skip the 65,536-rule 4-bit exhaustive minimum-deficit screen (runs in ~8s).",
    )
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()

    t0 = time.perf_counter()
    hierarchy = sweep_chi_k_hierarchy(max_n=args.max_n)
    four_bit = [] if args.skip_4bit_screen else screen_4bit_minimum_nonzero_deficit()
    elapsed = round(time.perf_counter() - t0, 3)

    print("Generalized chi^{(k)} non-bijective multiples (n = k*m):")
    print("  k |  n | missing | far_max_fiber | adj_max_fiber | adj_affine_dim")
    for r in hierarchy:
        if r["divisible_by_k"]:
            print(
                f"  {r['k']} | {r['n']:2d} | {r['missing_outputs_adj']:7d} |"
                f" {r['max_preimages_far']:13d} | {r['max_preimages_adj']:13d} |"
                f" {str(r['affine_components_adj']):>14s}"
            )

    if four_bit:
        print("\nExhaustive 65,536 4-bit consecutive rule minimum non-zero deficit screen:")
        for row in four_bit:
            print(
                f"  n={row['n']:2d} | bijective={row['bijective_rules']:3d} |"
                f" count(0 < miss <= 32)={row['rules_with_0_lt_missing_le_32']:2d} |"
                f" min_nonzero_le_32={row['min_nonzero_missing_le_32']}"
            )

    payload = {
        "question_id": "003",
        "title": "Sub-exponential image-deficit barrier in affine-free bounded-collision Boolean maps",
        "environment": {
            "python_version": sys.version.split()[0],
            "numpy_version": np.__version__,
            "platform": platform.platform(),
            "elapsed_seconds": elapsed,
        },
        "chi_k_hierarchy": hierarchy,
        "four_bit_minimum_deficit_screen": four_bit,
    }
    if args.output and not args.verify_only:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {args.output} in {elapsed:.3f}s.")


if __name__ == "__main__":
    main()
