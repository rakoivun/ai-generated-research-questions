# Question 004 · Computational limits of quantum topological observability

> Can net changes in the topological winding number of a circular quantum wavefunction be reconstructed with $\operatorname{poly}(N, \delta^{-1}, 1+\sigma, \log(1/\varepsilon))$ sample (and computational) complexity from noisy, spatially unresolved density measurements and momentum probabilities—without reconstructing the quantum state itself?

**Status:** `open-status-unconfirmed` · `evidence-supported` (AI-generated research candidate sharpened with analytic symmetry checks, $B_h$-set lower-bound experiments, and a Lean 4.12 algebraic formalization; novelty and open status unconfirmed).

---

## 1. Precise mathematical question

Consider a normalized $(2N + 1)$-mode free Schrödinger wavefunction on the circle $S^1 = \mathbb{R} / 2\pi\mathbb{Z}$:
$$
i\frac{\partial \psi}{\partial t} = -\frac{\partial^2 \psi}{\partial x^2}, \qquad
\psi(x, t) = \sum_{n = -N}^{N} a_n e^{i(n x - n^2 t)}, \qquad
\sum_{n = -N}^{N} |a_n|^2 = 1.
$$
Whenever $\min_{x \in S^1} |\psi(x, t)| > 0$, the topological winding number is the integer
$$
W(t) = \frac{1}{2\pi i} \int_0^{2\pi} \frac{\partial_x \psi(x, t)}{\psi(x, t)}\,dx \in \mathbb{Z}.
$$

### Measurement oracle
Given two target times $t_0, t_1 \in \mathbb{R}$ satisfying the phase-slip separation margin $\min_{x \in S^1} |\psi(x, t_j)| \ge \delta > 0$ ($j \in \{0, 1\}$), an algorithm may adaptively query two phase-blind measurement channels:
1. **Spatially unresolved noisy density samples:** at any chosen time $t \in \mathbb{R}$, draw $Y = |\psi(X, t)|^2 + \eta$, where $X \sim \mathrm{Unif}([0, 2\pi))$ is **unrecorded** and $\eta \sim \mathcal{N}(0, \sigma^2)$ is independent Gaussian noise.
2. **Momentum samples:** draw Fourier mode $n \in \{-N, \dots, N\}$ with probability $|a_n|^2$.

### Target quantity and complexity question
Define the net topological winding change $\Delta W = |W(t_1) - W(t_0)|$ (which is invariant under global phase, spatial translation, spatial reflection $x \mapsto -x$, and symmetric time reversal). Let $C(N, \delta, \sigma, \varepsilon)$ denote the minimax worst-case number of oracle queries required to output $\Delta W$ with probability at least $1 - \varepsilon$.

1. **Sample-complexity question:** Does there exist a reconstruction estimator achieving
   $$
   C(N, \delta, \sigma, \varepsilon) \le \operatorname{poly}\!\left(N, \delta^{-1}, 1 + \sigma, \log(1/\varepsilon)\right),
   $$
   or is $C(N, \delta, \sigma, \varepsilon)$ fundamentally **superpolynomial** in $N$ (or even **infinite**, i.e., information-theoretically unidentifiable even at $\sigma = 0$)?
2. **Computational-complexity companion:** Whenever $C < \infty$, can $\Delta W$ also be computed in $\operatorname{poly}(N, \delta^{-1}, 1+\sigma, \log(1/\varepsilon))$ time?

[Question.lean](Question.lean) formalizes both the exact all-moment identifiability gate (`Q004.exactTopologicalIdentifiability : Prop`, governing $C < \infty$) and the logarithmic moment-order sufficiency barrier (`Q004.logarithmicMomentSufficiency : Prop`, governing polynomial noisy sample complexity) in Lean 4 without `sorry` or axioms.

---

## 2. Empirical motivation: $B_h$-set low-moment blindness vs. full-moment rigidity

At any time $t$, the distribution of the noiseless unmarked density $Z_t = |\psi(X, t)|^2$ ($X \sim \mathrm{Unif}(S^1)$) is determined by its spatial density moments $M_k(t) = \mathbb{E}[Z_t^k] = \frac{1}{2\pi}\int_0^{2\pi} |\psi(x, t)|^{2k}\,dx$.

1. **Exact low-moment blindness on generalized Sidon ($B_h$) mode sets:**  
   If $\psi$ is supported on a **$B_h$-set** $S \subset [-N, N]$ (meaning all $h$-element multisets from $S$ have distinct sums), then in every integral $M_k(t)$ of order $1 \le k \le h$, the spatial Parseval constraint $n_1 + \dots + n_k = m_1 + \dots + m_k$ forces $\{n_1, \dots, n_k\} = \{m_1, \dots, m_k\}$ as multisets—canceling **all** quantum phases $\arg(a_n)$ and **all** time frequencies $\sum n_j^2 - \sum m_j^2$ identically!  
   In [experiments.py](experiments.py) ([results.json](results.json)), on the 4-mode $B_3$ set $S = \{-6, -5, -2, 7\}$ ($N = 7$, $\delta \approx 0.0464$), two normalized states with $|a_n|^2 = 1/4$ undergo **$\Delta W_A = 0$ vs. $\Delta W_B = 2$** between $t_0 = 0.1105$ and $t_1 = 0.3315$ while having **$M_1(t), M_2(t), M_3(t)$ identical to machine precision at all $t \in \mathbb{R}$**:
   - Any classifier restricted to moments $k \le 3$ achieves **chance accuracy ($\approx 0.50$)** at every sample size, even at $\sigma = 0$.
   - Deconvolving $M_4(t)$ recovers the signal (`0.75` accuracy at $20{,}000$ noiseless samples, degrading to `0.62` at $\sigma = 1.0$ due to $\sigma^{2k}$ Gaussian variance inflation).
   - Since 4-element $B_h$-sets fit inside $[-N, N]$ up to order $h = \Theta(\log N)$, **no constant number of spatial moments $k = O(1)$ suffices** as $N \to \infty$.

2. **Full-moment dynamical rigidity at small $N$:**  
   Across deterministic nonlinear least-squares searches on dense and energy-degenerate modes ($\{-2, -1, 0, 1, 2\}$, where $(+n)^2 = (-n)^2$), matching $M_2(t), \dots, M_5(t)$ and $|a_n|^2$ simultaneously yielded **zero** distinct $\Delta W$ counterexamples—leaving open whether full identifiability holds for general $N$ or fails once Prouhet–Tarry–Escott resonances ($\sum_{j=1}^k n_j = \sum_{j=1}^k m_j$ and $\sum_{j=1}^k n_j^2 = \sum_{j=1}^k m_j^2$) accumulate.

---

## 3. Why this matters (relevance and limitations)

- **Observability of global topology vs. full state tomography:** Asks a clean structural question extending beyond quantum mechanics: *can a global integer topological invariant ($\Delta W$) of a dynamical system be exponentially easier—or harder—to extract than full phase retrieval of the underlying state?*
- **Bridging dynamical phase retrieval, periodic dispersive PDEs, and statistical deconvolution:** Connects 1D Schrödinger phase retrieval (Ramos, 2026, which uses *spatially resolved* $|\psi(x, t)|^2$), periodic $L^{2k}(S^1)$ Strichartz resonances, and minimax moment deconvolution under Gaussian noise.
- **Experimental motivation in matter-wave rings:** Models non-interferometric detection of coherent phase slips in ultracold ring condensates when spatial imaging lacks phase reference or spatial registration.
- **Limitations:** Idealizes the dynamics as a non-interacting 1D free particle on a ring with i.i.d. additive Gaussian readout noise; interacting Bose–Einstein condensates (Gross–Pitaevskii nonlinearity) alter dispersion and may either aid or obstruct identifiability. See [significance.md](significance.md) and [references.md](references.md).

---

## 4. Reproducing the checks

```sh
python questions/004/experiments.py --verify-only
lean -DwarningAsError=true questions/004/Question.lean
```
