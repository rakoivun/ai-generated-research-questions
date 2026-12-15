# Literature & Provenance Log · Question 006

## Closest verified prior work

1. **Pollard, J. M. (1975).** *A Monte Carlo method for factorization.* BIT Numerical Mathematics, 15(3), 331–334 (and **Bach, E., 1991**, *Toward a theory of Pollard's rho method*, Information and Computation, 90(2), 139–155).  
   DOI: https://doi.org/10.1007/BF01933667  
   *Relevance:* Introduces the classic heuristic that iterating a quadratic polynomial $x^2 + c \bmod p$ mimics a uniform random mapping with $\Theta(\sqrt{p})$ cycle/tail collision length ($\sqrt{\pi p / 2}$). After 50 years, even proving $|\operatorname{Per}(x^2 + 1, \mathbb{F}_p)| = O(p^{1-\varepsilon})$ or $\Omega(p^\varepsilon)$ unconditionally across primes remains open; Bach (1991) could analyze only the first $O(\log p)$ steps.

2. **Flajolet, P., & Odlyzko, A. M. (1990).** *Random mapping statistics.* EUROCRYPT ’89, LNCS 434, 329–354 (and **Harris, B., 1960**, *Probability distributions related to random mappings*, Ann. Math. Statist. 31(4), 1045–1062).  
   DOI: https://doi.org/10.1007/3-540-46885-4_34  
   *Relevance:* Proves that in a uniform random mapping on $p$ vertices, $|\operatorname{Per}|/\sqrt{p}$ converges to the standard Rayleigh law $u e^{-u^2/2}$ with mean $\sqrt{\pi/2} \approx 1.25331$ and even moments $2^k k!$ ($2, 8, 48, \dots$).

3. **Arney, J., & Bender, E. A. (1982).** *Random mappings with constraints on coalescence and number of origins.* Pacific Journal of Mathematics, 103(2), 269–294.  
   DOI: https://doi.org/10.2140/pjm.1982.103.269  
   *Relevance:* Proves that for *uniformly random* mappings constrained to a fixed in-degree distribution $D$ with coalescence variance $\sigma^2 = \mathbb{E}[D(D - 1)]$, the rescaled periodic-set size $|\operatorname{Per}|/\sqrt{p}$ scales by $1/\sigma$: mean $\sqrt{\pi / (2\sigma^2)}$ and second moment $2 / \sigma^2$. Does **not** address deterministic polynomials over $\mathbb{F}_p$, where multi-step algebraic dependencies can completely override 1-step in-degree variance (as happens for proper iterates $g^2(x) = (x^2+1)^2 + 1$, which have $\sigma^2_{\text{1-step}} = 2$ yet $\operatorname{Per}(g^2) = \operatorname{Per}(g)$ with scale $\sigma_{\text{eff}}^2 = 1$).

4. **Flynn, R., & Garton, D. (2014).** *Graph components and dynamics over finite fields.* International Journal of Number Theory, 10(3), 779–792 (arXiv:1112.1904).  
   DOI: https://doi.org/10.1142/S1793042113501224  
   *Relevance:* Averages periodic-point counts over *all* degree-$d$ polynomials in $\mathbb{F}_q[x]$ when $d \ge \sqrt{q}$, matching random-mapping expectations in the high-degree ensemble limit, whereas Question 006 fixes a single low-degree integer polynomial $f \in \mathbb{Z}[x]$ and varies the prime $p \to \infty$.

5. **Mans, B., Sha, M., Shparlinski, I. E., & Sutantyo, D. (2019).** *On functional graphs of quadratic polynomials.* Experimental Mathematics, 28(3), 292–300 (arXiv:1706.04734; see also **Konyagin, Luca, Mans, Mathieson, Sha, & Shparlinski, 2016**, *J. Combin. Theory Ser. B*, 116, 87–122).  
   DOI: https://doi.org/10.1080/10586458.2017.1391726  
   *Relevance:* Numerically compares cycle and component statistics of quadratic polynomials $x^2 + a \bmod p$ (where $\sigma^2 = 1$ always) against uniform random mappings.

6. **Juul, J., Kurlberg, P., Madhu, K., & Tucker, T. J. (2016).** *Wreath products and proportions of periodic points.* International Mathematics Research Notices, 2016(13), 3944–3969.  
   DOI: https://doi.org/10.1093/imrn/rnv273  
   *Relevance:* Proves $\liminf |\operatorname{Per}(f, \mathbb{F}_p)| / p = 0$ via arboreal wreath-product Galois groups, highlighting how far current proofs remain from establishing the $\Theta(\sqrt{p})$ scaling regime.

## Provenance & novelty disclosure

- **Origin:** Split from [Question 005](../005/README.md) during follow-up analysis of where modular wrap-around "pseudo-randomness" ($\approx 1.2533\sqrt{p}$) holds versus breaks for deterministic polynomials.
- **Novelty disclosure:** For indecomposable quadratics ($x^2 + c$, $\sigma^2 = 1$), the $\sqrt{\pi p / 2}$ periodic/collision heuristic is classic open folklore (Pollard, 1975). What makes Question 006 sharper than restating quadratic folklore is unifying indecomposable polynomials ($\sigma^2 = 1$) with **decomposable non-iterate polynomials** ($c_4(x) = (x^2+1)^2 + 2$ with $\sigma^2 = 2$, $c_8(x)$ with $\sigma^2 = 3$) via the Burnside monodromy-rank formula $\sigma^2(f) = \operatorname{rank}(\mathrm{Gal}(f(x)-t/\mathbb{Q}(t))) - 1$, while isolating the **proper-iterate exception** ($f \sim g^k$, $k \ge 2$) where 1-step Arney–Bender heuristics fail. Whether this explicit monodromy-rank Rayleigh law has been stated in this general form in arithmetic dynamics is unconfirmed.
