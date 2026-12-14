# Question 005 · Bounded-attractor collapse primes in polynomial dynamics over $\mathbb{F}_p$

> Does the sparse non-exceptional polynomial $f(x) = x^3 + x^2 + x + 1 \bmod p$ admit **infinitely many primes $p$** with a uniformly bounded periodic attractor $|\operatorname{Per}(f, \mathbb{F}_p)| \le C$ (or even a single global fixed-point attractor $|\operatorname{Per}(f, \mathbb{F}_p)| = 1$), or does $|\operatorname{Per}(f, \mathbb{F}_p)| \to \infty$ as $p \to \infty$?

**Status:** `open-status-unconfirmed` · `evidence-supported` (originated from `Q#8` in a local `Qwen3-32B` discovery batch on `polynomials_finite_fields`, sharpened via an exact functional-graph sweep across $6{,}056$ primes $p \le 60{,}000$; formalized in Lean 4.12.0; no proof supplied; novelty and open status unconfirmed).

---

## 1. Precise mathematical question

Let $f(x) = x^3 + x^2 + x + 1 = (x + 1)(x^2 + 1) \in \mathbb{Z}[x]$ (a non-monomial, non-Chebyshev, non-post-critically-finite cubic polynomial). For each prime $p$, let $f_p : \mathbb{F}_p \to \mathbb{F}_p$ denote reduction modulo $p$, and define its set of periodic points (attractor cycles):
$$
\operatorname{Per}(f, \mathbb{F}_p) = \left\{ x \in \mathbb{F}_p : \exists k \ge 1,\; f_p^k(x) = x \right\} = \operatorname{Im}\!\left(f_p^p\right).
$$

1. **Bounded-attractor question (`Q005.question : Prop`):** Does there exist a constant $C \ge 1$ such that $|\operatorname{Per}(f, \mathbb{F}_p)| \le C$ holds for **infinitely many primes $p$**—or does $\lim_{p \to \infty} |\operatorname{Per}(f, \mathbb{F}_p)| = \infty$?
2. **Total-collapse refinement (`Q005.infinitelyManyTotalCollapsePrimes : Prop`):** In particular, does $|\operatorname{Per}(f, \mathbb{F}_p)| = 1$ (every element of $\mathbb{F}_p$ eventually draining into a single fixed point, forming one spanning preperiodic tree) occur for infinitely many primes $p$?

[Question.lean](Question.lean) formalizes both propositions in Lean 4 without `sorry`, `axiom`, or proof claims.

---

## 2. Discovery provenance and empirical tension

During the 24-iteration non-Boolean `Qwen3-32B` discovery batch (`Q#8`), the agent investigated cycle lengths of $f(x) = x^3 + x^2 + x + 1 \bmod p$ and asked whether cycle lengths grow at least logarithmically across primes. Extending the exact functional-graph peeling sweep across all $6{,}056$ odd primes $p \le 60{,}000$ in [experiments.py](experiments.py) ([results.json](results.json)) exposed a striking dichotomy between **bulk random-mapping scaling** and **sparse total-collapse primes**:

### Bulk agreement with Flajolet–Odlyzko random-mapping theory
In a uniform random mapping on $p$ elements, the expected number of periodic points is asymptotically $\sqrt{\frac{\pi}{2}\,p} \approx 1.25331\sqrt{p}$ (Flajolet & Odlyzko, 1990). Across odd primes $p \le 60{,}000$, $f_p$ matches this constant to three decimal places:

| Prime cutoff $X$ | Odd primes $\le X$ | Mean $|\operatorname{Per}(f,\mathbb{F}_p)| / \sqrt{p}$ | Mean $L_{\max}(p) / \sqrt{p}$ | Mertens sum $\sum_{3 \le p \le X} \frac{1}{p}$ | Observed $|\operatorname{Per}| = 1$ primes |
| ---: | ---: | ---: | ---: | ---: | ---: |
| $1{,}000$ | $167$ | $1.23370$ | $0.81800$ | $1.6820$ | $2$ ($p = 3, 61$) |
| $10{,}000$ | $1{,}228$ | $1.26430$ | $0.79092$ | $1.9999$ | $3$ ($p = 3, 61, 1301$) |
| $20{,}000$ | $2{,}261$ | $1.25120$ | $0.78885$ | $2.0837$ | $3$ ($p = 3, 61, 1301$) |
| $60{,}000$ | $6{,}056$ | **$1.25250$** | **$0.78484$** | **$2.2016$** | **$3$ ($p = 3, 61, 1301$)** |

### Sparse total-collapse and bounded-cycle primes (Mertens divergence)
In a uniform random mapping $g : [p] \to [p]$, Cayley's tree formula gives $p^{p-1}$ single-fixed-point spanning trees out of $p^p$ maps—probability **$\frac{1}{p}$** (and probability $\asymp \frac{C}{p}$ for $|\operatorname{Per}| \le C$). Because Mertens' harmonic prime sum **diverges**:
$$
\sum_{p \le X} \frac{1}{p} = \ln \ln X + O(1) \longrightarrow \infty,
$$
the random-mapping heuristic predicts **infinitely many** total-collapse primes ($\sim \ln \ln X$ below $X$, predicting $\approx 2.2$ odd primes up to $60{,}000$, matching the $3$ observed instances $p \in \{3, 61, 1301\}$ where all $1{,}301$ elements of $\mathbb{F}_{1301}$ drain into a single fixed point at tree depth $91$!), alongside bounded-cycle primes such as $p = 17{,}959$ ($|\operatorname{Per}| = 4$, two $2$-cycles, tree depth $312$) and $p = 33{,}073$ ($|\operatorname{Per}| = 7$, cycles $[2,2,2,1]$, tree depth $396$).

---

## 3. Why this matters (relevance and limitations)

- **Obstruction to uniform cycle-length lower bounds in arithmetic dynamics:** Silverman (2008) and Ostafe–Shparlinski (2018) proved lower bounds on *total orbit lengths* (tail $+$ cycle) modulo $p$ and $(\log p)^{1-\varepsilon}$ lower bounds for *density-$1$* primes. Question 005 isolates why **unconditional cycle-length lower bounds over all primes** fail if the random-mapping model extends to the $1/p$ lower tail: at collapse primes, canonical-height orbit growth is absorbed entirely into deep preperiodic trees (depth $91$ at $p=1301$, depth $396$ at $p=33073$) while the periodic attractor shrinks to $O(1)$ states.
- **Beyond fixed-degree arboreal Chebotarev theory:** Iterated Galois groups and Chebotarev's density theorem (Juul et al., 2016) control roots of $f^k(x) - x$ for any *fixed* $k$, showing $\liminf_{p\to\infty} |\operatorname{Per}(f, \mathbb{F}_p)| / p = 0$. Simultaneously excluding all periods $2 \le k \le p$ involves degree-$3^k$ dynatomic polynomials whose degrees grow exponentially with $p$, placing Question 005 beyond standard sieve and Chebotarev methods (analogous in difficulty to Wieferich-prime or Artin-type sparse-prime problems).
- **Cryptographic & pseudorandom-walk consequence:** In Pollard-$\rho$ and polynomial PRNG iterations, a bounded-attractor prime yields normal $O(\sqrt{p})$ collision times inside the giant preperiodic tree, yet collapses the recurrent state space entropy of $f^t$ to $O(1)$ bits.
- **Limitations:** Restricted here to a concrete cubic polynomial $f(x) = x^3 + x^2 + x + 1$ for falsifiability; because $\ln \ln X$ grows extraordinarily slowly, numerical sweeps up to $10^5$ cannot distinguish true $\ln \ln X$ divergence from eventual cutoff. See [significance.md](significance.md) and [references.md](references.md).

---

## 4. Reproducing the checks

```sh
python questions/005/experiments.py --max-p 20000 --verify-only
lean -DwarningAsError=true questions/005/Question.lean
```
