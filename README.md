# AI-Generated Research Questions

An experimental research repository and autonomous discovery prototype for **identifying mathematically significant questions**—including questions whose answers remain unknown.

> **Core principle:** Finding a valid or previously unstated mathematical relationship is much easier than finding one that *matters*. A question-discovery system should reject most of its own candidates, even when they are precise, novel, and provable. The deliverable of this repository is the **evaluated research question and its reproducible evidence**, not a claim of proof or breakthrough.

---

## Design principles

1. **Questions and proofs are separate processes.** Solvability is never a publication gate; an unanswered question with genuine structural consequence is a successful output.
2. **Independent quality dimensions.** Precision, empirical evidence, novelty, explanatory tension, generativity, unification, and downstream consequence are scored separately.
3. **External verification over model confidence.** Deterministic computation (Python / NumPy) and formal well-formedness checks (Lean 4) take precedence over language-model plausibility.
4. **Formalization without assumed truth.** Every formalized candidate is stated as `def question : Prop` in Lean 4—with **zero** `axiom` or `sorry` declarations.
5. **Transparent provenance.** Every entry discloses its AI-assisted origin, exact experimental outputs, closest checked literature, and remaining uncertainty around novelty.

---

## Repository structure

```text
ai-generated-research-questions/
  README.md
  lakefile.toml
  lean-toolchain
  questions/
    001/
      README.md          # Precise question, motivation, empirical tension, status
      Question.lean      # Lean 4.12 formalization (`Q001.question : Prop`, no proof/sorry)
      experiments.py     # Reproducible exhaustive sweeps and affine-relation checks
      results.json       # Exact recorded experimental outputs (n = 4..22)
      references.md      # Checked literature and originality disclosure
      significance.md    # Independent 0–4 rubric and editorial assessment
  agent/
    CONTRACT.md          # System-level discovery contract & local RTX 4090 run guide
    discover.py          # Autonomous Predict -> Observe -> Question -> Critique -> Lean loop
    llm.py               # Zero-dependency OpenAI-compatible client (LM Studio / Qwen3-32B)
    prompts.py           # Isolated Explorer, Generator, Independent Critic, and Formalizer roles
    store.py             # Persistent SQLite knowledge graph (predictions committed pre-run)
    tools.py             # Sandboxed Python runner & Lean 4 policy/type-checker
```

---

## Catalogue of candidate questions

| ID | Question | Lean 4 `Prop` | Empirical evidence | Novelty / Open status | Editorial status |
| --- | --- | :---: | :---: | --- | --- |
| **[001](questions/001/README.md)** | **Near-bijectivity without affine components:** Can a bounded-support, shift-equivariant quadratic Boolean map $F_n : \mathbb{F}_2^n \to \mathbb{F}_2^n$ be non-bijective with vanishing missing-output fraction, maximum fiber size $\le 2$, and *no* nonzero affine output component? | ✅ Compiled ([Question.lean](questions/001/Question.lean)) | ✅ Verified $n \le 22$ ([experiments.py](questions/001/experiments.py)) | `Unconfirmed` (see [references.md](questions/001/references.md)) | Seeded case study ([significance.md](questions/001/significance.md)) |

### Why Question 001 is non-trivial

- In the quadratic pair-product family $F_{n,d}(x)_i = x_i \oplus (x_{i+1} \land x_{i+d})$, even widths $n = 2m$ achieve a unique minimum of $2^{m-1}$ missing outputs and maximum fiber size $2$ at $d = m + 1$—**only because** $m$ exact affine pair-parity identities $F(x)_i \oplus F(x)_{i+m} = x_i \oplus x_{i+m}$ hold.
- In Daemen's $\chi_n(x)_i = x_i \oplus (\neg x_{i+1} \land x_{i+2})$, even widths achieve $2^{n/2}$ missing outputs and **zero** affine output components—**but fail the collision bound**, as $0^n$, $(01)^{n/2}$, and $(10)^{n/2}$ all map to $0^n$ ($|F_n^{-1}(0^n)| = 3$).
- Exhaustively screening all $256$ shift-equivariant $3$-consecutive-bit Boolean rules across even widths $n \in \{4, 6, 8, 10\}$ leaves **zero** surviving rules.

---

## Reproducing verification locally

Requires Python 3.10+ (with `numpy` recommended for the $n = 22$ sweep) and Lean `4.12.0`:

```sh
# 1. Verify empirical invariants and 3-bit exhaustive screen
python questions/001/experiments.py --max-n 18 --verify-only

# 2. Type-check all Lean 4 question statements (warnings treated as errors)
lake build --wfail
```

---

## Running the local autonomous discovery agent (`Qwen3-32B` on RTX 4090)

The [agent/](agent/CONTRACT.md) package implements the full role-separated discovery loop using a local OpenAI-compatible server (configured by default for **LM Studio** serving `qwen3-32b` in `Q4_K_M` quantization on a 24 GB GPU):

```sh
# Automatically start LM Studio, offload qwen3-32b to GPU, and run discovery iterations:
python -m agent.discover --iterations 5 --model qwen3-32b --auto-lms
```

Each iteration commits a falsifiable quantitative prediction to `agent/state/discovery.db` *before* executing its generated Python experiment, passes candidate questions through a blind critic session (which rejects low-consequence or degenerate candidates), and verifies surviving questions with the Lean 4 compiler.
