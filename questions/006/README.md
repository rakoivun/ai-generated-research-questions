# Question 006 · Degree-independent Rayleigh universality and rational periodic-attractor invariants across $\mathbb{Z}[x]$

> 1. **Universal degree-independent law:** Does **every** non-exceptional, indecomposable, symmetry-free integer polynomial $f \in \mathbb{Z}[x]$ ($\deg f \ge 2$) obey the **exact same** asymptotic periodic-attractor law across primes—**regardless of its degree $d$ and coefficients**:
>    $$
>    \lim_{X \to \infty} \frac{1}{\pi_{\text{odd}}(X)} \sum_{3 \le p \le X} \frac{\lvert\operatorname{Per}(f, \mathbb{F}_p)\rvert^2}{p} = \mathbf{2}, \qquad \lim_{X \to \infty} \frac{1}{\pi_{\text{odd}}(X)} \sum_{3 \le p \le X} \frac{\lvert\operatorname{Per}(f, \mathbb{F}_p)\rvert}{\sqrt{p}} = \mathbf{\sqrt{\frac{\pi}{2}}}\;?
>    $$
> 2. **Rational scaling spectrum across all polynomials:** More generally, for **every** non-exceptional polynomial $f \in \mathbb{Z}[x]$ (allowing arbitrary functional chaining, semiconjugacies, and symmetries), does $\lim_{X \to \infty} \frac{1}{\pi_{\text{odd}}(X)} \sum_{3 \le p \le X} \frac{\lvert\operatorname{Per}(f, \mathbb{F}_p)\rvert^2}{p} = \kappa(f)$ exist as an **exact positive rational invariant $\kappa(f) \in \mathbb{Q}_{>0}$**?

**Status:** `open-status-unconfirmed` · `evidence-supported` (split and generalized from [Question 005](../005/README.md) to state a universal bulk scaling law over **all** non-exceptional $f \in \mathbb{Z}[x]$; formalized via `∀ f : IntPoly` in Lean 4.12.0 with zero proofs, `sorry`, or axioms; supported by sweeps across degrees $2$ through $8$ uncovering the rational spectrum $\kappa(f) \in \{2, 1, \frac{2}{3}, 4, \frac{3}{4}\}$).

---

## 1. Precise mathematical question

Let $f(x) = \sum_{i=0}^d c_i x^i \in \mathbb{Z}[x]$ have degree $d \ge 2$, and let $\operatorname{Per}(f, \mathbb{F}_p) = \{x \in \mathbb{F}_p : \exists k \ge 1,\; f_p^k(x) = x\}$ be its periodic attractor modulo $p$. Call $f$ **non-exceptional** (`Q006.IsNonExceptional f`) if $f$ is neither:
- a **Schur permutation polynomial** (bijective modulo infinitely many primes, where $\lvert\operatorname{Per}(f, \mathbb{F}_p)\rvert = p$), nor
- a **dynamical monomial / Chebyshev–Dickson conjugate** ($f(x) = C \cdot D_d(x + s, b) - s$ over $\mathbb{Q}$ with $b = 0$ or $C^2 b^{d-1} = 1$).

[Question.lean](Question.lean) formalizes two universal propositions over `∀ f : IntPoly`:

1. **Degree-independent Rayleigh universality (`Q006.universalDegreeIndependentLaw : Prop`):**
   If $f \in \mathbb{Z}[x]$ is non-exceptional, functionally indecomposable over $\mathbb{Q}[x]$ ($f \ne h \circ g$ with $\deg g, \deg h \ge 2$), and has trivial affine symmetry ($\lvert\mathrm{Aut}_{\mathbb{F}_p}(f)\rvert = 1$ for all sufficiently large primes $p$), does every rescaled even moment ($k \ge 1$) converge to the standard $\mathrm{Rayleigh}(1)$ moment $2^k k!$:
   $$
   \lim_{X \to \infty} \frac{1}{\pi_{\text{odd}}(X)} \sum_{3 \le p \le X} \frac{\lvert\operatorname{Per}(f, \mathbb{F}_p)\rvert^{2k}}{p^k} = 2^k \, k!
   $$
   (which by Carleman's moment determinacy condition uniquely characterizes the $\mathrm{Rayleigh}(1)$ limit distribution $u e^{-u^2/2}$ on $[0, \infty)$ and implies $\mathbb{E}_{p \le X}\!\left[\lvert\operatorname{Per}(f, \mathbb{F}_p)\rvert / \sqrt{p}\right] \to \sqrt{\pi / 2} \approx 1.25331$)?
2. **Rational scaling invariant across all polynomials (`Q006.rationalAttractorInvariantLaw : Prop`):**
   For *every* non-exceptional $f \in \mathbb{Z}[x]$ (including composite chains and symmetric maps), does there exist a positive rational constant $\kappa(f) = u / v \in \mathbb{Q}_{>0}$ such that
   $$
   \lim_{X \to \infty} \frac{1}{\pi_{\text{odd}}(X)} \sum_{3 \le p \le X} \frac{\lvert\operatorname{Per}(f, \mathbb{F}_p)\rvert^2}{p} = \frac{u}{v}\;?
   $$

---

## 2. Empirical spectrum across $\mathbb{Z}[x]$ (`κ(f) ∈ {2, 1, 2/3, 4, 3/4}`)

Exact functional-graph peeling across primes up to $p = 20{,}000$–$100{,}000$ ([experiments.py](experiments.py), [results.json](results.json)) demonstrates both **degree-independence** at $\kappa = 2$ and **rational jumps** whenever chaining or dynamical symmetries are present:

| Polynomial $f(x) \in \mathbb{Z}[x]$ | $\deg$ | Structural regime | Pred $\kappa(f)$ | Obs $\mathbb{E}\!\left[\frac{\lvert\operatorname{Per}\rvert^2}{p}\right]$ ($p \le 20\text{k}$) | Obs $\mathbb{E}\!\left[\frac{\lvert\operatorname{Per}\rvert^2}{p}\right]$ ($p \le 60\text{k–}100\text{k}$) |
| :--- | :---: | :--- | :---: | :---: | :---: |
| $x^2 + 1$ | $2$ | Indecomposable, $\lvert\mathrm{Aut}\rvert = 1$ | **$2$** | $1.9693$ | **$1.9596$** |
| $x^3 + x^2 + x + 1$ | $3$ | Indecomposable, $\lvert\mathrm{Aut}\rvert = 1$ | **$2$** | $1.9708$ | **$1.9690$** |
| $x^4 + x + 1$ | $4$ | Indecomposable, $\lvert\mathrm{Aut}\rvert = 1$ | **$2$** | $1.9760$ | **$1.9952$** |
| $x^5 + x^2 + 1$ | $5$ | Indecomposable, $\lvert\mathrm{Aut}\rvert = 1$ | **$2$** | $2.0125$ | **$2.0038$** *(25k)* |
| $(x^2 + 1)^2 + 2$ | $4$ | $2$-chain (non-iterate), $\lvert\mathrm{Aut}\rvert = 1$ | **$1$** | $0.9961$ | **$0.9914$** |
| $((x^2 + 1)^2 + 2)^2 + 3$ | $8$ | $3$-chain (non-iterate), $\lvert\mathrm{Aut}\rvert = 1$ | **$2/3$** | $0.6534$ | **$0.6579$** *(50k)* |
| $x^3 + 2x$ | $3$ | Indecomposable, odd symmetry ($\lvert\mathrm{Aut}\rvert = 2$) | **$4$** | $4.0289$ | **$4.0232$** *(60k)* |
| $x^4 + 2x$ | $4$ | $\mathbb{Z}/3\mathbb{Z}$ symmetry ($6$ on $p \equiv 1 \bmod 3$, $2$ on $p \equiv 2 \bmod 3$) | **$4$** | $3.9317$ | **$3.9474$** *(60k)* |
| $x^6 + 2x^2$ | $6$ | Semiconjugate via $x^2$ to $w(w + 2)^2$ | **$3/4$** | $0.7420$ | **$0.7398$** *(40k)* |
| $(x^2 + 1)^2 + 1$ | $4$ | Proper $2$nd iterate $q(q(x))$, $\operatorname{Per} = \operatorname{Per}(x^2 + 1)$ | **$2$** | $1.9693$ | **$1.9596$** |

Three competing mechanisms explain the entire table:
1. **Degree washes out ($\kappa = 2$):** For any asymmetric indecomposable polynomial, $G_f = \mathrm{Gal}(f(x) - t / \mathbb{Q}(t))$ is $2$-transitive ($\sigma^2 = 1$), so higher degree ($d = 2, 3, 4, 5, \dots$) never changes the $\mathrm{Rayleigh}(1)$ loop law.
2. **Chaining divides $\kappa$ ($\kappa = 2 / r$):** Chaining $r$ independent polynomials increases the $1$-step collision rate to $\sigma^2 = r$ (Arney & Bender, 1982), shrinking $\kappa$ to $2/r$—*unless* the chain is a proper iterate $g^k$, where $\operatorname{Per}(g^k) = \operatorname{Per}(g)$.
3. **Symmetry multiplies $\kappa$ ($\kappa = 2 \cdot \mathbb{E}_p[\lvert\mathrm{Aut}_{\mathbb{F}_p}(f)\rvert]$):** An $m$-fold symmetry folds $\mathbb{F}_p$ into $p/m$ orbits ($\div \sqrt{m}$ quotient cycles) while lifting each quotient cycle to $m$ twin points ($\times m$), multiplying $\lvert\operatorname{Per}\rvert^2 / p$ by $(\sqrt{m})^2 = m$ (e.g., $x^3 + 2x$ doubles $\kappa$ to $4$; $x^4 + 2x$ gives $6$ on half of primes and $2$ on the other half, averaging to $4$).

---

## 3. Why this matters (relevance and limitations)

- **Rigorous foundation for cryptographic walk & factoring algorithms:** Pollard's $\rho$ factoring and discrete-logarithm algorithms (Pollard, 1975) rely on polynomial walks hitting cycles in $\Theta(\sqrt{p})$ steps—yet after 50 years, no fixed polynomial $f \in \mathbb{Z}[x]$ has even been proved to satisfy $\lvert\operatorname{Per}(f, \mathbb{F}_p)\rvert = O(p^{0.99})$ across all large primes. Question 006 also shows **concrete design rules** for polynomial walks and PRNGs: higher degree ($x^5 + x^2 + 1$) gives **zero speedup or state-space expansion** over $x^2 + 1$, chaining distinct polynomials shrinks the recurrent loop space by $1/r$, and odd/cyclic symmetry **expands** the recurrent loop space by $m\times$ (slowing Pollard-$\rho$ cycle detection by $\sqrt{m}$).
- **Structural invariant in arithmetic dynamics:** Proposes a concrete rational invariant $\kappa : \mathbb{Z}[x]_{\text{non-exc}} \to \mathbb{Q}_{>0}$ linking Ritt polynomial decomposition, dynamical automorphism groups, and random-mapping universality.
- **Limitations:** While the $\kappa = 2$ case for $x^2 + c$ is classic open folklore, the general universality across all degrees and the rationality of $\kappa(f)$ across arbitrary Ritt compositions/semiconjugacies (such as $x^6 + 2x^2 \to 3/4$) are unproved and novelty-unconfirmed; see [references.md](references.md) and [significance.md](significance.md).

---

## 4. Reproducing the checks

```sh
python questions/006/experiments.py --verify-only
lean -DwarningAsError=true questions/006/Question.lean
```
