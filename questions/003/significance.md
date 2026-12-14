# Independent Significance Assessment · Question 003

Evaluated on the 7-dimension `0–4` rubric (independent of solvability).

## Quantitative rubric (0–4 scale)

| Dimension | Score | Justification |
| --- | :---: | --- |
| **Precision** *(gate)* | **4 / 4** | Formalized in Lean 4.12 ([Question.lean](Question.lean)) using pure integer exponentiation `(2 ^ n - imageSize F) ^ m ≤ 2 ^ n` with zero `sorry` or axioms and 10 compile-time `#guard` checks at $n = 4$ and $n = 6$. |
| **Evidence** *(gate)* | **4 / 4** | Backed by reproducible sweeps across $k \in \{2,3,4,5\}$ ($n \le 18$) and exhaustive enumeration of all $65{,}536$ $4$-consecutive-bit rules across $n \in \{9,10,11,12\}$ in [experiments.py](experiments.py). |
| **Explanatory gap** | **4 / 4** | Uncovers both (a) a sharp collision drop (`max_fiber` falling from $k+1$ to $2$ when moving negation from $x_{i+k}$ to $x_{i+1}$ for $k \ge 3$) and (b) an unbroken exponential floor $2^{n/(r-1)}$ on non-zero missing outputs across all $256$ $3$-bit and $65{,}536$ $4$-bit rules. |
| **Generativity** | **4 / 4** | Directly clarifies [Question 001](../001/README.md) (proving empirically that degree $3$ achieves `fiberSize ≤ 2` + `NoAffineComponent` at $n = 6, 12, 18$, isolating degree $2$ vs. $3$) while opening a quantitative rate-vs-locality problem for shift-equivariant Boolean layers. |
| **Consequence** | **3 / 4** | Relevant to near-permutation symmetric cryptography (*almost liftings*, Haugland & Omland 2026) and cellular-automata entropy/surjectivity trade-offs when offsets may scale with block size $n$ (as in bit-permutation / rotation-XOR-AND layers). |
| **Unification** | **3 / 4** | Connects preimage multiplicity (*almost liftings*), affine graph annihilators over $\mathbb{F}_2$, and transfer-matrix / Garden-of-Eden deficit growth rates. |
| **Novelty** | **2 / 4** | Unconfirmed. The contiguous-window subcase is closely tied to 1D surjective cellular-automaton transfer matrices; the $n$-dependent $r$-sparse shift-equivariant setting requires dedicated literature verification. |

**Total rubric score:** **24 / 28** (all gates passed).

## Editorial decision

**Publish as Question 003 (first local-agent-seeded entry, human/computation-sharpened).**  
Demonstrates the intended research workflow: an autonomous local model (`Qwen3-32B`) detected a genuine failed prediction (`Q#2`), parallel already-known candidates ($UT_n(\mathbb{F}_p)$ commutator width) were rejected during literature screening, and independent computation uncovered the broader structural rate barrier.
