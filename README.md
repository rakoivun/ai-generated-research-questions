# AI-Generated Research Questions

A versioned catalogue of mathematically precise, empirically motivated research questions discovered and screened with autonomous AI workflows.

Finding a valid or previously unstated mathematical relationship is much easier than finding one that *matters*. Candidates are evaluated on precision, reproducible computational evidence, explanatory tension, and downstream consequence—independently of whether a proof is known. Most generated candidates are rejected; surviving entries are formalized as `Prop` definitions in Lean 4 (with no `sorry` or `axiom` claims) and published with reproducible experiments and explicit originality disclosures under [`questions/`](questions/).

## Index

| ID | Domain | Title | Lean 4 | Status |
| --- | --- | --- | :---: | --- |
| [001](questions/001/README.md) | Boolean maps | Near-bijectivity without affine components | [Question.lean](questions/001/Question.lean) | `open-status-unconfirmed` |

## Layout & verification

Each entry lives in `questions/<id>/` (`README.md`, `Question.lean`, `experiments.py`, `results.json`, `references.md`, `significance.md`). The autonomous discovery pipeline and agent contract live in [`agent/`](agent/CONTRACT.md).

```sh
lake build --wfail
python questions/001/experiments.py --max-n 18 --verify-only
```
