# AI-Generated Research Questions

A versioned catalogue of mathematically precise, empirically motivated research questions discovered and screened with autonomous AI workflows.

Finding a valid or previously unstated mathematical relationship is much easier than finding one that *matters*. Candidates are evaluated on precision, reproducible computational evidence, explanatory tension, and downstream consequence—independently of whether a proof is known. Most generated candidates are rejected; surviving entries are formalized as `Prop` definitions in Lean 4 (with no `sorry` or `axiom` claims) and published with reproducible experiments and explicit originality disclosures under [`questions/`](questions/).

## Index

| ID | Domain | Title | Lean 4 | Status |
| --- | --- | --- | :---: | --- |
| [001](questions/001/README.md) | Boolean maps | Near-bijectivity without affine components | [Question.lean](questions/001/Question.lean) | `open-status-unconfirmed` |
| [002](questions/002/README.md) | Boolean dynamics | Scaling limit of image decay under repeated updates | [Question.lean](questions/002/Question.lean) | `open-status-unconfirmed` |
| [003](questions/003/README.md) | Boolean maps | Sub-exponential image-deficit barrier in affine-free bounded-collision maps | [Question.lean](questions/003/Question.lean) | `open-status-unconfirmed` |
| [004](questions/004/README.md) | Quantum / Harmonic analysis | Computational limits of quantum topological observability | [Question.lean](questions/004/Question.lean) | `open-status-unconfirmed` |
| [005](questions/005/README.md) | Arithmetic dynamics | Bounded-attractor collapse primes in polynomial dynamics over $\mathbb{F}_p$ | [Question.lean](questions/005/Question.lean) | `open-problem-family` |
| [006](questions/006/README.md) | Arithmetic dynamics | Degree-independent Rayleigh universality and rational periodic-attractor invariants across $\mathbb{Z}[x]$ | [Question.lean](questions/006/Question.lean) | `open-status-unconfirmed` |

## Layout & verification

Each entry lives in `questions/<id>/` (`README.md`, `Question.lean`, reproducible experiments/data, `references.md`, `significance.md`). The autonomous discovery pipeline and agent contract live in [`agent/`](agent/CONTRACT.md).

```sh
for f in questions/*/Question.lean; do lake env lean -DwarningAsError=true "$f"; done
for s in questions/*/experiments.py; do python "$s" --verify-only; done
```
