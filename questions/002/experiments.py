"""Pure-Python / NumPy verification of Question 002 (`recheck_4_to_28.csv` records up to n=16).

Complements `boolean_decay.cpp` and `verify.py` by independently running the synchronous
indegree-peeling functional-graph algorithm in Python and verifying exact agreement with every
archived record in `recheck_4_to_28.csv` for even n = 4..16.
"""

from __future__ import annotations

import argparse
import csv
from fractions import Fraction
from pathlib import Path

import numpy as np


def verify_against_csv(csv_path: Path, max_n: int = 16) -> None:
    by_n: dict[int, list[list[str]]] = {}
    with csv_path.open("r", encoding="utf-8") as fh:
        for row in csv.reader(fh):
            if not row:
                continue
            n_val = int(row[1])
            by_n.setdefault(n_val, []).append(row)

    for n in range(4, max_n + 1, 2):
        assert n in by_n, f"Missing n={n} in {csv_path}"
        total = 1 << n
        mask = total - 1
        x = np.arange(total, dtype=np.uint32)
        a = (x >> 1) | ((x & 1) << (n - 1))
        b = (x >> 2) | ((x & 3) << (n - 2))
        nxt = (x ^ (a & b)) & mask

        indeg = np.bincount(nxt, minlength=total).astype(np.int32)
        frontier = np.flatnonzero(indeg == 0)
        missing = int(frontier.size)
        remaining = total
        counts = [total]

        while frontier.size > 0:
            remaining -= int(frontier.size)
            counts.append(remaining)
            targets = nxt[frontier]
            np.subtract.at(indeg, targets, 1)
            unique_targets = np.unique(targets)
            frontier = unique_targets[indeg[unique_targets] == 0]

        def count_at(t: int) -> int:
            return counts[min(t, len(counts) - 1)]

        for row in by_n[n]:
            tag = row[0]
            if tag == "START":
                assert int(row[2]) == total and int(row[3]) == missing, row
            elif tag == "CURVE":
                t_expected = int(Fraction(row[2]) * total // missing)
                assert int(row[3]) == t_expected and int(row[4]) == count_at(t_expected), row
            elif tag == "HALF":
                t_half = int(row[2])
                assert count_at(t_half) <= total // 2 < count_at(t_half - 1), row
                assert int(row[3]) == count_at(t_half), row
            elif tag == "END":
                assert int(row[2]) == len(counts) - 1 and int(row[3]) == counts[-1], row
        print(
            f"n={n:2d}: verified against {csv_path.name} "
            f"(missing={missing}, rounds={len(counts)-1}, cyclic={counts[-1]})"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-n", type=int, default=16)
    parser.add_argument(
        "--csv",
        type=Path,
        default=Path(__file__).resolve().parent / "recheck_4_to_28.csv",
    )
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    verify_against_csv(args.csv, max_n=args.max_n)


if __name__ == "__main__":
    main()
