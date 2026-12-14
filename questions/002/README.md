# Question 002: A scaling limit for the image decay of a cyclic Boolean map

**Status:** Empirical conjecture; no proof or confirmed novelty.  
**Date:** 2026-12-14.  
**Provenance:** AI-generated research question, arising from computational exploration of nonlinear Boolean maps.

## Formal question

For even integers $n\ge4$, let $F_n:\mathbb F_2^n\to\mathbb F_2^n$ be the cyclic map

$$ (F_n(x))_i=x_i\oplus(x_{i+1}x_{i+2}), $$

with indices modulo $n$. Define

$$ S_n(t)=\frac{|\operatorname{Im}(F_n^t)|}{2^n},\qquad \epsilon_n=1-S_n(1). $$

Is $\epsilon_n>0$ for every even $n\ge4$, and for each fixed real $\tau\ge0$, is it true that

$$ \lim_{\substack{n\to\infty\\n\text{ even}}} S_n\left(\left\lfloor\frac{\tau}{\epsilon_n}\right\rfloor\right)=\frac{1}{1+\tau}? $$

The Lean formulation is in [Question.lean](Question.lean). It uses the epsilon definition of pointwise convergence along even integers and explicitly includes positivity of the normalization. The proposed curve solves $G'(\tau)=-G(\tau)^2$, $G(0)=1$. This resemblance to second-order kinetics is motivation only; no kinetic mechanism has been demonstrated.

## Experimental evidence

The half-life $T_n$ is the first integer $t$ for which $S_n(t)\le1/2$.

| Bits | States | Initial missing fraction | Half-life | Normalized half-life |
|---:|---:|---:|---:|---:|
| 24 | 16,777,216 | 0.00950909 | 120 | 1.14109 |
| 26 | 67,108,864 | 0.00683506 | 159 | 1.08677 |
| 28 | 268,435,456 | 0.00491283 | 220 | 1.08082 |
| 30 | 1,073,741,824 | 0.00353129 | 303 | 1.06998 |

| Normalized time | 26-bit fraction | 28-bit fraction | 30-bit fraction | Proposed curve |
|---:|---:|---:|---:|---:|
| 0.25 | 0.813260 | 0.813384 | 0.811546 | 0.800000 |
| 0.5 | 0.684325 | 0.685166 | 0.682307 | 0.666667 |
| 1 | 0.520270 | 0.519985 | 0.516467 | 0.500000 |
| 2 | 0.347771 | 0.349345 | 0.347361 | 0.333333 |
| 4 | 0.205895 | 0.210173 | 0.210252 | 0.200000 |
| 8 | 0.112903 | 0.118737 | 0.117779 | 0.111111 |

These six checkpoints at 30 bits differ from the conjectured curve by at most 0.016468 in absolute fraction (about 1.65 percentage points). This is not a convergence test or proof. Nearby curves could fit these finite observations, and subsequence effects may emerge at larger n.

## Reproduction

The C++ algorithm builds the indegree of every node in the functional graph, then synchronously removes zero-indegree vertices in rounds. After round t, the remaining nodes are exactly the image of the t-fold iterate. Eventually only cyclic nodes remain.

From this directory, using a C++17 compiler and Python 3:

```sh
g++ -O3 -std=c++17 boolean_decay.cpp -o boolean_decay
python verify.py ./boolean_decay
./boolean_decay 4 6 8 10 12 14 16 18 20 22 24 26 28 > reproduced.csv
# Optional, requires substantial RAM and runtime:
./boolean_decay 30 > reproduced_30.csv
```

`boolean_decay.cpp` is a hardened copy of `boolean_decay_original.cpp`, with exact rational checkpoint rounding, guards against zero initial loss and indegree overflow, and an even-dimension requirement. Both use a one-byte indegree per state plus a four-byte index per initial zero-indegree node (and vector allocation overhead). The 30-bit computation needs at least about 1 GiB for indegrees alone. The code supports even dimensions 4–30; larger dimensions require a wider index type and more memory.

Validation during packaging: the C++ implementation agreed with direct Python set iteration for n=4,6,8,10,12. A new exhaustive run for all even dimensions 4–28 exactly reproduced every archived n=24,26,28 record except execution time. The archived n=30 rows were preserved without a new 30-bit run; no final cycle count was recorded for that dimension.

### Data schema

Both CSV files contain tagged records with no header:

- `START,n,total_states,missing_after_one_step,epsilon`
- `CURVE,n,tau,integer_time,remaining_states,survival_fraction`
- `HALF,n,integer_time,remaining_states,times_epsilon`
- `END,n,last_removal_round,cyclic_states,cyclic_fraction,elapsed_seconds`

`results.csv` contains the original 24–30-bit results. `recheck_4_to_28.csv` contains the fresh verification run.

## Significance and limitations

A limiting law might explain when an almost-bijective deterministic local update yields irreversible macroscopic dynamics. More broadly, it could motivate questions about universality, the distribution of merger events and whether the initial image deficit is enough to predict long-term image decay. It has not been shown to provide a practical cryptographic benefit or a computational lower bound.

Related subject areas include elementary cellular automata (rule 120 in the coordinate convention above), finite functional graphs and shift-invariant Boolean maps. One relevant reference is J. K. Haugland and T. Omland, [Shift-invariant transformations and almost liftings](https://doi.org/10.1007/s12095-025-00848-w). The specific scaling conjecture has not been established as new or open by a comprehensive literature review.

## Requested feedback

Is this limiting law already known, false, or a worthwhile conjecture? Can the finite-size effects be characterized? Are there other local Boolean rules with a different limiting curve? These are questions, not claims of results.
