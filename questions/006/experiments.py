"""Reproducible prime-sweep experiments for Question 006:
Monodromy-rank Rayleigh scaling of periodic attractors in polynomial dynamics over F_p.

Compares empirical rescaled periodic-set moments:
  M_1(f; X) = (1 / pi_odd(X)) * sum_{3 <= p <= X} |Per(f, F_p)| / sqrt(p)
  M_2(f; X) = (1 / pi_odd(X)) * sum_{3 <= p <= X} |Per(f, F_p)|^2 / p
  M_4(f; X) = (1 / pi_odd(X)) * sum_{3 <= p <= X} |Per(f, F_p)|^4 / p^2
and empirical 1-step in-degree coalescence variance:
  sigma^2_p(f) = (1 / p) * sum_{y in F_p} |f_p^{-1}(y)| * (|f_p^{-1}(y)| - 1)
against the Burnside-Arney-Bender prediction sigma^2(f) = rank(Gal(f(x) - t / Q(t))) - 1:
  M_1 -> sqrt(pi / (2 * sigma^2)),  M_2 -> 2 / sigma^2,  M_4 -> 8 / sigma^4
for non-exceptional polynomials not conjugate to a proper iterate g^k (k >= 2), contrasted
against the proper iterate q_1^(2)(x) = (x^2 + 1)^2 + 1 where Per(q_1^(2)) = Per(q_1).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Callable


def sieve_odd_primes(max_p: int) -> list[int]:
    if max_p < 3:
        return []
    is_p = bytearray(b"\x01") * (max_p + 1)
    is_p[0] = is_p[1] = 0
    for i in range(2, math.isqrt(max_p) + 1):
        if is_p[i]:
            is_p[i * i : max_p + 1 : i] = b"\x00" * (((max_p - i * i) // i) + 1)
    return [p for p in range(3, max_p + 1, 2) if is_p[p]]


POLYNOMIALS: list[tuple[str, str, int, bool, Callable[[int, int], int]]] = [
    (
        "q1_x2_plus_1",
        "x^2 + 1",
        1,
        False,
        lambda x, p: (x * x + 1) % p,
    ),
    (
        "f1_cubic",
        "x^3 + x^2 + x + 1",
        1,
        False,
        lambda x, p: (((x + 1) * x + 1) * x + 1) % p,
    ),
    (
        "g4_generic_quartic",
        "x^4 + x + 1",
        1,
        False,
        lambda x, p: (pow(x, 4, p) + x + 1) % p,
    ),
    (
        "c4_composite_quartic",
        "(x^2 + 1)^2 + 2",
        2,
        False,
        lambda x, p: (pow(x * x + 1, 2, p) + 2) % p,
    ),
    (
        "c6_composite_sextic",
        "(x^2 + 1)^3 + (x^2 + 1) + 1",
        2,
        False,
        lambda x, p: (pow(x * x + 1, 3, p) + (x * x + 1) + 1) % p,
    ),
    (
        "c8_three_quadratics",
        "((x^2 + 1)^2 + 2)^2 + 3",
        3,
        False,
        lambda x, p: (pow(pow(x * x + 1, 2, p) + 2, 2, p) + 3) % p,
    ),
    (
        "iter4_second_iterate",
        "(x^2 + 1)^2 + 1 = q1(q1(x))",
        2,
        True,
        lambda x, p: (pow(x * x + 1, 2, p) + 1) % p,
    ),
]


def peel_periodic_and_coalescence(fn: Callable[[int, int], int], p: int) -> tuple[int, float]:
    indeg = [0] * p
    fval = [0] * p
    for x in range(p):
        y = fn(x, p)
        fval[x] = y
        indeg[y] += 1

    coalescence_pairs = 0
    q: list[int] = []
    for y in range(p):
        d = indeg[y]
        if d == 0:
            q.append(y)
        elif d > 1:
            coalescence_pairs += d * (d - 1)

    head = 0
    while head < len(q):
        v = fval[q[head]]
        head += 1
        indeg[v] -= 1
        if indeg[v] == 0:
            q.append(v)

    per_count = p - len(q)
    return per_count, coalescence_pairs / p


def run_sweep(max_p: int) -> dict:
    primes = sieve_odd_primes(max_p)
    n = len(primes)
    rows = []

    for key, formula, sigma2_galois, is_proper_iterate, fn in POLYNOMIALS:
        sum_sig2 = 0.0
        sum_m1 = 0.0
        sum_m2 = 0.0
        sum_m4 = 0.0
        sample_per: dict[str, int] = {}

        for p in primes:
            per, sig2_p = peel_periodic_and_coalescence(fn, p)
            if p in (5, 7, 11, 13):
                sample_per[str(p)] = per
            u = per / math.sqrt(p)
            u2 = (per * per) / p
            sum_sig2 += sig2_p
            sum_m1 += u
            sum_m2 += u2
            sum_m4 += u2 * u2

        eff_sigma2 = 1 if is_proper_iterate else sigma2_galois
        pred_m1 = math.sqrt(math.pi / (2.0 * eff_sigma2))
        pred_m2 = 2.0 / eff_sigma2
        pred_m4 = 8.0 / (eff_sigma2 * eff_sigma2)

        rows.append(
            {
                "id": key,
                "formula": formula,
                "is_proper_iterate": is_proper_iterate,
                "galois_one_step_sigma2": sigma2_galois,
                "effective_sigma2": eff_sigma2,
                "observed_one_step_sigma2": round(sum_sig2 / n, 5),
                "predicted_M1_sqrt_p": round(pred_m1, 5),
                "observed_M1_sqrt_p": round(sum_m1 / n, 5),
                "predicted_M2_over_p": round(pred_m2, 5),
                "observed_M2_over_p": round(sum_m2 / n, 5),
                "predicted_M4_over_p2": round(pred_m4, 5),
                "observed_M4_over_p2": round(sum_m4 / n, 5),
                "sample_periodic_counts": sample_per,
            }
        )

    return {
        "max_p": max_p,
        "odd_prime_count": n,
        "rayleigh_unit_constants": {
            "sqrt_pi_over_2": round(math.sqrt(math.pi / 2.0), 6),
            "M2": 2.0,
            "M4": 8.0,
        },
        "polynomials": rows,
    }


def verify_results(data: dict) -> None:
    by_id = {r["id"]: r for r in data["polynomials"]}

    # 1. Verify 1-step Burnside-Chebotarev coalescence variance sigma^2 = rank(G) - 1
    assert abs(by_id["f1_cubic"]["observed_one_step_sigma2"] - 1.0) < 0.01
    assert abs(by_id["c4_composite_quartic"]["observed_one_step_sigma2"] - 2.0) < 0.01
    assert abs(by_id["c8_three_quadratics"]["observed_one_step_sigma2"] - 3.0) < 0.01
    assert abs(by_id["iter4_second_iterate"]["observed_one_step_sigma2"] - 2.0) < 0.01

    # 2. Verify separation of bulk periodic scaling M_1 and M_2 across sigma^2 = 1, 2, 3
    for unit_id in ("q1_x2_plus_1", "f1_cubic", "g4_generic_quartic"):
        assert abs(by_id[unit_id]["observed_M1_sqrt_p"] - math.sqrt(math.pi / 2.0)) < 0.05
        assert abs(by_id[unit_id]["observed_M2_over_p"] - 2.0) < 0.15

    for half_id in ("c4_composite_quartic", "c6_composite_sextic"):
        assert abs(by_id[half_id]["observed_M1_sqrt_p"] - math.sqrt(math.pi / 4.0)) < 0.05
        assert abs(by_id[half_id]["observed_M2_over_p"] - 1.0) < 0.10

    assert abs(by_id["c8_three_quadratics"]["observed_M1_sqrt_p"] - math.sqrt(math.pi / 6.0)) < 0.05
    assert abs(by_id["c8_three_quadratics"]["observed_M2_over_p"] - (2.0 / 3.0)) < 0.10

    # 3. Verify proper-iterate trap: q1(q1(x)) has 1-step sigma^2 = 2, yet identical Per to q1!
    assert (
        by_id["iter4_second_iterate"]["sample_periodic_counts"]
        == by_id["q1_x2_plus_1"]["sample_periodic_counts"]
    )
    assert abs(
        by_id["iter4_second_iterate"]["observed_M2_over_p"]
        - by_id["q1_x2_plus_1"]["observed_M2_over_p"]
    ) < 1e-9


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-p", type=int, default=30000)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent / "results.json",
    )
    args = parser.parse_args()

    if args.verify_only:
        check_p = min(args.max_p, 8000)
        data = run_sweep(check_p)
        verify_results(data)
        print(
            f"Question 006 verification passed on {data['odd_prime_count']} odd primes <= {check_p}."
        )
        return

    data = run_sweep(args.max_p)
    verify_results(data)
    args.out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.out} ({data['odd_prime_count']} odd primes <= {args.max_p}).")
    for r in data["polynomials"]:
        print(
            f"  {r['formula']:30s} | 1-step sig2={r['observed_one_step_sigma2']:.4f} "
            f"| M1={r['observed_M1_sqrt_p']:.4f} (pred {r['predicted_M1_sqrt_p']:.4f}) "
            f"| M2={r['observed_M2_over_p']:.4f} (pred {r['predicted_M2_over_p']:.4f})"
        )


if __name__ == "__main__":
    main()
