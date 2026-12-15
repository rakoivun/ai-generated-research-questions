# Question 005 · Bounded-attractor collapse primes in polynomial dynamics over $\mathbb{F}_p$

> Does the sparse non-exceptional cubic $f(x) = x^3 + x^2 + x + 1 \bmod p$ admit **infinitely many primes $p$** with a uniformly bounded periodic attractor $|\operatorname{Per}(f, \mathbb{F}_p)| \le C$ (or even a single global fixed-point attractor $|\operatorname{Per}(f, \mathbb{F}_p)| = 1$), or does $|\operatorname{Per}(f, \mathbb{F}_p)| \to \infty$ as $p \to \infty$?

**Status:** `open-problem-family` · `evidence-supported` (seeded by `Q#8` from a local `Qwen3-32B` discovery batch on `polynomials_finite_fields`; extended via an exact two-stage C++ scan across all $5{,}761{,}454$ odd primes $p \le 10^8$, uncovering four total-collapse primes $p \in \{3, 61, 1301, 5910607\}$; formalized in Lean 4.12.0 with no proof claims. Isolates the **extreme $O(1/p)$ lower tail**, while companion [Question 006](../006/README.md) isolates the **bulk $\Theta(\sqrt{p})$ Rayleigh scaling law**; closely parallels Question 5.2 of Zhuk, 2026 on fixed-target total-collapse primes—see Section 3 and [references.md](references.md)).

---

## 1. Precise mathematical question

Let $f(x) = x^3 + x^2 + x + 1 = (x + 1)(x^2 + 1) \in \mathbb{Z}[x]$ (a non-monomial, non-Chebyshev, non-post-critically-finite cubic with **no rational fixed point over $\mathbb{Q}$**). For each prime $p$, let $f_p : \mathbb{F}_p \to \mathbb{F}_p$ denote reduction modulo $p$, and define its set of periodic points (attractor cycles):
$$
\operatorname{Per}(f, \mathbb{F}_p) = \left\{ x \in \mathbb{F}_p : \exists k \ge 1,\; f_p^k(x) = x \right\} = \operatorname{Im}\!\left(f_p^p\right).
$$

1. **Bounded-attractor question (`Q005.question : Prop`):** Does there exist a constant $C \ge 1$ such that $|\operatorname{Per}(f, \mathbb{F}_p)| \le C$ holds for **infinitely many primes $p$**—or does $\lim_{p \to \infty} |\operatorname{Per}(f, \mathbb{F}_p)| = \infty$?
2. **Total-collapse refinement (`Q005.infinitelyManyTotalCollapsePrimes : Prop`):** In particular, does $|\operatorname{Per}(f, \mathbb{F}_p)| = 1$ (every element of $\mathbb{F}_p$ eventually draining into a single moving fixed point $x_*(p) \in \mathbb{F}_p$, forming one spanning preperiodic tree) occur for infinitely many primes $p$?

[Question.lean](Question.lean) formalizes both propositions in Lean 4 without `sorry`, `axiom`, or proof claims.

---

## 2. Empirical data up to $p = 10^8$ and algebraic constraints

### Bulk scaling vs. doubly-exponential collapse primes up to $10^8$

Combining the full functional-graph peeling sweep ([experiments.py](experiments.py), [results.json](results.json)) with the multi-threaded two-stage exact Brent + full-field C++ scanner ([collapse_scan.cpp](collapse_scan.cpp)) across all $5{,}761{,}454$ odd primes $p \le 100{,}000{,}000$ reveals both four-digit bulk agreement with Flajolet–Odlyzko's random-mapping constant $\sqrt{\pi/2} \approx 1.25331$ and **four exact total-collapse primes** following Mertens' doubly-logarithmic sum $\sum_{3 \le p \le X} \frac{1}{p} \sim \ln \ln X$:

| Prime cutoff $X$ | Odd primes $\le X$ | Mean $\lvert \operatorname{Per}(f,\mathbb{F}_p)\rvert / \sqrt{p}$ | Mertens sum $\sum_{3 \le p \le X} \frac{1}{p}$ | Certified $\lvert \operatorname{Per}(f,\mathbb{F}_p)\rvert = 1$ primes $\le X$ |
| ---: | ---: | ---: | ---: | :--- |
| $1{,}000$ | $167$ | $1.25439$ | $1.6981$ | $2$ ($p = 3, 61$) |
| $10{,}000$ | $1{,}228$ | $1.26464$ | $1.9831$ | $3$ ($p = 3, 61, 1301$) |
| $60{,}000$ | $6{,}056$ | $1.25250$ | $2.1601$ | $3$ ($p = 3, 61, 1301$) |
| $100{,}000$ | $9{,}591$ | $1.24489$ | $2.2053$ | $3$ ($p = 3, 61, 1301$) |
| $10{,}000{,}000$ | $664{,}578$ | — | $2.5396$ | **$4$ ($p = 3, 61, 1301, 5910607$)** |
| $100{,}000{,}000$ | $5{,}761{,}454$ | — | **$2.6750$** | **$4$ ($p = 3, 61, 1301, 5910607$)** |

| Collapse prime $p$ | Unique fixed point $x_*(p)$ | Spanning-tree depth | Leaf count ($f_p^{-1}(y) = \varnothing$) | Leaf fraction | $\left(\frac{-31}{p}\right)$ | $\left(\frac{\Delta_{\text{pre}}(x_*)}{p}\right)$ |
| ---: | ---: | ---: | ---: | ---: | :---: | :---: |
| $3$ | $1$ | $2$ | $1$ | $0.33333$ | $-1$ | $+1$ |
| $61$ | $33$ | $14$ | $20$ | $0.32787$ | $-1$ | $+1$ |
| $1{,}301$ | $84$ | $91$ | $434$ | $0.33359$ | $-1$ | $+1$ |
| **$5{,}910{,}607$** | **$2{,}367{,}793$** | **$5{,}439$** | **$1{,}970{,}202$** | **$0.33333$** | $-1$ | $+1$ |

### Why degree 3 and dynatomic Galois structure reshape the naive $1/p$ heuristic

A comparative scan across cubics and quadratics up to $p = 3 \times 10^7$ exposes sharp algebraic filters separating low-degree polynomials from uniform random mappings:

1. **Degree-2 impossibility barrier:** For *every* quadratic $q(x) = x^2 + c \in \mathbb{Z}[x]$ ($4c \ne 1$) and every unramified prime $p \nmid 2(1 - 4c)$, $q(x) - x = x^2 - x + c$ has either $2$ fixed points ($\left(\frac{1-4c}{p}\right) = +1$) or $0$ fixed points ($\left(\frac{1-4c}{p}\right) = -1$, forcing all cycles to have length $\ge 2$). Hence $|\operatorname{Per}(q, \mathbb{F}_p)| \ge 2$ for all large $p$ (e.g., for $q(x) = x^2 + 1$, minimal unicyclic $2$-cycle collapse occurs at $p \in \{11, 23, 29, 53, 491, 1439, 74687\}$ up to $3 \times 10^7$). Degree $d = 3$ is the **minimum degree** allowing $|\operatorname{Per}(f, \mathbb{F}_p)| = 1$ infinitely often.
2. **Stickelberger fixed-point filter ($1/2$ of primes excluded):** For $f(x) = x^3 + x^2 + x + 1$, fixed points solve $\Phi_1(x) = x^3 + x^2 + 1 = 0$ (irreducible over $\mathbb{Q}$, fundamental prime discriminant $\Delta_1 = -31$, Hilbert class field of $\mathbb{Q}(\sqrt{-31})$, $\mathrm{Gal} \cong S_3$). By Stickelberger's parity theorem, for $p \notin \{2, 31\}$:
   - $\left(\frac{-31}{p}\right) = +1$ ($1/2$ of primes) yields either $0$ fixed points ($1/3$ of primes) or $3$ fixed points ($1/6$ of primes)—**forbidding $|\operatorname{Per}| = 1$**;
   - $\left(\frac{-31}{p}\right) = -1$ ($1/2$ of primes) yields a **unique moving fixed point** $x_*(p) \in \mathbb{F}_p$.
3. **Depth-1 preimage-starvation filter (another $1/4$ of primes excluded):** Solving $f(x) = x_*(p)$ factors as $(x - x_*)\bigl(x^2 + (x_* + 1)x + (x_*^2 + x_* + 1)\bigr) = 0$ with quadratic discriminant $\Delta_{\text{pre}}(x_*) = -3x_*^2 - 2x_* - 3$ (norm $-67$). Whenever $\left(\frac{\Delta_{\text{pre}}(x_*)}{p}\right) = -1$ ($p > 3$), $x_*$ has **zero non-trivial preimages** ($f_p^{-1}(x_*) = \{x_*\}$, backward basin size $1 < p$), forbidding collapse on **$3/4$ of all primes** while guaranteeing $2$ non-trivial depth-$1$ branches on the surviving $1/4$. (By comparison, $f_2(x) = x^3 + x + 1$ has rational fixed point $x = -1$ with preimage discriminant $-7$ and exhibits only a *single* $|\operatorname{Per}| = 1$ prime $p = 23$ below $3 \times 10^7$, whereas $f_3(x) = x^3 - x + 1$ has $\{3, 7, 17, 107\}$ and $f_4(x) = x^3 + 2x + 1$ has $\{3, 13, 29, 73637\}$.)
4. **Arboreal Bateman–Horn / Chebotarev correction:** The period-$2$ dynatomic polynomial $\Phi_2(x) = (f^2(x) - x)/(f(x) - x)$ ($\deg 6$, $\operatorname{disc} = -43 \cdot 107^2$, Galois group $S_2 \wr S_3$ of order $48$, linearly disjoint from $\Phi_1$) has $29$ derangements out of $48$, giving exact joint $(1\text{ fixed point, }0\text{ two-cycles})$ prime density $\frac{1}{2} \cdot \frac{29}{48} = \frac{29}{96} \approx 0.30208$—a **$1.354\times$ enhancement** over the uniform random-mapping Poisson baseline $e^{-3/2} \approx 0.22313$.

---

## 3. Prior literature and why this matters (relevance and limitations)

- **Relation to known literature on total-collapse and unicyclic functional graphs:** The phenomenon of **total-collapse primes** over $\mathbb{F}_p$ (and the open finiteness-vs.-infinitude problem under Cayley's $1/p$ + Mertens' $\sum 1/p \sim \ln \ln X$ heuristic) was explicitly formulated by **Zhuk (2026, Question 5.2; OEIS A401173, A402936, A402938)** across 18 structured polynomial families collapsing into *fixed integer target sets* $A \subset \mathbb{Z}$, building on connected functional-graph studies for quadratics (**Mans, Sha, Shparlinski, & Sutantyo, 2019**; **Vasiga & Shallit, 2004**; **Flynn & Garton, 2014**). Question 005 tests whether this collapse phenomenon persists for **generic cubics without rational fixed points** (moving Galois target $x_*(p)$) and for **uniformly bounded periodic attractors** $|\operatorname{Per}(f, \mathbb{F}_p)| \le C$.
- **Obstruction to uniform all-prime cycle-length lower bounds:** Clarifies why unconditional $(\log p)^{1-\varepsilon}$ cycle-length lower bounds over *density-$1$* primes (Silverman, 2008; Chang et al., 2018) cannot extend unconditionally to *all* primes if the arboreal Mertens heuristic holds: at $p = 5{,}910{,}607$, canonical-height orbit growth is absorbed entirely into a preperiodic tree of depth $5{,}439$ while the recurrent cycle shrinks to $1$ point.
- **Beyond finite-level Chebotarev methods:** Controlling roots of $\Phi_k(x)$ simultaneously for all $2 \le k \le p$ involves dynatomic degrees $3^k$ growing exponentially with $p$, placing infinitude beyond current sieve and arboreal Chebotarev tools (Juul et al., 2016).
- **Limitations:** Restricted to $f(x) = x^3 + x^2 + x + 1$ for concrete falsifiability; because $\ln \ln X$ grows extraordinarily slowly ($\ln \ln 10^8 \approx 2.91$), computations up to $10^8$ cannot distinguish true $\ln \ln X$ divergence from eventual cutoff. See [significance.md](significance.md) and [references.md](references.md).

---

## 4. Reproducing the checks

```sh
python questions/005/experiments.py --max-p 20000 --verify-only
g++ -O3 -std=c++17 questions/005/collapse_scan.cpp -o collapse_scan -pthread
./collapse_scan --max-p 10000000 --verify
lean -DwarningAsError=true questions/005/Question.lean
```
