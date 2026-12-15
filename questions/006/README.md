# Question 006 · Monodromy-rank Rayleigh scaling of periodic attractors in polynomial dynamics over $\mathbb{F}_p$

> Across primes $p \to \infty$, does the rescaled periodic-attractor size $|\operatorname{Per}(f, \mathbb{F}_p)| / \sqrt{p}$ of every non-exceptional integer polynomial $f \in \mathbb{Z}[x]$ (not conjugate to a proper iterate $g^k$, $k \ge 2$) converge in all moments to a **Rayleigh distribution** $\mathrm{Rayleigh}\!\left(1 / \sigma(f)\right)$ whose scale is governed solely by the **monodromy permutation rank** $\sigma^2(f) = \operatorname{rank}\!\left(\mathrm{Gal}(f(x) - t / \mathbb{Q}(t))\right) - 1$:
> $$
> \lim_{X \to \infty} \frac{1}{\pi_{\text{odd}}(X)} \sum_{3 \le p \le X} \frac{|\operatorname{Per}(f, \mathbb{F}_p)|}{\sqrt{p}} = \sqrt{\frac{\pi}{2\,\sigma^2(f)}}, \qquad \lim_{X \to \infty} \frac{1}{\pi_{\text{odd}}(X)} \sum_{3 \le p \le X} \frac{|\operatorname{Per}(f, \mathbb{F}_p)|^2}{p} = \frac{2}{\sigma^2(f)}\;?
> $$

**Status:** `open-status-unconfirmed` · `evidence-supported` (split from [Question 005](../005/README.md) to isolate the bulk $\Theta(\sqrt{p})$ scaling law from the extreme $1/p$ lower-tail collapse primes; formalized in Lean 4.12.0 via the exact rational Rayleigh moment tower; no proof supplied; see Section 3 and [references.md](references.md) for relation to the classic Pollard-$\rho$ quadratic heuristic and Arney–Bender constrained random mappings).

---

## 1. Precise mathematical question

A deterministic polynomial $f \in \mathbb{Z}[x]$ of degree $d \ge 2$ is manifestly **not** a uniform random mapping at step $1$: every residue $y \in \mathbb{F}_p$ has at most $d$ preimages rather than a $\mathrm{Poisson}(1)$ count, and an indecomposable cubic misses $1/3 \approx 33.33\%$ of $\mathbb{F}_p$ rather than $1/e \approx 36.79\%$. Which parts of this algebraic non-randomness wash out under repeated modular wrap-around, and which parts permanently shift the asymptotic size of the periodic attractor $\operatorname{Per}(f, \mathbb{F}_p)$?

Let $G_f = \mathrm{Gal}(f(x) - t / \mathbb{Q}(t)) \le S_d$ denote the monodromy Galois group of $f$, and let $\operatorname{rank}(G_f)$ denote the number of orbits of $G_f$ on ordered pairs $\{1, \dots, d\}^2$. By Chebotarev's density theorem and Burnside's lemma, the asymptotic $1$-step ordered-pair coalescence variance modulo $p$ is an **exact positive integer**:
$$
\sigma^2(f) = \lim_{p \to \infty} \frac{1}{p} \sum_{y \in \mathbb{F}_p} |f_p^{-1}(y)|\bigl(|f_p^{-1}(y)| - 1\bigr) = \operatorname{rank}(G_f) - 1.
$$
- When $f$ is **indecomposable** (e.g., $x^2 + 1$, $x^3 + x^2 + x + 1$, $x^4 + x + 1$), $G_f$ acts $2$-transitively ($\operatorname{rank}(G_f) = 2$), forcing $\sigma^2(f) = \mathbf{1}$ despite bounded maximum in-degree $d$.
- When $f = h \circ g$ is **decomposable** (e.g., $c_4(x) = (x^2 + 1)^2 + 2$ with $G_{c_4} \cong D_4$, $\operatorname{rank} = 3$; or $c_8(x) = ((x^2 + 1)^2 + 2)^2 + 3$ with $G_{c_8} \cong S_2 \wr S_2 \wr S_2$, $\operatorname{rank} = 4$), extra root-pair orbits raise $\sigma^2(f)$ to **$2$** and **$3$**.

**Question 006 ([Question.lean](Question.lean)):**
1. **Indecomposable cubic Rayleigh law (`Q006.cubicUnitRayleighQuestion : Prop`):** For $f_1(x) = x^3 + x^2 + x + 1$ ($\sigma^2 = 1$), does the prime-averaged $2k$-th rescaled periodic moment converge for every $k \ge 1$ to the unit Rayleigh moment $2^k k!$:
   $$
   \lim_{X \to \infty} \frac{1}{\pi_{\text{odd}}(X)} \sum_{3 \le p \le X} \frac{|\operatorname{Per}(f_1, \mathbb{F}_p)|^{2k}}{p^k} = 2^k \, k!
   $$
   (which by Carleman's moment determinacy condition uniquely determines the $\mathrm{Rayleigh}(1)$ limit law $u e^{-u^2/2}$ on $[0, \infty)$ and implies $\frac{1}{\pi_{\text{odd}}(X)} \sum_{3 \le p \le X} \frac{|\operatorname{Per}(f_1, \mathbb{F}_p)|}{\sqrt{p}} \to \sqrt{\frac{\pi}{2}} \approx 1.25331$)?
2. **Monodromy-rank hierarchy (`Q006.question : Prop`):** Do the non-iterate polynomials $f_1(x) = x^3 + x^2 + x + 1$ ($\sigma^2 = 1$), $c_4(x) = (x^2 + 1)^2 + 2$ ($\sigma^2 = 2$), and $c_8(x) = ((x^2 + 1)^2 + 2)^2 + 3$ ($\sigma^2 = 3$) obey the general $\mathrm{Rayleigh}(1 / \sigma)$ moment-tower law
   $$
   \lim_{X \to \infty} \frac{1}{\pi_{\text{odd}}(X)} \sum_{3 \le p \le X} \frac{|\operatorname{Per}(f, \mathbb{F}_p)|^{2k}}{p^k} = \frac{2^k \, k!}{\bigl(\sigma^2(f)\bigr)^k} \qquad (\forall k \ge 1),
   $$
   shrinking mean periodic-set sizes to $\sqrt{\frac{\pi}{2}}$, $\sqrt{\frac{\pi}{4}}$, and $\sqrt{\frac{\pi}{6}}$ times $\sqrt{p}$ (and squared sizes to $2p$, $p$, and $\frac{2}{3}p$)?

---

## 2. Empirical evidence and the proper-iterate exception

Exact functional-graph peeling across all $3{,}244$ odd primes $p \le 30{,}000$ in [experiments.py](experiments.py) ([results.json](results.json))—verified further in C++ across all $9{,}591$ odd primes $p \le 100{,}000$—confirms all three Galois-rank plateaus **and** exposes why multi-step polynomial dynamics cannot be reduced naively to $1$-step random mappings:

| Polynomial $f(x)$ | $G_f$ | $1$-step $\sigma^2_{\text{obs}}$ ($p \le 30\text{k}$) | Proper iterate? | Pred $\sqrt{\frac{\pi}{2\sigma_{\text{eff}}^2}}$ | Obs $\mathbb{E}\!\left[\frac{\lvert \operatorname{Per}\rvert}{\sqrt{p}}\right]$ ($p \le 100\text{k}$) | Pred $\frac{2}{\sigma_{\text{eff}}^2}$ | Obs $\mathbb{E}\!\left[\frac{\lvert \operatorname{Per}\rvert^2}{p}\right]$ ($p \le 100\text{k}$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $q_1(x) = x^2 + 1$ | $S_2$ | $0.9964$ | No | **$1.2533$** | **$1.2404$** | **$2.0000$** | **$1.9596$** |
| $f_1(x) = x^3 + x^2 + x + 1$ | $S_3$ | $0.9966$ | No | **$1.2533$** | **$1.2449$** | **$2.0000$** | **$1.9690$** |
| $g_4(x) = x^4 + x + 1$ | $S_4$ | $0.9965$ | No | **$1.2533$** | **$1.2543$** | **$2.0000$** | **$1.9952$** |
| $c_4(x) = (x^2 + 1)^2 + 2$ | $D_4$ | $1.9927$ | No | **$0.8862$** | **$0.8834$** | **$1.0000$** | **$0.9914$** |
| $c_6(x) = (x^2+1)^3 + (x^2+1) + 1$ | $S_2 \wr S_3$ | $1.9935$ | No | **$0.8862$** | **$0.8925$** *(50k)* | **$1.0000$** | **$1.0072$** *(50k)* |
| $c_8(x) = ((x^2 + 1)^2 + 2)^2 + 3$ | $S_2^{\wr 3}$ | $2.9896$ | No | **$0.7236$** | **$0.7207$** *(50k)* | **$0.6667$** | **$0.6579$** *(50k)* |
| $q_1^{(2)}(x) = (x^2 + 1)^2 + 1$ | $D_4$ | $1.9930$ | **Yes ($q_1 \circ q_1$)** | **$1.2533$** | **$1.2404$** | **$2.0000$** | **$1.9596$** |

Look at the contrast between the two quartics $(x^2 + 1)^2 + 2$ and $(x^2 + 1)^2 + 1$:
- Both have monodromy group $D_4$ and identical asymptotic $1$-step coalescence variance $\sigma^2_{\text{1-step}} = 2$.
- Yet $(x^2 + 1)^2 + 1 = q_1(q_1(x))$ is a **proper iterate**, so $\operatorname{Per}(q_1 \circ q_1) = \operatorname{Per}(q_1)$ identically at every prime (`M_2 = 1.9596`), defying memoryless $1$-step Arney–Bender random mappings—whereas shifting the outer constant by $1$ to $(x^2 + 1)^2 + 2$ destroys the iterate alignment and drops `M_2` by half to `0.9914`!

---

## 3. Why this matters (relevance and limitations)

- **50-year theoretical gap behind Pollard's $\rho$ and pseudorandom walks:** Since Pollard (1975), integer factorization and discrete-logarithm algorithms have relied on the unproved heuristic that polynomial iteration modulo $p$ collides on a $\Theta(\sqrt{p})$ state space. Current rigorous theorems for fixed low-degree polynomials over $\mathbb{F}_p$ cannot even establish $|\operatorname{Per}(f, \mathbb{F}_p)| = O(p^{0.99})$ across all large primes or $\Omega(p^{0.01})$ across most primes (Juul et al., 2016; Chang et al., 2018).
- **Pinpointing what survives vs. washes out of deterministic formulas:** Shows that single-step bounded degree ($d \le 3$) and non-Poisson leaf density ($1/3 \ne 1/e$) completely wash out whenever $G_f$ is $2$-transitive ($\sigma^2 = 1$), whereas imprimitivity ($G_f$ of rank $\ge 3$ without proper-iterate conjugacy) permanently compresses the periodic attractor by $1 / \sqrt{\operatorname{rank}(G_f) - 1}$.
- **Complementary to [Question 005](../005/README.md):** Question 006 governs the **bulk** distribution of $|\operatorname{Per}(f, \mathbb{F}_p)| / \sqrt{p}$ across almost all primes, whereas [Question 005](../005/README.md) probes the **extreme $O(1/p)$ lower tail** ($|\operatorname{Per}(f, \mathbb{F}_p)| \le C$) where a negligible $\sim \ln \ln X$ set of primes collapses without affecting bulk moments.
- **Limitations:** For $\sigma^2 = 1$ quadratics ($x^2 + c$), the $\sqrt{\pi p / 2}$ law is well-known open folklore; the newer element here is the explicit Galois-rank law $\sigma^2(f) = \operatorname{rank}(G_f) - 1$ across decomposable non-iterate polynomials (requiring exclusion not only of monomial/Chebyshev maps and proper iterates $g^k$, but potentially generalized Ritt semi-conjugates; see [references.md](references.md) and [significance.md](significance.md)).

---

## 4. Reproducing the checks

```sh
python questions/006/experiments.py --verify-only
lean -DwarningAsError=true questions/006/Question.lean
```
