# Literature & Provenance Log · Question 006

## Closest verified prior work

1. **Pollard, J. M. (1975).** *A Monte Carlo method for factorization.* BIT Numerical Mathematics, 15(3), 331–334 (and **Bach, E., 1991**, *Toward a theory of Pollard's rho method*, Information and Computation, 90(2), 139–155).  
   DOI: https://doi.org/10.1007/BF01933667  
   *Relevance:* Origin of the $\sqrt{\pi p / 2}$ ($\kappa = 2$) heuristic for quadratic maps $x^2 + c \bmod p$. Rigorous bounds remain stuck far from $\Theta(\sqrt{p})$.

2. **Fried, M. (1970).** *On a conjecture of Schur.* Michigan Mathematical Journal, 17(1), 41–55.  
   DOI: https://doi.org/10.1307/mmj/1029000374  
   *Relevance:* Proves Schur's 1923 conjecture characterizing integer polynomials that are bijections modulo infinitely many primes as compositions of linear, monomial, and Dickson polynomials—justifying the exact `IsNonExceptional` exclusion in [Question.lean](Question.lean).

3. **Flajolet, P., & Odlyzko, A. M. (1990).** *Random mapping statistics.* EUROCRYPT ’89, LNCS 434, 329–354; and **Arney, J., & Bender, E. A. (1982)**, *Random mappings with constraints on coalescence and number of origins*, Pacific Journal of Mathematics, 103(2), 269–294.  
   DOI: https://doi.org/10.2140/pjm.1982.103.269  
   *Relevance:* Establish the $\mathrm{Rayleigh}(1/\sigma)$ periodic-set distribution ($\mathbb{E}[\lvert\operatorname{Per}\rvert^2 / p] \to 2 / \sigma^2$) for memoryless constrained random mappings, explaining why non-iterate $r$-chains drop to $\kappa = 2/r$ while failing to capture multi-step polynomial phenomena such as proper iterates ($\kappa = 2$) and dynamical symmetries ($\kappa = 4$).

4. **Flynn, R., & Garton, D. (2014).** *Graph components and dynamics over finite fields.* International Journal of Number Theory, 10(3), 779–792; and **Mans, B., Sha, M., Shparlinski, I. E., & Sutantyo, D. (2019)**, *On functional graphs of quadratic polynomials*, Experimental Mathematics, 28(3), 292–300.  
   DOI: https://doi.org/10.1080/10586458.2017.1391726  
   *Relevance:* Study ensemble averages ($d \ge \sqrt{q}$) and quadratic functional-graph statistics over $\mathbb{F}_p$.

5. **Ritt, J. F. (1922).** *Prime and composite polynomials.* Transactions of the American Mathematical Society, 23(1), 51–66 (and **Pakovich, F., 2018**, *Semiconjugate rational functions: a dynamical approach*).  
   DOI: https://doi.org/10.1090/S0002-9947-1922-1501189-9  
   *Relevance:* Classifies polynomial decompositions $f = h \circ g$ and polynomial semiconjugacies $h \circ f = \widetilde{g} \circ h$ (such as $x^6 + 2x^2$ via $h(x) = x^2$), which govern the rational jumps in $\kappa(f)$ observed in Section 2.

6. **Juul, J., Kurlberg, P., Madhu, K., & Tucker, T. J. (2016).** *Wreath products and proportions of periodic points.* International Mathematics Research Notices, 2016(13), 3944–3969.  
   DOI: https://doi.org/10.1093/imrn/rnv273  
   *Relevance:* Proves $\liminf \lvert\operatorname{Per}(f, \mathbb{F}_p)\rvert / p = 0$ via arboreal Galois theory.

## Provenance & novelty disclosure

- **Origin:** Split from [Question 005](../005/README.md) and generalized from specific test polynomials to a universal question over `∀ f ∈ ℤ[x]` after stress-testing uncovered symmetry multiplication ($x^3 + 2x \to \kappa = 4$, $x^4 + 2x \to \kappa = 4$) and semiconjugacy shifts ($x^6 + 2x^2 \to \kappa = 3/4$).
- **Novelty disclosure:** The $\kappa = 2$ heuristic for quadratics $x^2 + c$ is famous folklore (Pollard, 1975). Formulating degree-independent universality across all asymmetric indecomposable polynomials alongside the rationality conjecture $\kappa(f) \in \mathbb{Q}_{>0}$ across all non-exceptional $f \in \mathbb{Z}[x]$ unifies chaining, dynamical automorphisms, and Ritt semiconjugacies; originality of this full classification question is unconfirmed.
