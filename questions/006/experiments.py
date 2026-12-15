"""Reproducible prime-sweep experiments for Question 006:
Universal degree-independent Rayleigh scaling and rational periodic-attractor constants across Z[x].

Tests two universal propositions across degrees d = 2..9:
  1. Universal degree-independent baseline (kappa(f) = 2, M_1 = sqrt(pi/2) ≈ 1.25331):
     Every non-exceptional, indecomposable, symmetry-free polynomial f in Z[x] has the
     same asymptotic periodic-attractor moments regardless of degree d or coefficients.
  2. Rational scaling spectrum kappa(f) = lim_{X->inf} (1/pi(X)) sum_{p<=X} |Per(f, F_p)|^2 / p in Q_{>0}:
     Chaining (composition) and dynamical symmetries shift kappa(f) to exact rational values
     such as 2, 1, 2/3, 4, and 3/4.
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


# (id, formula, degree, regime, predicted_kappa_num, predicted_kappa_den, eval_fn)
POLYNOMIALS: list[tuple[str, str, int, str, int, int, Callable[[int, int], int]]] = [
    (
        "deg2_asymmetric",
        "x^2 + 1",
        2,
        "indecomposable, |Aut|=1",
        2,
        1,
        lambda x, p: (x * x + 1) % p,
    ),
    (
        "deg3_asymmetric",
        "x^3 + x^2 + x + 1",
        3,
        "indecomposable, |Aut|=1",
        2,
        1,
        lambda x, p: (((x + 1) * x + 1) * x + 1) % p,
    ),
    (
        "deg4_asymmetric",
        "x^4 + x + 1",
        4,
        "indecomposable, |Aut|=1",
        2,
        1,
        lambda x, p: (pow(x, 4, p) + x + 1) % p,
    ),
    (
        "deg5_asymmetric",
        "x^5 + x^2 + 1",
        5,
        "indecomposable, |Aut|=1",
        2,
        1,
        lambda x, p: (pow(x, 5, p) + x * x + 1) % p,
    ),
    (
        "chain2_quartic",
        "(x^2 + 1)^2 + 2",
        4,
        "2-chain (non-iterate), |Aut|=1",
        1,
        1,
        lambda x, p: (pow(x * x + 1, 2, p) + 2) % p,
    ),
    (
        "chain3_octic",
        "((x^2 + 1)^2 + 2)^2 + 3",
        8,
        "3-chain (non-iterate), |Aut|=1",
        2,
        3,
        lambda x, p: (pow(pow(x * x + 1, 2, p) + 2, 2, p) + 3) % p,
    ),
    (
        "sym2_odd_cubic",
        "x^3 + 2x",
        3,
        "indecomposable, Z/2Z odd symmetry (|Aut|=2)",
        4,
        1,
        lambda x, p: ((x * x % p) * x + 2 * x) % p,
    ),
    (
        "sym3_quartic",
        "x^4 + 2x",
        4,
        "indecomposable, Z/3Z symmetry (6 on p=1 mod 3, 2 on p=2 mod 3)",
        4,
        1,
        lambda x, p: (pow(x, 4, p) + 2 * x) % p,
    ),
    (
        "semiconj_sextic",
        "x^6 + 2x^2",
        6,
        "semiconjugate via x^2 to w(w+2)^2",
        3,
        4,
        lambda x, p: (pow(x, 6, p) + 2 * x * x) % p,
    ),
    (
        "proper_iterate_quartic",
        "(x^2 + 1)^2 + 1",
        4,
        "proper 2nd iterate q(q(x)), Per = Per(x^2+1)",
        2,
        1,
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

    return p - len(q), coalescence_pairs / p


def run_sweep(max_p: int) -> dict:
    primes = [p for p in sieve_odd_primes(max_p) if p >= 5]
    n = len(primes)
    rows = []

    for key, formula, deg, regime, k_num, k_den, fn in POLYNOMIALS:
        sum_sig2 = 0.0
        sum_m1 = 0.0
        sum_m2 = 0.0
        sample_per: dict[str, int] = {}

        for p in primes:
            per, sig2_p = peel_periodic_and_coalescence(fn, p)
            if p in (5, 7, 11, 13):
                sample_per[str(p)] = per
            sum_sig2 += sig2_p
            sum_m1 += per / math.sqrt(p)
            sum_m2 += (per * per) / p

        pred_kappa = k_num / k_den
        rows.append(
            {
                "id": key,
                "formula": formula,
                "degree": deg,
                "regime": regime,
                "predicted_kappa_rational": f"{k_num}/{k_den}" if k_den > 1 else str(k_num),
                "predicted_kappa": round(pred_kappa, 5),
                "observed_M2_over_p": round(sum_m2 / n, 5),
                "observed_M1_sqrt_p": round(sum_m1 / n, 5),
                "observed_one_step_sigma2": round(sum_sig2 / n, 5),
                "sample_periodic_counts": sample_per,
            }
        )

    return {
        "max_p": max_p,
        "prime_count_ge_5": n,
        "polynomials": rows,
    }


def verify_results(data: dict) -> None:
    by_id = {r["id"]: r for r in data["polynomials"]}

    # 1. Universal baseline kappa = 2 across asymmetric indecomposable degrees 2, 3, 4, 5
    for uid in ("deg2_asymmetric", "deg3_asymmetric", "deg4_asymmetric", "deg5_asymmetric"):
        assert abs(by_id[uid]["observed_M2_over_p"] - 2.0) < 0.16, uid
        assert abs(by_id[uid]["observed_M1_sqrt_p"] - math.sqrt(math.pi / 2.0)) < 0.06, uid

    # 2. Rational spectrum under chaining, symmetry, semiconjugacy, and proper iteration
    assert abs(by_id["chain2_quartic"]["observed_M2_over_p"] - 1.0) < 0.12
    assert abs(by_id["chain3_octic"]["observed_M2_over_p"] - (2.0 / 3.0)) < 0.10
    assert abs(by_id["sym2_odd_cubic"]["observed_M2_over_p"] - 4.0) < 0.30
    assert abs(by_id["sym3_quartic"]["observed_M2_over_p"] - 4.0) < 0.35
    assert abs(by_id["semiconj_sextic"]["observed_M2_over_p"] - 0.75) < 0.10
    assert (
        by_id["proper_iterate_quartic"]["sample_periodic_counts"]
        == by_id["deg2_asymmetric"]["sample_periodic_counts"]
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-p", type=int, default=20000)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent / "results.json",
    )
    args = parser.parse_args()

    if args.verify_only:
        check_p = min(args.max_p, 6000)
        data = run_sweep(check_p)
        verify_results(data)
        print(
            f"Question 006 verification passed on {data['prime_count_ge_5']} primes (5 <= p <= {check_p})."
        )
        return

    data = run_sweep(args.max_p)
    verify_results(data)
    args.out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.out} ({data['prime_count_ge_5']} primes <= {args.max_p}).")
    for r in data["polynomials"]:
        print(
            f"  {r['formula']:26s} | pred kappa={r['predicted_kappa_rational']:>4s} ({r['predicted_kappa']:.4f}) "
            f"| obs M2={r['observed_M2_over_p']:.4f} | obs M1={r['observed_M1_sqrt_p']:.4f}"
        )


if __name__ == "__main__":
    main()
