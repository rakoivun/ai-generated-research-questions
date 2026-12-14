# AI-generated research questions

The goal is to find questions whose answers would change what researchers can do or understand. Most candidates should be rejected, even when they are precise, novel, and solvable.

Before promoting a candidate, ask which existing problem it would clarify, who could use the answer, and what evidence would change the assessment. Keep selected screening examples so readers can see why a question fell short.

## 001 · Near-bijectivity and hidden structure in nonlinear Boolean maps

> Can a sparse, rotation-equivariant, nonlinear Boolean transformation be almost bijective without preserving exact linear relationships between its input and output?

**Screening example · Originality unconfirmed.** This AI-generated reconstruction uses a known family and a fresh experiment. The particular thresholds below are a choice of formalization. No claim is made that this is an open problem.

### A precise version

Use one fixed Boolean rule $r$ on three consecutive bits. At every even width $n=2k$ with $k\ge 2$, define

$$
F_n(x)_i = r(x_i,x_{i+1},x_{i+2})
$$

with indices taken modulo $n$. Does there exist such a rule satisfying both conditions at every one of these widths?

1. Exactly $2^k$ outputs have no preimage. This excludes permutations while making the missing fraction $2^{-k}$ tend to zero.
2. There is no triple $(a,b,c)$ with at least one nonzero mask among $a,b$ for which the following identity holds for all inputs (arithmetic over $\mathbb F_2$).

$$
a\cdot x + b\cdot F_n(x) = c
$$

The second condition excludes affine output coordinates, so it also forces nonlinearity. The common local rule ensures rotation equivariance.

[Question001.lean](Question001.lean) defines this as `Q001.Question : Prop`. It also defines a candidate rule separately. Type-checking confirms that the statement is well formed. It supplies no proof.

### Experiment

The candidate is $\chi$, given by $r(a,b,c)=a\oplus((1\oplus b)\land c)$. The near-permutation behavior of even-width $\chi$ is already discussed by Schoone and Daemen in [Algebraic properties of the maps χₙ](https://doi.org/10.1007/s10623-024-01395-w).

[experiment.py](experiment.py) enumerates all inputs at each listed width. It counts distinct outputs and performs binary Gaussian elimination on rows $(1,x,F_n(x))$. The nullity counts independent affine identities, including ones with a nonzero constant.

| Width | Missing outputs | Independent identities |
| ---: | ---: | ---: |
| 4 | 4 | 0 |
| 6 | 8 | 0 |
| 8 | 16 | 0 |
| 10 | 32 | 0 |
| 12 | 64 | 0 |
| 14 | 128 | 0 |
| 16 | 256 | 0 |
| 18 | 512 | 0 |

Reproduce from the repository root with Python 3 and Lean 4.12.0. Both files use only standard libraries.

```sh
python experiment.py
lean Question001.lean
```

These finite checks do not establish the claim for all widths.

### Assessment

| Criterion | Assessment |
| --- | --- |
| Mathematical precision | High |
| Unexpectedness | High on first inspection, tempered by prior work |
| Potential novelty | Unconfirmed |
| Practical application | Limited |
| Consequences for other problems | Limited |
| Potential for broader generalization | Promising |

**Decision — retain as a screening example.** The image count measures how many outputs are unreachable. The identity test measures whether the graph lies in an affine hyperplane. Neither test measures approximate correlations or establishes cryptographic security.

A more useful follow-up would be to classify which fixed local rules have a vanishing fraction of missing outputs along even widths while remaining nonbijective and free of exact affine identities. Can this be decided from the rule table alone, with a bound on how many widths must be checked? Such a criterion could replace repeated exhaustive searches. Its novelty also needs review.

