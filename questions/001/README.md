# Question 001 · Near-bijectivity without affine components

> Can a sparse, rotation-equivariant, quadratic Boolean transformation be asymptotically almost bijective—with at most two preimages per output—without preserving any nonzero affine output component?

**Status:** `open-status-unconfirmed` · `evidence-supported` (AI-generated candidate; formalization compiled in Lean 4.12.0; novelty and open status unconfirmed).

---

## 1. Precise mathematical question

Does there exist a fixed integer $r \ge 1$ such that for arbitrarily large even dimensions $n \ge 4$ (with missing-output fraction tending to zero along an infinite subsequence of even widths), one can construct a map $F_n : \mathbb{F}_2^n \to \mathbb{F}_2^n$ satisfying all five conditions simultaneously?

1. **Cyclic shift equivariance:** $F_n$ commutes with cyclic rotation of coordinates.
2. **Bounded-support quadratic locality:** Every output coordinate $F_n(x)_i$ has algebraic degree at most $2$ over $\mathbb{F}_2$ and depends on at most $r$ input coordinates (the selected coordinate offsets may depend on $n$; this bounds support size, not geometric radius).
3. **Asymptotic near-bijectivity (non-bijective):** $F_n$ is not bijective, while its missing-output fraction $(2^n - |\operatorname{Im}(F_n)|)/2^n \to 0$.
4. **Bounded collision multiplicity:** Every output $y \in \mathbb{F}_2^n$ has at most two preimages ($|F_n^{-1}(y)| \le 2$).
5. **No affine output component:** For every nonzero mask $a \in \mathbb{F}_2^n \setminus \{0\}$, the component $x \mapsto a \cdot F_n(x)$ is not affine over $\mathbb{F}_2$ (where constant functions count as affine).

[Question.lean](Question.lean) formalizes this statement as `Q001.question : Prop` in Lean 4 without `sorry`, `axiom`, or any claimed proof.

---

## 2. Empirical motivation and structural tension

Exhaustive experiments in [experiments.py](experiments.py) (exact outputs recorded in [results.json](results.json)) expose a sharp tension between **collision bound $\le 2$** and **absence of affine components**:

### Family A: Pair-product maps $F_{n,d}(x)_i = x_i \oplus (x_{i+1} \land x_{i+d})$ ($2 \le d < n$)

Across every tested even dimension $n \in \{4, 6, \dots, 22\}$, a unique offset $d = n/2 + 1$ minimizes the number of unreachable outputs, achieving $2^n - |\operatorname{Im}(F_n)| = 2^{n/2 - 1}$ (missing fraction $2^{-(n/2 + 1)} \to 0$) and maximum preimage count $2$:

| Even $n$ | Unique best $d$ | Missing outputs | Missing fraction | Max preimages | Affine component dim |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 3 | 2 | $0.125000$ | 2 | 2 |
| 6 | 4 | 4 | $0.062500$ | 2 | 3 |
| 8 | 5 | 8 | $0.031250$ | 2 | 4 |
| 10 | 6 | 16 | $0.015625$ | 2 | 5 |
| 12 | 7 | 32 | $0.007812$ | 2 | 6 |
| 14 | 8 | 64 | $0.003906$ | 2 | 7 |
| 16 | 9 | 128 | $0.001953$ | 2 | 8 |
| 18 | 10 | 256 | $0.000977$ | 2 | — |
| 20 | 11 | 512 | $0.000488$ | 2 | — |
| 22 | 12 | 1024 | $0.000244$ | 2 | — |

**Why it fails Condition 5:** For $n = 2m$ and $d = m + 1$, shifting by $m$ swaps the two factors of the quadratic term ($x_{i+1} \land x_{i+m+1}$ vs. $x_{i+m+1} \land x_{i+2m+1} = x_{i+m+1} \land x_{i+1}$). Their XOR cancels identically, yielding $m = n/2$ independent affine input–output identities:

$$
F_{2m, m+1}(x)_i \oplus F_{2m, m+1}(x)_{i+m} = x_i \oplus x_{i+m} \qquad (0 \le i < m).
$$

This preserved opposite-pair parity makes $F_{2m, m+1}$ easy to analyze and invert despite its nonlinear local rule, violating `NoAffineComponent`.

### Family B: Daemen's $\chi_n(x)_i = x_i \oplus (\neg x_{i+1} \land x_{i+2})$

Across even widths $n \in \{4, 6, \dots, 18\}$, $\chi_n$ has $2^{n/2}$ missing outputs (missing fraction $2^{-n/2} \to 0$) and **zero** affine output components—**but violates Condition 4** because $0^n$, $(01)^{n/2}$, and $(10)^{n/2}$ all map to $0^n$, forcing $|F_n^{-1}(0^n)| = 3$ (`max_preimages = 3` at every tested even width).

### Exhaustive 3-consecutive-bit rule screen

Testing all $256$ shift-equivariant local rules $r(x_i, x_{i+1}, x_{i+2})$ across widths $n \in \{4, 6, 8, 10\}$ yields **zero surviving rules** that are simultaneously non-bijective, satisfy $|F_n^{-1}(y)| \le 2$, and have no nonzero affine output component. Any positive construction must therefore use support $r > 3$ or non-consecutive / $n$-dependent offsets.

---

## 3. Why this matters (relevance and limitations)

- **Minimal-degree near-bijections without linear shortcuts:** Shift-invariant quadratic maps (degree $2$) achieve minimal nonlinear gate depth in bit-sliced hardware and zero-knowledge / MPC-friendly primitives. In known quadratic families, bounding collisions to $|F_n^{-1}(y)| \le 2$ relies on exact affine invariants ($F_{2m, m+1}$), whereas eliminating affine invariants ($\chi_{2m}$) pushes preimage multiplicity to $\ge 3$ (while [Question 003](../003/README.md) shows degree $3$ *can* achieve $|F_n^{-1}(y)| \le 2$ without affine components). Resolving Question 001 would determine whether degree $2$ imposes a fundamental algebraic obstruction between 2-to-1 collision caps and affine-freeness.
- **Limitations:** Specialist structural question in Boolean transformations and cellular automata; excluding exact affine relations does not rule out approximate Walsh correlations or establish cryptographic security. See [significance.md](significance.md) and [references.md](references.md) for the full rubric and literature log.

---

## 4. Reproducing the checks

From the repository root:

```sh
python questions/001/experiments.py --verify-only
lean -DwarningAsError=true questions/001/Question.lean
```
