# Independent Significance Assessment · Question 002

## Quantitative rubric (0–4 scale)

| Dimension | Score | Justification |
| --- | :---: | --- |
| **Precision** *(gate)* | **4 / 4** | Exact deterministic map, explicit positivity clause $\epsilon_n > 0$ for all even $n \ge 4$, and pointwise convergence formalized and compiler-checked in [Question.lean](Question.lean) without `sorry` or axioms. |
| **Evidence** *(gate)* | **4 / 4** | Exhaustive functional-graph peeling verified through $n = 28$ ($2.68 \times 10^8$ states) in [recheck_4_to_28.csv](recheck_4_to_28.csv) and archived through $n = 30$ ($1.07 \times 10^9$ states) in [results.csv](results.csv), matching $1/(1+\tau)$ within $0.0165$ across $\tau \in \{0.25, 0.5, 1, 2, 4, 8\}$. |
| **Explanatory gap** | **4 / 4** | A purely deterministic, 3-local shift-invariant rule exhibits clean macroscopic $1/(1+\tau)$ coalescent/second-order scaling over hundreds of iterations once time is rescaled solely by the single-step deficit $\epsilon_n$. |
| **Generativity** | **4 / 4** | Both confirmation (deriving a hydrodynamic / mean-field scaling law for deterministic cellular automata) and refutation (identifying systematic correlation drift away from $1/(1+\tau)$ at larger $n$) open substantive questions on universality classes of almost-bijective dynamical systems. |
| **Unification** | **3 / 4** | Connects shift-invariant Boolean algebra, elementary cellular automaton Rule 120, functional-graph tree pruning, and kinetic scaling limits. |
| **Consequence** | **3 / 4** | Clarifies macroscopic irreversibility and entropy loss under iterated near-permutations; no direct cryptographic break or complexity lower bound is claimed. |
| **Novelty** | **2 / 4** | Unconfirmed pending specialist review in cellular-automata scaling limits and random/deterministic functional-graph dynamics. |

**Total rubric score:** **24 / 28** (all gates passed).
