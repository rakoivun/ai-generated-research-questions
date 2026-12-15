# Literature & Provenance Log · Question 005

## Closest verified prior work

1. **Zhuk, I. M. (2026).** *Total-Collapse Primes of Polynomial Maps over $\text{GF}(p)$: Eighteen Families and Two Related Sequences.* Zenodo Preprint (Oct/Nov 2026), DOI: https://doi.org/10.5281/zenodo.23856837 (companion to *Unital Collapse Primes in Arithmetic Dynamics: Total Backward-Orbit Collapse for $T(x) = (x^2 - 2)^2 \bmod p$, Galois Stratification, and Fermat-Totient Asymptotics*, DOI: https://doi.org/10.5281/zenodo.23420627; OEIS sequences [A401173](https://oeis.org/A401173), [A401959](https://oeis.org/A401959), [A402936](https://oeis.org/A402936), [A402938](https://oeis.org/A402938)).  
   *Relevance (**closest match**):* Explicitly coins and investigates *total-collapse primes* over $\mathbb{F}_p$—primes where every forward orbit enters a fixed periodic target set $A$—and poses **Question 5.2** (finiteness vs. infinitude of total-collapse prime sequences under the Cayley $1/p$ + Mertens $\sum_p 1/p \sim \log \log X$ heuristic vs. dynatomic algebraic structure).  
   *How Question 005 relates and differs:* All 18 families in Zhuk (2026) collapse onto a **fixed rational target set** $A \subset \mathbb{Z}$ (Chebyshev–Dickson squares $V_m(x)^2$, the odd cubic ladder $\mathcal{K}_n(u) \to \{-1, 0, 1\}$, and degree-$\ge 4$ Hilbert-class-field maps $(z + 2)P_D(z) + z \to \{-2\}$ engineered with an integer fixed point). By contrast, Question 005 studies a generic degree-3 polynomial $f(x) = x^3 + x^2 + x + 1$ with **no rational fixed point over $\mathbb{Q}$** ($\Phi_1(x) = f(x) - x = x^3 + x^2 + 1$ irreducible, $\operatorname{disc} = -31$, collapsing onto a *moving* Galois fixed point $x_*(p) \in \mathbb{F}_p$ when $\left(\frac{-31}{p}\right) = -1$), and also asks the **bounded-attractor question** $|\operatorname{Per}(f, \mathbb{F}_p)| \le C$ rather than only collapse into a prescribed target set $A$.

2. **Mans, B., Sha, M., Shparlinski, I. E., & Sutantyo, D. (2019).** *On functional graphs of quadratic polynomials.* Experimental Mathematics, 28(3), 292–300 (arXiv:1706.04734).  
   DOI: https://doi.org/10.1080/10586458.2017.1391726 (see also **Konyagin, Luca, Mans, Mathieson, Sha, & Shparlinski, 2016**, *Functional graphs of polynomials over finite fields*, J. Combin. Theory Ser. B, 116, 87–122).  
   *Relevance:* Studies *connected* (single-component / unicyclic) functional graphs of quadratic polynomials $x^2 + a$ over $\mathbb{F}_p$. Because $x^2 - x + a$ has either $2$ roots or $0$ roots for every unramified prime $p \nmid 2(1 - 4a)$, quadratics satisfy $|\operatorname{Per}(x^2 + a, \mathbb{F}_p)| \ge 2$ for all large $p$; degree $3$ is the sharp threshold where single-fixed-point total collapse $|\operatorname{Per}(f, \mathbb{F}_p)| = 1$ becomes possible across unramified primes.

3. **Flynn, R., & Garton, D. (2014).** *Graph components and dynamics over finite fields.* International Journal of Number Theory, 10(3), 779–792 (arXiv:1112.1904).  
   DOI: https://doi.org/10.1142/S1793042113501224  
   *Relevance:* Compares average component counts and periodic-point counts of degree-$d$ polynomials over $\mathbb{F}_q$ against Kruskal / Flajolet–Odlyzko random-mapping expectations.

4. **Vasiga, T., & Shallit, J. (2004).** *On the iteration of certain quadratic maps over $\text{GF}(p)$.* Discrete Mathematics, 277(1–3), 219–240.  
   DOI: https://doi.org/10.1016/j.disc.2003.05.004  
   *Relevance:* Gives exact algebraic characterizations of the functional graphs of $x^2$ and the Chebyshev map $x^2 - 2$ modulo $p$. Notably, for $g(x) = x^2 - 2$, cycles correspond to odd divisors of $p - 1$ and $p + 1$, forcing $|\operatorname{Per}(x^2 - 2, \mathbb{F}_p)| \to \infty$ because $p - 1$ and $p + 1$ cannot simultaneously be powers of $2$ for $p > 3$—illustrating how special algebraic structure can completely destroy bounded-attractor primes.

5. **Silverman, J. H. (2008).** *Variation of periods modulo $p$ in arithmetic dynamics.* New York Journal of Mathematics, 14, 601–616 (see also **Chang, D'Andrea, Ostafe, Shparlinski, & Sombra, 2018**, *Proc. Amer. Math. Soc.* 146(5), 2015–2025).  
   *Relevance:* Establishes $C \log \log p$ unconditional lower bounds on *total orbit size* (preperiodic tail $+$ cycle) modulo $p$, and $(\log p)^{1-\varepsilon}$ lower bounds on *density-$1$* primes, leaving open whether sparse ($\sim \ln \ln X$) primes can absorb the entire orbit growth into deep preperiodic trees while keeping $|\operatorname{Per}(f, \mathbb{F}_p)| \le C$.

6. **Juul, J., Kurlberg, P., Madhu, K., & Tucker, T. J. (2016).** *Wreath products and proportions of periodic points.* International Mathematics Research Notices, 2016(13), 3944–3969.  
   DOI: https://doi.org/10.1093/imrn/rnv273  
   *Relevance:* Uses arboreal Galois representations and Chebotarev's density theorem to prove $\liminf_{p \to \infty} |\operatorname{Per}(f, \mathbb{F}_p)| / p = 0$, while controlling the absolute count $|\operatorname{Per}(f, \mathbb{F}_p)| \le C$ requires excluding cycles of all lengths $k \le p$ simultaneously.

7. **Flajolet, P., & Odlyzko, A. M. (1990).** *Random mapping statistics.* EUROCRYPT ’89, LNCS 434, 329–354.  
   DOI: https://doi.org/10.1007/3-540-46885-4_34  
   *Relevance:* Supplies both the asymptotic bulk periodic-point constant $\sqrt{\pi / 2} \approx 1.25331$ and the $p^{p-1}/p^p = 1/p$ single-fixed-point spanning-tree probability.

## Discovery & screening provenance

- **Autonomous seed (`Qwen3-32B` on RTX 4090):** Candidate `Q#8` in the 24-iteration non-Boolean discovery batch proposed testing cycle-length growth of $f(x) = x^3 + x^2 + x + 1 \bmod p$.
- **Computational sharpening ($p \le 10^8$):** The initial Python peeling sweep ($p \le 60{,}000$) uncovered $p \in \{3, 61, 1301\}$; extending via the two-stage exact Brent + full-field C++ verifier ([collapse_scan.cpp](collapse_scan.cpp)) across all $5{,}761{,}454$ odd primes $p \le 10^8$ uncovered a fourth total-collapse prime **$p = 5{,}910{,}607$** (moving fixed point $x_* = 2{,}367{,}793$, tree depth $5{,}439$).
- **Novelty & prior-art status:** The general phenomenon and heuristic ($\sum_p 1/p \sim \ln \ln X$ infinitude of total-collapse primes) were **independently formulated in prior literature** by Zhuk (2026, Question 5.2) for 18 fixed-target families; Question 005 extends this open question to moving-fixed-point irreducible-$\Phi_1$ cubics ($f(x) = x^3 + x^2 + x + 1$) and uniformly bounded periodic attractors $|\operatorname{Per}(f, \mathbb{F}_p)| \le C$.
