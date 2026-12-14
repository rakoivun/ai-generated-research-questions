# Question 003 · Sub-exponential image-deficit barrier in affine-free bounded-collision Boolean maps

> Can fixed bounds on coordinate support $r$ and preimage multiplicity $c$ admit non-bijective, shift-equivariant, affine-free Boolean maps $F_n : \mathbb{F}_2^n \to \mathbb{F}_2^n$ whose absolute number of unreachable outputs grows *sub-exponentially* in $n$?

**Status:** `open-status-unconfirmed` · `evidence-supported` (originated from a local `Qwen3-32B` discovery cycle on RTX 4090, sharpened via exhaustive $4$-bit cellular-automata sweeps; formalized in Lean 4.12.0; novelty and open status unconfirmed).

---

## 1. Precise mathematical question

Do there exist fixed integers $r \ge 1$ (locality support size) and $c \ge 2$ (maximum preimage multiplicity) such that for every integer $m \ge 1$ and dimension threshold $N$, some dimension $n \ge \max(4, N)$ admits a map $F_n : \mathbb{F}_2^n \to \mathbb{F}_2^n$ satisfying all five conditions simultaneously?

1. **Cyclic shift equivariance:** $F_n$ commutes with cyclic rotation of coordinates.
2. **Bounded support ($r$-locality, arbitrary algebraic degree $\le r$):** Every output coordinate $F_n(x)_i$ depends on at most $r$ input coordinates (the selected offsets may depend on $n$).
3. **Non-bijectivity with sub-exponential absolute deficit:** $F_n$ is not bijective, and $(2^n - |\operatorname{Im}(F_n)|)^m \le 2^n$ (equivalently $\frac{1}{n}\log_2(2^n - |\operatorname{Im}(F_n)|) \le \frac{1}{m}$).
4. **Uniformly bounded collision multiplicity:** $|F_n^{-1}(y)| \le c$ for every $y \in \mathbb{F}_2^n$.
5. **No affine output component:** For every nonzero mask $a \in \mathbb{F}_2^n \setminus \{0\}$, $x \mapsto a \cdot F_n(x)$ is not affine over $\mathbb{F}_2$ (constants count as affine).

Equivalently, a *negative* answer states that every fixed pair $(r, c)$ imposes a strictly positive exponential growth rate $2^n - |\operatorname{Im}(F_n)| \ge 2^{\alpha(r, c)\,n}$ ($\alpha(r,c) > 0$) on every non-bijective, shift-equivariant, affine-free Boolean transformation.

[Question.lean](Question.lean) formalizes this proposition as `Q003.question : Prop` in Lean 4 without `sorry`, `axiom`, or proof claims.

---

## 2. Discovery provenance and empirical motivation

During an autonomous discovery run on local `Qwen3-32B`, the Explorer tested the mixed-degree cyclic rule
$$
\chi^{(3)}_{\mathrm{far}}(x)_i = x_i \oplus (x_{i+1} \land x_{i+2}) \oplus (x_{i+1} \land x_{i+2} \land x_{i+3}) = x_i \oplus (x_{i+1} \land x_{i+2} \land \neg x_{i+3}),
$$
predicting a non-zero image deficit at even width $n = 4$, and observed instead that $n = 4$ is a **full bijection**. Extending this observation across widths and across the $(k+1)$-local hierarchy ($k \in \{2,3,4,5\}$) in [experiments.py](experiments.py) ([results.json](results.json)) revealed two structural phenomena:

### Phenomenon A: Degree $3$ unlocks `max_fiber = 2` without affine components (contrasting Question 001)

Compare two $(k+1)$-local rules differing only in whether the negated neighbor sits at distance $k$ or distance $1$ from $x_i$:

- **Far-negated:** $\chi^{(k)}_{\mathrm{far}}(x)_i = x_i \oplus (x_{i+1} \land \dots \land x_{i+k-1} \land \neg x_{i+k})$
- **Adjacent-negated:** $\chi^{(k)}_{\mathrm{adj}}(x)_i = x_i \oplus (\neg x_{i+1} \land x_{i+2} \land \dots \land x_{i+k})$

Both are bijections whenever $k \nmid n$. Whenever $n = k m$ ($m \ge 2$), both have **zero** affine output components and identical missing-output count $k \cdot 2^{m - 1} = \frac{k}{2}\,2^{n/k}$, yet radically different maximum fiber sizes for $k \ge 3$:

| $k$ (degree) | Support $r$ | Non-bijective widths $n = km$ | Missing outputs | $\chi^{(k)}_{\mathrm{far}}$ max fiber | $\chi^{(k)}_{\mathrm{adj}}$ max fiber | Affine components |
| :---: | :---: | --- | --- | :---: | :---: | :---: |
| 2 | 3 | $4, 6, 8, \dots, 18$ | $2 \cdot 2^{n/2 - 1} = 2^{n/2}$ | 3 | 3 | 0 |
| 3 | 4 | $6, 9, 12, 15, 18$ | $3 \cdot 2^{n/3 - 1}$ | **4** | **2** | 0 |
| 4 | 5 | $8, 12, 16$ | $4 \cdot 2^{n/4 - 1}$ | **5** | **2** | 0 |
| 5 | 6 | $10, 15$ | $5 \cdot 2^{n/5 - 1}$ | **6** | **2** | 0 |

In particular, along even multiples $n = 6m \in \{6, 12, 18, \dots\}$, $\chi^{(3)}_{\mathrm{adj}}$ satisfies *every* requirement of [Question 001](../001/README.md) except its algebraic-degree $\le 2$ constraint—isolating **quadratic vs. cubic degree** as the exact barrier in Question 001.

### Phenomenon B: Exponential deficit floor across all $65{,}536$ $4$-bit consecutive rules

Although increasing locality $r = k + 1$ lowers the exponential growth rate $\frac{1}{n}\log_2(2^n - |\operatorname{Im}(F_n)|)$ to $\frac{1}{r - 1}$ while maintaining $|F_n^{-1}(y)| \le 2$ for $r \ge 4$, no fixed $r$ in this hierarchy achieves sub-exponential deficit (such as $O(1)$ or $n^{O(1)}$ missing states). Exhaustively screening all $65{,}536$ shift-equivariant $4$-consecutive-bit Boolean rules confirms that no small-deficit non-bijective rules exist:

| Width $n$ | Bijective $4$-bit rules | Rules with $0 < \text{missing} \le 32$ | Minimum non-zero missing outputs |
| ---: | ---: | ---: | ---: |
| 9 | 44 | 24 | $12 = 3 \cdot 2^{9/3 - 1}$ |
| 10 | 40 | 24 | $32 = 2^{10/2}$ |
| 11 | 64 | **0** | $> 32$ |
| 12 | 20 | 16 | $24 = 3 \cdot 2^{12/3 - 1}$ |

---

## 3. Why this matters (relevance and limitations)

- **Design limits of near-permutation cryptographic layers (*almost liftings*):** In lightweight and bit-sliced symmetric cryptography (generalizing Keccak's $\chi$ layer; see Haugland & Omland, 2026), designers sometimes trade strict bijectivity for lower gate depth or latency while keeping preimage multiplicity bounded ($|F_n^{-1}(y)| \le c$) and avoiding exact affine input–output relations (`NoAffineComponent`). Question 003 asks whether **every** such sparse, bounded-collision, affine-free layer *must* sacrifice an exponentially growing number of unreachable states ($2^{\Omega(n)}$), or whether $n$-dependent sparse wiring can shrink the unreachable set to sub-exponential size ($O(1)$ or $n^{O(1)}$ states).
- **Non-geometric vs. contiguous cellular-automata dynamics:** For fixed contiguous-radius 1D cellular automata, periodic image sizes are governed by de Bruijn transfer-matrix eigenvalues. Allowing $r$ coordinate offsets that scale with $n$ (as in bit-permutation + local S-box architectures) breaks 1D transfer-matrix locality; resolving Question 003 would show whether bounded *combinatorial* locality alone enforces an exponential Garden-of-Eden floor once affine shortcuts are excluded.
- **Direct clarification of [Question 001](../001/README.md):** Phenomenon A shows that raising algebraic degree from $2$ to $3$ immediately achieves $|F_n^{-1}(y)| \le 2$ without affine components ($\chi^{(3)}_{\mathrm{adj}}$ on $n = 6m$), isolating **quadratic vs. cubic degree** as the exact structural boundary in Question 001.
- **Limitations:** Absence of exact affine components does not guard against high-probability *approximate* linear correlations or differential trails, and no direct cryptographic security proof or circuit complexity lower bound is claimed. See [significance.md](significance.md) and [references.md](references.md) for the full rubric and literature log.

---

## 4. Reproducing the checks

```sh
python questions/003/experiments.py --verify-only
lean -DwarningAsError=true questions/003/Question.lean
```
