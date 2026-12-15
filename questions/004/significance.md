# Independent Significance Assessment · Question 004

## Quantitative rubric (0–4 scale)

| Dimension | Score | Justification |
| --- | :---: | --- |
| **Precision** *(gate)* | **4 / 4** | Finite $(2N+1)$-mode normalized state space, explicit transition-separation margin $\min_x \lvert \psi(x, t_j)\rvert \ge \delta > 0$, exact symmetry-invariant target $\Delta W = \lvert W(t_1) - W(t_0)\rvert$, explicit measurement oracle, and Lean 4 formalization of the exact Parseval moment-hierarchy gates in [Question.lean](Question.lean). |
| **Evidence** *(gate)* | **4 / 4** | Supported by (a) an exact analytic & computational $B_3$-set witness ($N=7$) proving that constant-order moments $k \le 3$ have zero mutual information with $\Delta W$ across all times $t \in \mathbb{R}$ (verified by Monte Carlo noisy deconvolution in [experiments.py](experiments.py) and `#guard` in Lean 4), and (b) 150+ multi-mode nonlinear least-squares trials showing full-moment rigidity at small $N$. |
| **Explanatory gap** | **4 / 4** | Sharp tension between two competing forces: $B_h$-set additive combinatorics hides topological jumps from all moments up to order $\Theta(\log N)$ (where Gaussian noise deconvolution already begins to blow up), yet full moment sequences pin down $\Delta W$ rigidly in small-$N$ numerical tests. |
| **Consequence** | **4 / 4** | Any of the four possible regimes ($\log$/$\operatorname{poly}$ sample complexity, superpolynomial statistical-computational gap, or $C = \infty$ unidentifiability) establishes a substantive theorem linking quantum phase retrieval, periodic Schrödinger dispersion, and minimax moment estimation. |
| **Generativity** | **4 / 4** | Naturally extends to interacting rings (cubic NLS / Gross–Pitaevskii on $S^1$), higher-dimensional tori $\mathbb{T}^d$ (where Ramos 2026 shows even pointwise phase retrieval can fail!), and general topological invariants under coarsened measurements. |
| **Unification** | **4 / 4** | Directly bridges four areas: 1D dynamical phase retrieval, additive combinatorics ($B_h$-sets & Prouhet–Tarry–Escott resonances), statistical Gaussian deconvolution, and quantum phase-slip topology. |
| **Novelty** | **2 / 4** | Unconfirmed pending specialist literature review across harmonic analysis and quantum statistical tomography (capped per repository policy whenever open status is unverified). |

**Total rubric score:** **26 / 28** (highest-scoring entry in the catalogue to date; all gates passed).
