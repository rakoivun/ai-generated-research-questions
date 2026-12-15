# Independent Significance Assessment · Question 006

## Quantitative rubric (0–4 scale)

| Dimension | Score | Justification |
| --- | :---: | --- |
| **Precision** *(gate)* | **4 / 4** | Quantifies universally over `∀ f : IntPoly` in pure `Std` Lean 4.12 ([Question.lean](Question.lean)) with exact rational polynomial composition, Dickson conjugacy exclusion, Schur permutation exclusion, and `#guard`-checked affine automorphism counts (`zero` proofs, `sorry`, or axioms). |
| **Evidence** *(gate)* | **4 / 4** | Exact functional-graph sweeps across $10$ representative families spanning degrees $2\dots 8$ ([experiments.py](experiments.py), [results.json](results.json)), verifying both degree-independence at $\kappa = 2$ ($d = 2, 3, 4, 5$) and distinct rational plateaus $\kappa \in \{2, 1, \frac{2}{3}, 4, \frac{3}{4}\}$ under chaining, $\mathbb{Z}/2\mathbb{Z}$ & $\mathbb{Z}/3\mathbb{Z}$ symmetries, semiconjugacy, and proper iteration. |
| **Explanatory gap** | **4 / 4** | Separates what washes out under modular wrap-around (polynomial degree $d$ and coefficients when indecomposable and symmetry-free) from the exact algebraic structures that survive to macro-scale ($\sqrt{p}$) loop statistics (Ritt composition chains, affine automorphisms, and semiconjugacies). |
| **Generativity** | **4 / 4** | Defines a concrete conjectural invariant $\kappa : \mathbb{Z}[x]_{\text{non-exc}} \to \mathbb{Q}_{>0}$ and invites an explicit algebraic formula computing $\kappa(f)$ from $f$'s Ritt decomposition tree and automorphism group. |
| **Consequence** | **4 / 4** | Directly informs polynomial walk selection in Pollard-$\rho$ factorization, discrete-log algorithms, and modular PRNGs (explaining why higher degree gives no gain, chaining shrinks recurrent cycles, and symmetries slow collision algorithms). |
| **Unification** | **4 / 4** | Unifies Fried's Schur-conjecture classification, Ritt polynomial decomposition, Burnside monodromy rank, Arney–Bender random mappings, and dynamical automorphism groups. |
| **Novelty** | **2 / 4** | Extends classic quadratic Pollard-$\rho$ folklore ($\kappa = 2$) to a universal `∀ f ∈ ℤ[x]` degree-independence and rational-spectrum conjecture; capped at $2/4$ pending specialist review. |

**Total rubric score:** **26 / 28** (all gates passed).
