# Independent Significance Assessment · Question 005

## Quantitative rubric (0–4 scale)

| Dimension | Score | Justification |
| --- | :---: | --- |
| **Precision** *(gate)* | **4 / 4** | Concrete integer polynomial $f(x) = x^3 + x^2 + x + 1$, unambiguous finite-set periodic count $|\operatorname{Per}(f, \mathbb{F}_p)|$, and clean Lean 4.12 formalization ([Question.lean](Question.lean)) with zero `sorry`/axioms and `#guard` verification of the $p = 61$ collapse prime. |
| **Evidence** *(gate)* | **4 / 4** | Exact deterministic functional-graph sweep across all $6{,}056$ odd primes $p \le 60{,}000$ ([experiments.py](experiments.py), [results.json](results.json)), verifying both $\sqrt{\pi/2}$ bulk scaling ($1.25250$ vs. $1.25331$) and the rare collapse primes $p \in \{3, 61, 1301\}$ matching Mertens' $\sum 1/p \approx 2.16$. |
| **Explanatory gap** | **4 / 4** | Exposes a genuine clash between naive intuition ("orbits grow with $p$, so periodic attractors should grow") and the Borel–Cantelli / Mertens lower tail ($\sum_p 1/p = \infty$), while exponential dynatomic degrees $3^k$ block standard Chebotarev density proofs. |
| **Generativity** | **4 / 4** | Generalizes immediately to characterizing *which* polynomials $f \in \mathbb{Z}[x]$ can admit infinitely many total-collapse primes (e.g., Galois obstructions when $f(x) - x$ splits or has fixed-point multiplier constraints!) vs. those where algebraic structure forbids $|\operatorname{Per}| = 1$. |
| **Consequence** | **3 / 4** | Directly clarifies the sharp divide between *density-$1$* prime cycle lower bounds and *all-prime* unconditional cycle bounds in arithmetic dynamics and polynomial pseudorandomness. |
| **Unification** | **3 / 4** | Links functional-graph tree peeling (as in [Question 002](../002/README.md)), Flajolet–Odlyzko random mappings, Mertens' prime harmonic series, and arboreal Galois theory. |
| **Novelty** | **2 / 4** | Unconfirmed pending specialist review in arithmetic dynamics (capped per repository policy while open status is unverified). |

**Total rubric score:** **24 / 28** (all gates passed).
