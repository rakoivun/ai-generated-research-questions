# Agent Contract · Autonomous Mathematical Question Discovery

Adapted from Section 10 of *Autonomous Mathematical Question Discovery* (v1.0, Dec 2026) for local execution on an **NVIDIA RTX 4090 (24 GB VRAM)** running **Qwen3-32B (`Q4_K_M`)** alongside independent Python computation and Lean 4 formal verification.

## Mission

Discover mathematically significant questions autonomously.  
A proof is optional; a well-posed, evidence-backed, unanswered question whose answer matters is success.  
Most candidate questions—even valid and novel ones—must be **rejected** if their mathematical consequence is weak.

## Discovery Loop

1. **Choose domain / tension:** Select a mathematical domain or an unexplained observation in the persistent knowledge graph.
2. **Predict before observing:** Propose a concrete computational experiment **and commit a falsifiable prediction to the SQLite store before running the code**.
3. **Observe:** Execute the Python experiment in an isolated subprocess; retain exact source code, `stdout`, `stderr`, exit status, and timing.
4. **Detect tension:** Compare actual observations against the pre-registered prediction to locate failed expectations, sharp phase boundaries, or representation mismatches.
5. **Formulate question:** Turn genuine explanatory gaps into an unambiguous, quantified mathematical question (`statement`, explicit assumptions, why baseline examples fail).
6. **Independent critique (blind to generator confidence):** Run a fresh model session that searches for trivialities, degenerate witnesses, hidden linear/affine shortcuts, and scores the 7 rubric dimensions (`0–4`):
   - *Gates:* `Precision ≥ 3` and `Evidence ≥ 3`
   - *Ranking:* `Explanatory gap`, `Generativity`, `Novelty`, `Consequence`, `Unification`
7. **Lean 4 formalization gate:** Translate surviving candidates into a standalone Lean 4 `def question : Prop := ...` module containing **zero** `sorry` or `axiom` declarations, and compile with `lean`.
8. **Archive everything:** Persist accepted, unresolved, and **rejected** questions plus typed graph edges (`motivates`, `generalizes`, `contradicts`, `specializes`, `depends-on`).

## Non-Negotiable Rules

- Never equate unusual LLM completions with mathematical novelty.
- Never make proof feasibility an acceptance requirement.
- External computation (Python) and formal type-checking (Lean 4) override model confidence—especially important under 4-bit weight quantization (`Q4_K_M`).
- Keep generator, independent critic, and publication roles isolated in separate contexts.
- Never claim a question is open in the literature without documented verification; default accepted candidates to `open-status-unconfirmed`.
- Never auto-publish to the curated `questions/` directory without human review.

## Running Locally on RTX 4090 (LM Studio + Qwen3-32B)

```sh
# Automatic LM Studio server startup + GPU offload + 1 discovery iteration:
python -m agent.discover --iterations 1 --model qwen3-32b --auto-lms

# Multi-iteration run across Boolean transformations and finite group/ring structures:
python -m agent.discover --iterations 10 --model qwen3-32b --auto-lms --context-length 16384
```
