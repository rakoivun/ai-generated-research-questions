# Literature & Provenance Log · Question 004

## Closest verified prior work

1. **Ramos, J. P. (2026).** *Phase retrieval for Schrödinger evolutions.* Preprint, arXiv:2609.30511 [math.AP].  
   *Relevance:* Establishes 1D dynamical phase retrieval for Schrödinger evolutions from *spatially resolved* modulus squared $|\psi(x, t)|^2$ on $\mathbb{R}$ (recovering and extending Jaming's free-Schrödinger uniqueness results), while proving failure in dimensions $d \ge 2$. Question 004 removes spatial registration $x$, retaining only unmarked noisy draws $|\psi(X, t)|^2 + \eta$ ($X \sim \mathrm{Unif}(S^1)$) and momentum moduli $|a_n|^2$, and asks only for the integer topological change $\Delta W = |W(t_1) - W(t_0)|$.

2. **Allain, M., Aslan, S., Coene, W., Dirksen, S., et al. (2025).** *Phasebook: A Survey of Selected Open Problems in Phase Retrieval.* Sampling Theory, Signal Processing, and Data Analysis, 23, 23 (arXiv:2505.15351).  
   DOI: https://doi.org/10.1007/s43670-025-00117-0  
   *Relevance:* Surveys open mathematical and statistical sample-complexity problems in phase retrieval under structural priors and measurement noise.

3. **Perry, A., Weed, J., Bandeira, A. S., Rigollet, P., & Singer, A. (2019).** *The sample complexity of multi-reference alignment.* SIAM Journal on Mathematics of Data Science, 1(3), 497–517 (arXiv:1707.00943).  
   DOI: https://doi.org/10.1137/18M1214317  
   *Relevance:* Establishes that under symmetry/registration loss and additive Gaussian noise $\mathcal{N}(0, \sigma^2)$, low-SNR sample complexity scales as $\Theta(\sigma^{2 d^*})$, where $d^*$ is the lowest moment order distinguishing two orbits (see also Bendory et al. on sparse MRA and Sidon-like supports). Combined with $B_h$-set moment blindness ($d^* = \Omega(\log N)$), this points toward a $\sigma^{\Omega(\log N)}$ high-noise barrier while leaving open both fixed-$\sigma$ complexity in $N$ and noiseless topological identifiability ($d^* < \infty$).

4. **Bose, R. C., & Chowla, S. (1962).** *Theorems in the additive theory of numbers.* Commentarii Mathematici Helvetici, 37, 141–147.  
   DOI: https://doi.org/10.1007/BF02566968  
   *Relevance:* Establishes constructions and bounds for generalized Sidon sets ($B_h$-sets), which underpin the exact low-moment phase-blindness mechanism ($M_1(t), \dots, M_h(t)$ independent of all mode phases up to $h = \Theta(\log N)$) verified in [Question.lean](Question.lean) and [experiments.py](experiments.py).

5. **Aidelsburger, M., Ville, J. L., Saint-Jalm, R., et al. / Polo, J. et al. (2022).** *Coherent phase slips in coupled matter-wave circuits.* Physical Review Research, 4, L022038; and *Quantum phase slips in condensed matter and quantum gases* (PMC5665781).  
   DOI: https://doi.org/10.1103/PhysRevResearch.4.L022038  
   *Relevance:* Physical motivation for observing integer winding transitions (phase slips) in annular / ring quantum systems.

## Originality & open-status disclosure

- **Origin:** Formulated in a human–AI research design exploration (*Hidden quantum topological transitions* $\to$ *Computational limits of quantum topological observability*), then stress-tested via multi-mode nonlinear optimization and $B_h$-set Fourier analysis during packaging.
- **Novelty status:** `Unconfirmed`. Neither exact all-moment identifiability ($C < \infty$) for general $N$ nor polynomial vs. superpolynomial noisy sample complexity $C(N, \delta, \sigma, \varepsilon)$ has been confirmed as resolved in the phase-retrieval or quantum-tomography literature.
