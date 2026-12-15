# Independent Significance Assessment · Question 006

## Quantitative rubric (0–4 scale)

| Dimension | Score | Justification |
| --- | :---: | --- |
| **Precision** *(gate)* | **4 / 4** | Exact rational moment-tower formulation (`hasRayleighScaling` in [Question.lean](Question.lean)) uniquely characterizing the $\mathrm{Rayleigh}(1/\sigma)$ limit (and its $\sqrt{\pi / (2\sigma^2)}$ mean via Carleman's condition) in pure `Std` Lean 4.12 without `sorry` or `axiom`. |
| **Evidence** *(gate)* | **4 / 4** | Exact deterministic functional-graph sweeps across $3{,}244$ odd primes $p \le 30{,}000$ in [experiments.py](experiments.py) ([results.json](results.json)) and $9{,}591$ primes $p \le 100{,}000$ in C++, confirming three distinct Galois-rank plateaus ($\sigma^2 = 1, 2, 3 \implies M_2 \approx 2, 1, 2/3$ and $M_1 \approx 1.253, 0.886, 0.724$) plus the proper-iterate invariance counterexample $(x^2+1)^2 + 1$. |
| **Explanatory gap** | **4 / 4** | Bridges a 50-year gap between empirical $\Theta(\sqrt{p})$ polynomial dynamics and best proven bounds ($o(p)$ above, $\log\log p$ below), while showing precisely *which* local non-randomness survives modular wrap-around ($\sigma^2 = \operatorname{rank}(G_f) - 1$) and *which* washes out (higher single-step moments, leaf fraction $1/3$ vs. $1/e$). |
| **Generativity** | **4 / 4** | Predicts a testable Galois-group classification of periodic-attractor constants across all non-exceptional polynomials $f \in \mathbb{Z}[x]$ (and rational maps on $\mathbb{P}^1(\mathbb{F}_p)$), immediately separating indecomposable maps, generic compositions, and conjugates of proper iterates. |
| **Consequence** | **4 / 4** | Directly governs cycle-collision complexity in Pollard-$\rho$ factorization, discrete-log walks, and polynomial PRNG state-space size: composing two distinct quadratics shrinks the recurrent attractor by $\sqrt{2}$ and cuts its squared size in half. |
| **Unification** | **4 / 4** | Connects Burnside's permutation-rank lemma on monodromy groups $\mathrm{Gal}(f(x)-t/\mathbb{Q}(t))$, Chebotarev's density theorem, Arney–Bender constrained random mappings, and Carleman's Rayleigh moment tower. |
| **Novelty** | **2 / 4** | While the $\sigma^2 = 1$ quadratic heuristic dates to Pollard (1975), the monodromy-rank Rayleigh law $\sigma^2(f) = \operatorname{rank}(G_f) - 1$ separating non-iterate compositions from proper iterates is unconfirmed in prior arithmetic dynamics literature (capped at $2/4$ pending specialist review). |

**Total rubric score:** **26 / 28** (all gates passed).
