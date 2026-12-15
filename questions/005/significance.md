# Independent Significance Assessment · Question 005

## Quantitative rubric (0–4 scale)

| Dimension | Score | Justification |
| --- | :---: | --- |
| **Precision** *(gate)* | **4 / 4** | Concrete integer polynomial $f(x) = x^3 + x^2 + x + 1$, unambiguous finite-set periodic count $\lvert \operatorname{Per}(f, \mathbb{F}_p)\rvert$, and clean Lean 4.12 formalization ([Question.lean](Question.lean)) with zero `sorry`/axioms and `#guard` verification of the $p = 61$ collapse prime. |
| **Evidence** *(gate)* | **4 / 4** | Full-peeling sweep across $9{,}591$ odd primes $p \le 10^5$ plus exact two-stage C++ verification ([collapse_scan.cpp](collapse_scan.cpp)) across all $5{,}761{,}454$ odd primes $p \le 10^8$, certifying $\sqrt{\pi/2}$ bulk scaling, four doubly-exponential total-collapse primes $p \in \{3, 61, 1301, 5910607\}$ (depth $5{,}439$ at $p = 5{,}910{,}607$), and the $29/96$ joint Chebotarev factor. |
| **Explanatory gap** | **4 / 4** | Exposes the tension between canonical-height orbit growth and the Mertens lower tail ($\sum_p 1/p = \infty$) modulated by Stickelberger ($\Delta_1 = -31$), preimage-starvation ($\Delta_{\text{pre}}$), and wreath-product Chebotarev densities where exponential dynatomic degrees $3^k$ block finite-level Galois proofs. |
| **Generativity** | **4 / 4** | Separates degree-$2$ impossibility ($\lvert \operatorname{Per}(x^2+c, \mathbb{F}_p)\rvert \ge 2$), fixed-rational-target collapse families (Zhuk, 2026), and moving-Galois-target cubics, inviting an arboreal Bateman–Horn constant $\mathfrak{S}(f)$ predicting collapse prime density across $\mathbb{Z}[x]$. |
| **Consequence** | **3 / 4** | Clarifies why *density-$1$* prime cycle lower bounds in arithmetic dynamics fail unconditionally across all primes if the arboreal Mertens heuristic holds, and identifies complete recurrent-entropy collapse in polynomial walks over $\mathbb{F}_p$. |
| **Unification** | **3 / 4** | Connects functional-graph tree peeling ([Question 002](../002/README.md)), Flajolet–Odlyzko random mappings, Stickelberger / Hilbert-class-field splitting, and arboreal wreath-product Galois theory. |
| **Novelty** | **2 / 4** | The fixed-target total-collapse prime problem and $\log \log X$ heuristic were previously formulated by Zhuk (2026, Question 5.2; OEIS A401173–A403569); Question 005 extends this open problem to irreducible-$\Phi_1$ moving-fixed-point cubics and general bounded attractors $\lvert \operatorname{Per}(f, \mathbb{F}_p)\rvert \le C$. |

**Total rubric score:** **24 / 28** (all gates passed).
