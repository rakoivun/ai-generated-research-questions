# Literature & Provenance Log · Question 005

## Closest verified prior work

1. **Silverman, J. H. (2008).** *Variation of periods modulo $p$ in arithmetic dynamics.* New York Journal of Mathematics, 14, 601–616.  
   *Relevance:* Establishes $C \log \log p$ unconditional lower bounds on *total orbit size* (preperiodic tail $+$ cycle) of non-preperiodic rational points reduced modulo $p$, and $(\log p)^{1-\varepsilon}$ lower bounds on *density-$1$* sets of primes. Does not rule out sparse ($\text{density } 0$, count $\sim \ln \ln X$) primes where the cycle itself has length $1$ and all orbit length sits in the preperiodic tail.

2. **Juul, J., Kurlberg, P., Madhu, K., & Tucker, T. J. (2016).** *Wreath products and proportions of periodic points.* International Mathematics Research Notices, 2016(13), 3944–3969.  
   DOI: https://doi.org/10.1093/imrn/rnv273  
   *Relevance:* Uses arboreal Galois representations and Chebotarev's density theorem to prove $\liminf_{p \to \infty} |\operatorname{Per}(f, \mathbb{F}_p)| / p = 0$ for generic polynomials. Controlling the *absolute* count $|\operatorname{Per}(f, \mathbb{F}_p)| \le C$ (rather than the ratio $/p$) requires ruling out periodic points of arbitrarily high periods $k \le p$ simultaneously, beyond finite-level arboreal Chebotarev control.

3. **Chang, M.-C., D'Andrea, C., Ostafe, A., Shparlinski, I. E., & Sombra, M. (2018).** *Orbits of polynomial dynamical systems modulo primes.* Proceedings of the American Mathematical Society, 146(5), 2015–2025 (arXiv:1603.05741).  
   DOI: https://doi.org/10.1090/proc/13908  
   *Relevance:* Refines lower bounds on orbit lengths modulo primes in polynomial families; highlights the wide gap between $\log \log p$ provable orbit bounds and $\sqrt{p}$ random-mapping heuristics.

4. **Flajolet, P., & Odlyzko, A. M. (1990).** *Random mapping statistics.* EUROCRYPT ’89, LNCS 434, 329–354.  
   DOI: https://doi.org/10.1007/3-540-46885-4_34  
   *Relevance:* Supplies both the asymptotic bulk periodic-point constant $\sqrt{\pi / 2} \approx 1.25331$ and the exact $p^{p-1}/p^p = 1/p$ single-fixed-point spanning-tree probability whose sum over primes diverges as $\ln \ln X$ by Mertens' theorem.

5. **Benedetto, R., Ingram, P., Jones, R., Manes, M., Silverman, J. H., & Tucker, T. J. (2019).** *Current trends and open problems in arithmetic dynamics.* Bulletin of the American Mathematical Society, 56(4), 611–685.  
   DOI: https://doi.org/10.1090/bull/1665  
   *Relevance:* Surveys open problems comparing random-mapping heuristics over $\mathbb{F}_p$ against algebraic and Galois constraints.

## Discovery & screening provenance

- **Autonomous seed (`Qwen3-32B` on RTX 4090):** Candidate `Q#8` in the 24-iteration non-Boolean discovery batch proposed testing cycle-length growth of $f(x) = x^3 + x^2 + x + 1 \bmod p$.
- **Computational sharpening:** Running the exact tree-peeling sweep through $p \le 60{,}000$ uncovered the total-collapse primes $p \in \{3, 61, 1301\}$ ($|\operatorname{Per}(f, \mathbb{F}_p)| = 1$) alongside four-digit bulk agreement with $\sqrt{\pi p / 2}$, reframing the naive universal lower-bound guess into the sharp Mertens lower-tail question.
- **Novelty status:** `Unconfirmed`. Random-mapping heuristics for periodic points over $\mathbb{F}_p$ are widely discussed in arithmetic dynamics (e.g., Kurlberg et al.), though whether the $\sum_p 1/p = \infty$ total-collapse conjecture has been explicitly posed or obstructed for $f(x) = x^3 + x^2 + x + 1$ is unverified.
