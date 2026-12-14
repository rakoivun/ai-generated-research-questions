"""Reproducible arithmetic-dynamics experiments motivating Candidate Research Question 005.

Analyzes the functional graph of the sparse non-monomial, non-Chebyshev cubic polynomial
    f(x) = x^3 + x^2 + x + 1 = (x + 1)(x^2 + 1) mod p
across all odd primes p <= max_p (default 60,000 when generating results.json; 20,000 in fast CI).

Verifies two opposing structural phenomena:
1. Bulk Flajolet-Odlyzko random-mapping scaling:
   Mean rescaled periodic-set size |Per(f, F_p)| / sqrt(p) converges closely to sqrt(pi / 2) ~= 1.25331,
   and mean rescaled maximum cycle length L_max(p) / sqrt(p) matches ~ 0.783.
2. Extreme lower-tail "total-collapse" primes (|Per(f, F_p)| = 1):
   At p in {3, 61, 1301}, ALL p elements of F_p drain into a single fixed-point attractor
   (0 cycles of length >= 2; tree heights 2, 14, and 91), matching the divergent Mertens
   random-mapping expectation sum_{3 <= p <= 60000} (1 / p) ~= 2.16, and obstructing any
   uniform unconditional cycle-length lower bound L_max(p) -> infinity across all primes.
"""

from __future__ import annotations

import argparse
import json
import math
import platform
import sys
import time
from pathlib import Path


def odd_primes_upto(limit: int) -> list[int]:
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(limit**0.5) + 1):
        if sieve[i]:
            sieve[i * i : limit + 1 : i] = b"\x00" * (((limit - i * i) // i) + 1)
    return [i for i, v in enumerate(sieve) if v and i >= 3]


def analyze_prime(p: int) -> tuple[int, list[int], int]:
    """Return (periodic_count, cycle_lengths, max_tree_height) for f(x) = x^3+x^2+x+1 mod p."""
    nxt = [((x + 1) * (x * x + 1)) % p for x in range(p)]
    indeg = [0] * p
    for y in nxt:
        indeg[y] += 1

    # Synchronous indegree peeling removes all preperiodic trees and measures exact max tail depth
    frontier = [x for x in range(p) if indeg[x] == 0]
    remaining = p
    height = 0
    while frontier:
        remaining -= len(frontier)
        height += 1
        next_frontier = []
        for u in frontier:
            v = nxt[u]
            indeg[v] -= 1
            if indeg[v] == 0:
                next_frontier.append(v)
        frontier = next_frontier

    visited = [False] * p
    cycles = []
    for x in range(p):
        if indeg[x] > 0 and not visited[x]:
            length = 0
            cur = x
            while not visited[cur]:
                visited[cur] = True
                cur = nxt[cur]
                length += 1
            cycles.append(length)
    cycles.sort(reverse=True)
    return remaining, cycles, height


def run_sweep(max_p: int) -> dict:
    primes = odd_primes_upto(max_p)
    total_collapse = []
    small_cycle_primes = []
    mertens_harmonic = 0.0
    sum_norm_per = 0.0
    sum_norm_maxc = 0.0

    window_summaries = []
    checkpoints = {1000, 5000, 10000, 20000, 40000, 60000}

    for idx, p in enumerate(primes, start=1):
        mertens_harmonic += 1.0 / float(p)
        per_count, cycles, height = analyze_prime(p)
        max_c = cycles[0]
        root_p = math.sqrt(p)
        sum_norm_per += per_count / root_p
        sum_norm_maxc += max_c / root_p

        if per_count == 1:
            total_collapse.append(
                {"p": p, "periodic_count": per_count, "cycles": cycles, "tree_height": height}
            )
        if max_c <= 2:
            small_cycle_primes.append(
                {
                    "p": p,
                    "periodic_count": per_count,
                    "max_cycle_length": max_c,
                    "cycles": cycles,
                    "tree_height": height,
                }
            )

        prev_p = primes[idx] if idx < len(primes) else (max_p + 1)
        for cp in sorted(checkpoints):
            if p <= cp < prev_p:
                window_summaries.append(
                    {
                        "max_p_checkpoint": cp,
                        "odd_primes_count": idx,
                        "mean_periodic_over_sqrt_p": round(sum_norm_per / idx, 5),
                        "mean_max_cycle_over_sqrt_p": round(sum_norm_maxc / idx, 5),
                        "mertens_sum_1_over_p": round(mertens_harmonic, 4),
                        "observed_total_collapse_count": len(total_collapse),
                    }
                )

    # Assert exact verified anchors
    collapse_ps = [r["p"] for r in total_collapse if r["p"] <= 20000]
    assert collapse_ps == [3, 61, 1301], f"Unexpected collapse primes <=20000: {collapse_ps}"
    mean_per = sum_norm_per / len(primes)
    assert abs(mean_per - math.sqrt(math.pi / 2.0)) < 0.02, f"Unexpected bulk mean: {mean_per}"

    return {
        "max_p": max_p,
        "odd_primes_swept": len(primes),
        "flajolet_odlyzko_sqrt_pi_over_2": round(math.sqrt(math.pi / 2.0), 6),
        "observed_mean_periodic_over_sqrt_p": round(mean_per, 6),
        "observed_mean_max_cycle_over_sqrt_p": round(sum_norm_maxc / len(primes), 6),
        "mertens_expected_collapse_sum_1_over_p": round(mertens_harmonic, 4),
        "total_collapse_primes": total_collapse,
        "max_cycle_le_2_primes": small_cycle_primes,
        "checkpoint_progression": window_summaries,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-p", type=int, default=60000)
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()

    t0 = time.perf_counter()
    res = run_sweep(args.max_p)
    elapsed = round(time.perf_counter() - t0, 3)

    print(
        f"Swept {res['odd_primes_swept']} odd primes <= {res['max_p']} in {elapsed:.2f}s | "
        f"mean(|Per|/sqrt(p)) = {res['observed_mean_periodic_over_sqrt_p']:.5f} "
        f"(Flajolet-Odlyzko sqrt(pi/2) = {res['flajolet_odlyzko_sqrt_pi_over_2']:.5f})"
    )
    print(
        f"Mertens sum_{{3<=p<={res['max_p']}}} 1/p = {res['mertens_expected_collapse_sum_1_over_p']} | "
        f"Total-collapse primes (|Per| == 1): {res['total_collapse_primes']}"
    )
    print(f"Primes with max_cycle <= 2: {[r['p'] for r in res['max_cycle_le_2_primes']]}")

    payload = {
        "question_id": "005",
        "title": "Bounded-attractor collapse primes in polynomial dynamics over F_p",
        "polynomial": "f(x) = x^3 + x^2 + x + 1",
        "environment": {
            "python_version": sys.version.split()[0],
            "platform": platform.platform(),
            "elapsed_seconds": elapsed,
        },
        "sweep": res,
    }
    if args.output and not args.verify_only:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {args.output} in {elapsed:.3f}s.")


if __name__ == "__main__":
    main()
