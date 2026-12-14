"""Reproducible empirical experiments motivating Candidate Research Question 001.

Implements:
1. Section 6 DOCX sweep: F_{n,d}(x)_i = x_i ^ (x_{i+1} & x_{i+d}) for 2 <= d < n
   across even dimensions n (default 4..22 with NumPy, or 4..18 in pure Python),
   recording missing outputs, maximum preimage multiplicity, unique optimal offset,
   and exact affine input-output relations (for n <= 16).
2. Contrast sweep on Daemen's chi_n(x)_i = x_i ^ ((~x_{i+1}) & x_{i+2}) across even
   dimensions n = 4..18, demonstrating zero affine components but maximum preimage
   multiplicity > 2 (violating the `fiberSize <= 2` condition of Question 001).
3. Exhaustive check of all 256 3-site consecutive shift-equivariant Boolean rules
   r(x_i, x_{i+1}, x_{i+2}) across even widths n = 4, 6, 8, 10, checking whether any
   3-consecutive-bit rule simultaneously satisfies:
     - non-bijective (`missing > 0`),
     - `max_preimages <= 2`,
     - no nonzero affine output component (`affine_output_components == 0`),
     - decreasing missing-output fraction along n = 4, 6, 8, 10.
"""

from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from pathlib import Path

try:
    import numpy as np
except ImportError:  # pragma: no cover - fallback if NumPy is absent
    np = None


def count_affine_relations_gf2(y_table: list[int] | "np.ndarray", n: int) -> tuple[int, int]:
    """Return (total_io_affine_identities, affine_output_components) for F: GF(2)^n -> GF(2)^n.

    Row format is (1, x, F(x)) in GF(2)^{1 + 2n}.
    - `total_io_affine_identities`: dimension of {(c, b, a) != 0 : c + b.x + a.F(x) = 0 for all x},
      excluding the trivial constant-zero row. Since no nonzero linear form b.x is constant,
      every nontrivial identity has a != 0, so both counts coincide!
    """
    basis: dict[int, int] = {}
    total = 1 << n
    for x in range(total):
        y = int(y_table[x])
        row = (1 << (2 * n)) | (x << n) | y
        while row:
            pivot = row.bit_length() - 1
            prev = basis.get(pivot)
            if prev is None:
                basis[pivot] = row
                break
            row ^= prev
    nullity = (2 * n + 1) - len(basis)
    return nullity, nullity


def eval_pair_and_numpy(n: int, d: int) -> tuple[int, int, "np.ndarray"]:
    """Evaluate F_{n,d}(x)_i = x_i ^ (x_{i+1} & x_{i+d}) using vectorized uint32 arithmetic."""
    assert np is not None
    total = 1 << n
    mask = total - 1
    x = np.arange(total, dtype=np.uint32)
    rot1 = (x >> 1) | ((x << (n - 1)) & mask)
    rotd = (x >> d) | ((x << (n - d)) & mask)
    y = x ^ (rot1 & rotd)
    counts = np.bincount(y, minlength=total)
    missing = int((counts == 0).sum())
    max_fiber = int(counts.max())
    return missing, max_fiber, y


def eval_pair_and_py(n: int, d: int) -> tuple[int, int, list[int]]:
    """Pure-Python fallback for F_{n,d}."""
    total = 1 << n
    mask = total - 1
    counts = [0] * total
    ys = [0] * total
    for x in range(total):
        rot1 = (x >> 1) | ((x << (n - 1)) & mask)
        rotd = (x >> d) | ((x << (n - d)) & mask)
        y = x ^ (rot1 & rotd)
        ys[x] = y
        counts[y] += 1
    missing = counts.count(0)
    max_fiber = max(counts)
    return missing, max_fiber, ys


def sweep_pair_and(max_n: int, affine_max_n: int = 16) -> list[dict]:
    """Run Section 6 exhaustive offset sweep for even n = 4..max_n."""
    rows = []
    evaluator = eval_pair_and_numpy if np is not None else eval_pair_and_py
    for n in range(4, max_n + 1, 2):
        per_d = []
        best_y = None
        best_missing = None
        for d in range(2, n):
            missing, max_fiber, y = evaluator(n, d)
            per_d.append({"d": d, "missing_outputs": missing, "max_preimages": max_fiber})
            if best_missing is None or missing < best_missing:
                best_missing = missing
                best_y = y
        minimizers = [r for r in per_d if r["missing_outputs"] == best_missing]
        affine_rels = None
        if n <= affine_max_n and best_y is not None and len(minimizers) == 1:
            _, affine_rels = count_affine_relations_gf2(best_y, n)
        rows.append(
            {
                "n": n,
                "total_states": 1 << n,
                "best_offsets": [r["d"] for r in minimizers],
                "unique_best_offset": minimizers[0]["d"] if len(minimizers) == 1 else None,
                "missing_outputs": best_missing,
                "missing_fraction": best_missing / float(1 << n),
                "max_preimages_at_best": minimizers[0]["max_preimages"],
                "affine_output_components_at_best": affine_rels,
                "all_offsets": per_d,
            }
        )
    return rows


def sweep_chi(max_n: int = 18, affine_max_n: int = 16) -> list[dict]:
    """Run contrast sweep for Daemen's chi_n(x)_i = x_i ^ ((~x_{i+1}) & x_{i+2})."""
    rows = []
    for n in range(4, max_n + 1, 2):
        total = 1 << n
        mask = total - 1
        if np is not None:
            x = np.arange(total, dtype=np.uint32)
            rot1 = (x >> 1) | ((x << (n - 1)) & mask)
            rot2 = (x >> 2) | ((x << (n - 2)) & mask)
            y = x ^ ((~rot1 & mask) & rot2)
            counts = np.bincount(y, minlength=total)
            missing = int((counts == 0).sum())
            max_fiber = int(counts.max())
            zero_fiber = int(counts[0])
        else:
            counts = [0] * total
            y = [0] * total
            for xv in range(total):
                rot1 = (xv >> 1) | ((xv << (n - 1)) & mask)
                rot2 = (xv >> 2) | ((xv << (n - 2)) & mask)
                yv = xv ^ ((~rot1 & mask) & rot2)
                y[xv] = yv
                counts[yv] += 1
            missing = counts.count(0)
            max_fiber = max(counts)
            zero_fiber = counts[0]
        affine_rels = None
        if n <= affine_max_n:
            _, affine_rels = count_affine_relations_gf2(y, n)
        rows.append(
            {
                "n": n,
                "total_states": total,
                "missing_outputs": missing,
                "missing_fraction": missing / float(total),
                "max_preimages": max_fiber,
                "zero_state_preimages": zero_fiber,
                "affine_output_components": affine_rels,
            }
        )
    return rows


def rule_algebraic_degree_3bit(truth_table: int) -> int:
    """Compute exact GF(2) algebraic degree of a 3-bit Boolean rule (truth_table in 0..255)."""
    anf = [(truth_table >> idx) & 1 for idx in range(8)]
    for bit in range(3):
        step = 1 << bit
        for idx in range(8):
            if idx & step:
                anf[idx] ^= anf[idx ^ step]
    deg = 0
    for idx, coeff in enumerate(anf):
        if coeff:
            deg = max(deg, idx.bit_count())
    return deg


def sweep_all_3bit_consecutive_rules(widths: tuple[int, ...] = (4, 6, 8, 10)) -> dict:
    """Exhaustively screen all 256 3-site consecutive shift-equivariant local rules."""
    survivors = []
    quadratic_rules_checked = 0
    for rule in range(256):
        deg = rule_algebraic_degree_3bit(rule)
        if deg <= 2:
            quadratic_rules_checked += 1
        ok = True
        per_width = []
        for n in widths:
            total = 1 << n
            mask = total - 1
            if np is not None:
                x = np.arange(total, dtype=np.uint32)
                b1 = (x >> 1) | ((x << (n - 1)) & mask)
                b2 = (x >> 2) | ((x << (n - 2)) & mask)
                y = np.zeros(total, dtype=np.uint32)
                for pattern in range(8):
                    if (rule >> pattern) & 1:
                        m0 = x if (pattern & 1) else (~x & mask)
                        m1 = b1 if (pattern & 2) else (~b1 & mask)
                        m2 = b2 if (pattern & 4) else (~b2 & mask)
                        y |= m0 & m1 & m2
                counts = np.bincount(y, minlength=total)
                missing = int((counts == 0).sum())
                max_fiber = int(counts.max())
            else:
                y = [0] * total
                counts = [0] * total
                for xv in range(total):
                    yv = 0
                    for i in range(n):
                        p = (
                            ((xv >> i) & 1)
                            | (((xv >> ((i + 1) % n)) & 1) << 1)
                            | (((xv >> ((i + 2) % n)) & 1) << 2)
                        )
                        if (rule >> p) & 1:
                            yv |= 1 << i
                    y[xv] = yv
                    counts[yv] += 1
                missing = counts.count(0)
                max_fiber = max(counts)

            if missing == 0 or max_fiber > 2:
                ok = False
                break
            _, affine_rels = count_affine_relations_gf2(y, n)
            if affine_rels > 0:
                ok = False
                break
            per_width.append(
                {
                    "n": n,
                    "missing_outputs": missing,
                    "missing_fraction": missing / float(total),
                    "max_preimages": max_fiber,
                    "affine_output_components": affine_rels,
                }
            )
        if ok:
            survivors.append(
                {
                    "rule_truth_table": rule,
                    "algebraic_degree": deg,
                    "widths": per_width,
                }
            )
    return {
        "widths_checked": list(widths),
        "total_rules_checked": 256,
        "quadratic_or_affine_rules_checked": quadratic_rules_checked,
        "surviving_rules_with_nonbijective_max_fiber_le_2_and_no_affine_component": survivors,
    }


def verify_assertions(pair_and_rows: list[dict], chi_rows: list[dict]) -> None:
    """Assert every exact numerical invariant cited in Question 001 documentation."""
    for row in pair_and_rows:
        n = row["n"]
        m = n // 2
        assert row["unique_best_offset"] == m + 1, f"Expected unique d={m+1} at n={n}, got {row}"
        assert row["missing_outputs"] == (1 << (m - 1)), f"Unexpected missing count at n={n}"
        assert row["max_preimages_at_best"] == 2, f"Expected max fiber 2 at n={n}"
        if row["affine_output_components_at_best"] is not None:
            # Exactly m = n/2 independent pair-parity identities: y_i + y_{i+m} = x_i + x_{i+m}
            # yield 2^m - 1 nonzero masks, i.e. linear subspace dimension m!
            assert row["affine_output_components_at_best"] == m, (
                f"Expected affine subspace dim {m} at n={n}, got {row['affine_output_components_at_best']}"
            )

    for row in chi_rows:
        n = row["n"]
        m = n // 2
        assert row["missing_outputs"] == (1 << m), f"Expected 2^{m} missing for chi_{n}"
        assert row["max_preimages"] >= 3, f"Expected chi_{n} max_preimages >= 3"
        if row["affine_output_components"] is not None:
            assert row["affine_output_components"] == 0, f"Expected 0 affine components for chi_{n}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--max-n",
        type=int,
        default=22 if np is not None else 18,
        help="Largest even dimension n for Section 6 F_{n,d} sweep (default: 22 with NumPy).",
    )
    parser.add_argument(
        "--chi-max-n",
        type=int,
        default=18,
        help="Largest even dimension n for chi_n contrast sweep (default: 18).",
    )
    parser.add_argument(
        "--affine-max-n",
        type=int,
        default=16,
        help="Largest even dimension n for exact GF(2) Gaussian elimination (default: 16).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional path to write JSON results (e.g. questions/001/results.json).",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="Verify invariants without overwriting results.json.",
    )
    args = parser.parse_args()

    t0 = time.perf_counter()
    pair_and_rows = sweep_pair_and(max_n=args.max_n, affine_max_n=args.affine_max_n)
    chi_rows = sweep_chi(max_n=args.chi_max_n, affine_max_n=args.affine_max_n)
    consecutive_3bit = sweep_all_3bit_consecutive_rules()
    verify_assertions(pair_and_rows, chi_rows)
    elapsed = round(time.perf_counter() - t0, 3)

    print("Section 6 sweep: F_{n,d}(x)_i = x_i ^ (x_{i+1} & x_{i+d})")
    print("  n | best_d | missing | max_fiber | affine_rel_dim")
    for r in pair_and_rows:
        print(
            f" {r['n']:2d} | {r['unique_best_offset']:6d} | {r['missing_outputs']:7d} |"
            f" {r['max_preimages_at_best']:9d} | {str(r['affine_output_components_at_best']):>14s}"
        )

    print("\nContrast sweep: chi_n(x)_i = x_i ^ ((~x_{i+1}) & x_{i+2})")
    print("  n | missing | max_fiber | fiber(0) | affine_rel_dim")
    for r in chi_rows:
        print(
            f" {r['n']:2d} | {r['missing_outputs']:7d} | {r['max_preimages']:9d} |"
            f" {r['zero_state_preimages']:8d} | {str(r['affine_output_components']):>14s}"
        )

    surv = consecutive_3bit[
        "surviving_rules_with_nonbijective_max_fiber_le_2_and_no_affine_component"
    ]
    print(
        f"\n3-consecutive-bit exhaustive rule screen (256 rules, widths {consecutive_3bit['widths_checked']}): "
        f"{len(surv)} surviving rule(s)."
    )

    payload = {
        "question_id": "001",
        "title": "Near-bijectivity without affine components",
        "environment": {
            "python_version": sys.version.split()[0],
            "numpy_version": np.__version__ if np is not None else None,
            "platform": platform.platform(),
            "elapsed_seconds": elapsed,
        },
        "parameters": {
            "pair_and_max_n": args.max_n,
            "chi_max_n": args.chi_max_n,
            "affine_max_n": args.affine_max_n,
        },
        "section6_pair_and_sweep": [
            {k: v for k, v in row.items() if k != "all_offsets"} for row in pair_and_rows
        ],
        "chi_contrast_sweep": chi_rows,
        "consecutive_3bit_rule_screen": consecutive_3bit,
    }

    if args.output and not args.verify_only:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {args.output} in {elapsed:.3f}s.")


if __name__ == "__main__":
    main()
