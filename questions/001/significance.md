# Independent Significance Assessment · Question 001

Following Section 5 of the *Autonomous Mathematical Question Discovery* specification, candidate questions are evaluated independently of proof feasibility on a `0–4` rubric (`Precision` and `Evidence/Provenance` act as publication gates).

## Quantitative rubric (0–4 scale)

| Dimension | Score | Justification |
| --- | :---: | --- |
| **Precision** *(gate)* | **4 / 4** | All quantifiers, domain restrictions ($n \ge 4$ even, fixed locality bound $r$, degree $\le 2$, fiber bound $\le 2$, asymptotic deficit $\le 1/k$), and definitions are formalized without `sorry` or axioms in [Question.lean](Question.lean). |
| **Evidence** *(gate)* | **4 / 4** | Motivated by reproducible sweeps up to $n = 22$ ($F_{n,d}$), contrast analysis on $\chi_n$ up to $n = 18$, and exhaustive refutation of all 256 3-consecutive-bit local rules at widths $n \in \{4,6,8,10\}$ in [experiments.py](experiments.py). |
| **Explanatory gap** | **3 / 4** | Exposes an unexplained dichotomy: known 2-to-1/1-to-1 near-bijections ($F_{2m, m+1}$) rely on exact affine invariants, whereas known affine-free near-bijections ($\chi_{2m}$) exhibit $\ge 3$-to-1 collisions. |
| **Generativity** | **3 / 4** | A positive answer asks what algebraic mechanism caps fiber size at $2$ without linear invariants; a negative answer invites a quantitative trade-off among locality $r$, image deficit, maximum fiber size, and Walsh/affine leakage. |
| **Novelty** | **2 / 4** | Unconfirmed. Closely adjacent to Haugland & Omland (2026) on shift-invariant almost liftings and Schoone & Daemen (2024) on $\chi_n$, though the specific `fiberSize ≤ 2` + `NoAffineComponent` combination was not confirmed as solved. |
| **Consequence** | **2 / 4** | Specialist relevance to shift-invariant S-box / cellular-automaton layers in symmetric cryptography; absence of exact affine components does not by itself imply cryptographic security or general complexity lower bounds. |
| **Unification** | **2 / 4** | Links preimage multiplicity in finite cellular automata to exact affine graph relations over $\mathbb{F}_2$, though currently confined to quadratic shift-equivariant maps. |

## Qualitative summary

| Evaluation criterion | Assessment |
| --- | --- |
| Mathematical precision | High |
| Unexpectedness | High |
| Potential novelty | Unconfirmed |
| Practical application | Limited (specialist symmetric-crypto / cellular-automata structure) |
| Consequences for other problems | Limited |
| Potential for broader generalization | Promising |

## Editorial decision

**Publish as Question 001 (seeded case study & benchmark gate).**  
The question passes both precision and empirical-evidence gates and cleanly separates *trivial witnesses* (eliminating both $F_{2m, m+1}$ and $\chi_{2m}$, as well as all 256 radius-3 consecutive rules). At the same time, its downstream theoretical consequence (`2/4`) illustrates why the autonomous discovery system must reject the vast majority of merely valid conjectures and search for higher-consequence structural trade-offs.
