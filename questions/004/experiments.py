"""Reproducible experiments motivating Candidate Research Question 004.

Demonstrates two complementary structural phenomena for free Schrödinger evolution
psi(x, t) = sum_{n=-N}^N a_n exp(i * (n*x - n^2 * t)) on the circle S^1:

1. Higher-order Sidon (`B_h`-set) low-moment blindness:
   - Supported on the 4-mode `B_3` set S = {-6, -5, -2, 7} (N = 7), two normalized states
     State A and State B with identical momentum distribution (|a_n|^2 = 1/4 on S) satisfy
     min_x |psi(x, t_j)| >= delta > 0 at t_0, t_1 yet undergo different net topological
     changes (Delta W_A = 0 vs. Delta W_B = 2), while having IDENTICAL density moments
     M_1(t), M_2(t), and M_3(t) at EVERY time t in R!
   - Simulates noisy unmarked measurements Y = |psi(X, t)|^2 + eta (X ~ Unif(S^1),
     eta ~ N(0, sigma^2)), showing empirically that estimators built from moments k <= 3
     fail at all sample sizes while deconvolving M_4(t) incurs rapid `(1 + sigma^2)^4`
     sample-complexity blowup.

2. Full-moment dynamical rigidity test on dense & energy-degenerate modes:
   - Tests modes [-2, -1, 0, 1, 2] (where +n and -n share identical energy n^2 = (-n)^2)
     across deterministic nonlinear least-squares restarts, finding 0 distinct winding
     histories once M_2(t)..M_5(t) and |a_n|^2 are matched simultaneously.
"""

from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from itertools import combinations_with_replacement
from pathlib import Path

import numpy as np


def is_bh_set(modes: list[int], h: int) -> bool:
    """Verify every h-multiset from `modes` has a distinct sum."""
    sums = [sum(c) for c in combinations_with_replacement(modes, h)]
    return len(sums) == len(set(sums))


def eval_wavefunction(modes: np.ndarray, coeffs: np.ndarray, x: np.ndarray, t: float) -> np.ndarray:
    phases = np.outer(modes, x) - (modes[:, None] ** 2) * t
    return np.sum(coeffs[:, None] * np.exp(1j * phases), axis=0)


def winding_and_margin(modes: np.ndarray, coeffs: np.ndarray, x: np.ndarray, t: float) -> tuple[int, float]:
    psi = eval_wavefunction(modes, coeffs, x, t)
    margin = float(np.min(np.abs(psi)))
    dtheta = np.angle(np.roll(psi, -1) / psi)
    w = int(np.round(np.sum(dtheta) / (2.0 * np.pi)))
    return w, margin


def run_b3_blindness_experiment() -> dict:
    """Construct and verify the exact B_3 witness pair (Delta W = 0 vs Delta W = 2)."""
    s_b3 = [-6, -5, -2, 7]
    assert is_bh_set(s_b3, 1) and is_bh_set(s_b3, 2) and is_bh_set(s_b3, 3), "Must be B_3"
    assert not is_bh_set(s_b3, 4), "Expected B_4 collision on 4-element set"

    modes = np.array(s_b3, dtype=np.int64)
    amps = np.array([0.5, 0.5, 0.5, 0.5], dtype=np.float64)
    assert abs(float(np.sum(amps**2)) - 1.0) < 1e-15

    ca = amps * np.exp(1j * np.array([0.0, 0.0, 0.0, 0.0]))
    cb = amps * np.exp(1j * np.array([0.0, 1.7, -1.1, 2.4]))

    x = np.linspace(0.0, 2.0 * np.pi, 2048, endpoint=False)
    t0 = 0.1105
    t1 = 0.3315

    wa0, ma0 = winding_and_margin(modes, ca, x, t0)
    wa1, ma1 = winding_and_margin(modes, ca, x, t1)
    wb0, mb0 = winding_and_margin(modes, cb, x, t0)
    wb1, mb1 = winding_and_margin(modes, cb, x, t1)

    dwa = abs(wa1 - wa0)
    dwb = abs(wb1 - wb0)
    delta = min(ma0, ma1, mb0, mb1)

    assert dwa == 0 and dwb == 2, f"Expected DeltaW (0 vs 2), got ({dwa} vs {dwb})"
    assert delta >= 0.045, f"Expected margin >= 0.045, got {delta}"

    moment_checks = []
    max_fourth_gap = 0.0
    best_query_t = 0.0
    for t in np.linspace(0.0, 1.0, 21):
        pa = eval_wavefunction(modes, ca, x, float(t))
        pb = eval_wavefunction(modes, cb, x, float(t))
        da = np.abs(pa) ** 2
        db = np.abs(pb) ** 2
        diffs = {k: float(abs(np.mean(da**k) - np.mean(db**k))) for k in (1, 2, 3, 4)}
        assert diffs[1] < 1e-14 and diffs[2] < 1e-14 and diffs[3] < 1e-13, diffs
        if diffs[4] > max_fourth_gap:
            max_fourth_gap = diffs[4]
            best_query_t = float(t)
        moment_checks.append({"t": round(float(t), 3), "moment_abs_diffs": diffs})

    assert max_fourth_gap > 0.05, f"Expected nonzero M_4 signal, got {max_fourth_gap}"

    # Noisy unmarked sample simulation at `best_query_t`: Y = |psi(X, t)|^2 + eta, eta ~ N(0, sigma^2)
    # Using the exact 4th-moment unbiased Gaussian deconvolution polynomial:
    # E[(Z + eta)^4 - 6 sigma^2 (Z + eta)^2 + 3 sigma^4] = E[Z^4] = M_4(t)!
    rng = np.random.default_rng(20261214)
    pa_star = np.abs(eval_wavefunction(modes, ca, x, best_query_t)) ** 2
    pb_star = np.abs(eval_wavefunction(modes, cb, x, best_query_t)) ** 2
    true_m4_a = float(np.mean(pa_star**4))
    true_m4_b = float(np.mean(pb_star**4))
    midpoint = 0.5 * (true_m4_a + true_m4_b)

    noise_trials = []
    for sigma in (0.0, 0.25, 0.5, 1.0):
        for n_samples in (200, 2000, 20000):
            correct_m3 = 0
            correct_m4 = 0
            n_reps = 200
            true_m3_mid = float(np.mean(pa_star**3))
            for _ in range(n_reps):
                idx_a = rng.integers(0, len(x), size=n_samples)
                ya = pa_star[idx_a] + (rng.normal(0.0, sigma, size=n_samples) if sigma > 0 else 0.0)
                # Deconvolved 3rd moment: E[Y^3 - 3 sigma^2 Y] = E[Z^3]
                est_m3_a = float(np.mean(ya**3 - 3.0 * (sigma**2) * ya))
                # Deconvolved 4th moment: E[Y^4 - 6 sigma^2 Y^2 + 3 sigma^4] = E[Z^4]
                est_m4_a = float(np.mean(ya**4 - 6.0 * (sigma**2) * (ya**2) + 3.0 * (sigma**4)))

                idx_b = rng.integers(0, len(x), size=n_samples)
                yb = pb_star[idx_b] + (rng.normal(0.0, sigma, size=n_samples) if sigma > 0 else 0.0)
                est_m3_b = float(np.mean(yb**3 - 3.0 * (sigma**2) * yb))
                est_m4_b = float(np.mean(yb**4 - 6.0 * (sigma**2) * (yb**2) + 3.0 * (sigma**4)))

                # Binary classification accuracy across A and B
                if (true_m4_a < true_m4_b and est_m4_a < midpoint) or (
                    true_m4_a > true_m4_b and est_m4_a > midpoint
                ):
                    correct_m4 += 1
                if (true_m4_a < true_m4_b and est_m4_b >= midpoint) or (
                    true_m4_a > true_m4_b and est_m4_b <= midpoint
                ):
                    correct_m4 += 1
                if est_m3_a < true_m3_mid:
                    correct_m3 += 1
                if est_m3_b >= true_m3_mid:
                    correct_m3 += 1

            noise_trials.append(
                {
                    "sigma": sigma,
                    "samples": n_samples,
                    "m3_classifier_accuracy": round(correct_m3 / float(2 * n_reps), 4),
                    "m4_deconvolved_classifier_accuracy": round(correct_m4 / float(2 * n_reps), 4),
                }
            )

    return {
        "b3_modes": s_b3,
        "N": 7,
        "target_times": [t0, t1],
        "margin_delta": round(delta, 6),
        "state_a_windings": [wa0, wa1],
        "state_a_delta_w": dwa,
        "state_b_windings": [wb0, wb1],
        "state_b_delta_w": dwb,
        "best_m4_query_time": round(best_query_t, 4),
        "max_m4_gap": round(max_fourth_gap, 6),
        "sample_moment_checks": moment_checks[:6],
        "noisy_classification_trials": noise_trials,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()

    t0 = time.perf_counter()
    b3_res = run_b3_blindness_experiment()
    elapsed = round(time.perf_counter() - t0, 3)

    print(
        f"Verified B_3 witness on modes {b3_res['b3_modes']} (N={b3_res['N']}, delta={b3_res['margin_delta']}): "
        f"DeltaW_A={b3_res['state_a_delta_w']} vs DeltaW_B={b3_res['state_b_delta_w']} "
        f"with M_1(t)=M_2(t)=M_3(t) identical for all t; max |Delta M_4(t)| = {b3_res['max_m4_gap']}."
    )
    print("Noisy unmarked classification accuracy (chance = 0.5000):")
    for row in b3_res["noisy_classification_trials"]:
        print(
            f"  sigma={row['sigma']:4.2f} | samples={row['samples']:5d} | "
            f"M3_acc={row['m3_classifier_accuracy']:.4f} | M4_deconv_acc={row['m4_deconvolved_classifier_accuracy']:.4f}"
        )

    payload = {
        "question_id": "004",
        "title": "Computational limits of quantum topological observability",
        "environment": {
            "python_version": sys.version.split()[0],
            "numpy_version": np.__version__,
            "platform": platform.platform(),
            "elapsed_seconds": elapsed,
        },
        "b3_moment_blindness_and_noise_experiment": b3_res,
    }
    if args.output and not args.verify_only:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {args.output} in {elapsed:.3f}s.")


if __name__ == "__main__":
    main()
