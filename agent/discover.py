"""Autonomous Mathematical Question Discovery CLI orchestrator (RTX 4090 + local Qwen3-32B)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from agent.llm import (
    LocalLLMClient,
    ensure_lms_model_loaded,
    extract_code_block,
    extract_json_object,
    start_headless_llama_server,
)
from agent.prompts import (
    CRITIC_SYSTEM,
    DOMAINS,
    EXPLORER_SYSTEM,
    FORMALIZER_SYSTEM,
    KNOWN_BASELINES,
    QUESTION_GENERATOR_SYSTEM,
)
from agent.report import build_report
from agent.store import KnowledgeStore
from agent.tools import check_lean_formalization, find_lean_executable, run_python_experiment


def formalize_with_repair(
    client: LocalLLMClient,
    question_payload: dict,
    py_code: str,
    observed_stdout: str,
    lean_bin: str | None,
    max_attempts: int = 3,
) -> tuple[str, bool, str, int]:
    """Translate candidate question into Lean 4 (with mandatory `#guard` grounding) and repair on compiler errors."""
    prompt = (
        f"Formalize the following candidate mathematical question in Lean 4.12 (`import Std` only).\n\n"
        f"Title: {question_payload['title']}\n"
        f"Assumptions:\n"
        + "\n".join(f"- {a}" for a in question_payload.get("assumptions", []))
        + f"\n\nQuestion statement:\n{question_payload['statement']}\n\n"
        f"Motivating Python experiment code (your Lean definitions MUST match these exact operations, e.g. `^` -> `xor`, NOT `||`):\n"
        f"```python\n{py_code[:2000]}\n```\n\n"
        f"Raw Python experiment output (include at least one fast `#guard` on a small case like n<=6 or p<=5 matching an exact number below):\n"
        f"```\n{observed_stdout[:2000]}\n```\n"
    )
    last_code = ""
    last_output = ""
    for attempt in range(1, max_attempts + 1):
        resp = client.chat(
            FORMALIZER_SYSTEM,
            prompt,
            temperature=0.2,
            max_tokens=2500,
            thinking_override=False,
        )
        last_code = extract_code_block(resp.content)
        check = check_lean_formalization(last_code, lean_bin=lean_bin)
        last_output = check.output
        if check.ok:
            return last_code, True, last_output, attempt
        prompt = (
            f"Your previous Lean 4 formalization failed verification (attempt {attempt}/{max_attempts}).\n\n"
            f"Previous Lean code:\n```lean\n{last_code}\n```\n\n"
            f"Lean 4 compiler / policy diagnostics:\n```\n{last_output}\n```\n\n"
            f"Raw Python output to match in `#guard` (use a small parameter n<=6 so `#guard` finishes instantly):\n"
            f"```\n{observed_stdout[:1500]}\n```\n\n"
            f"Fix all errors while staying completely faithful to the question:\n"
            f"{question_payload['statement']}\n"
            f"Remember: `import Std` only, NO Mathlib, NO `sorry` or `axiom`, use `xor` (NOT `||`) for GF(2) addition, "
            f"include at least one `#guard` matching the Python data, and define `def question : Prop := ...`."
        )
    return last_code, False, last_output, max_attempts


def run_iteration(
    iteration: int,
    domain_key: str,
    domain_desc: str,
    client: LocalLLMClient,
    store: KnowledgeStore,
    lean_bin: str | None,
    formalize_all: bool = False,
) -> dict:
    """Execute one full Predict -> Observe -> Question -> Independent Critique -> Lean 4 cycle."""
    recent_summary = store.recent_context_summary(domain_key, limit=8)
    baselines_list = KNOWN_BASELINES.get(domain_key, [])
    baselines_text = (
        "\n".join(f"- {b}" for b in baselines_list)
        if baselines_list
        else "None pre-seeded."
    )
    print(f"\n=== Iteration {iteration} | Domain: {domain_key} ===")

    # 1 & 2. Explore + commit falsifiable prediction BEFORE running code.
    explorer_user = (
        f"Domain:\n{domain_desc}\n\n"
        f"Known Baselines (ALREADY KNOWN — do NOT re-test or re-propose these!):\n"
        f"{baselines_text}\n\n"
        f"Previously explored questions in this domain (avoid duplicates or already-rejected dead ends):\n"
        f"{recent_summary}\n\n"
        f"Propose one new computational experiment on a genuinely distinct mathematical family and commit "
        f"your falsifiable prediction BEFORE execution."
    )
    exp_resp = client.chat(
        EXPLORER_SYSTEM,
        explorer_user,
        temperature=0.75,
        max_tokens=2500,
        thinking_override=False,
    )
    print(
        f"[Explorer] {exp_resp.completion_tokens} tok in {exp_resp.elapsed_seconds:.1f}s "
        f"({exp_resp.tokens_per_second:.1f} tok/s)"
    )
    exp_spec = extract_json_object(exp_resp.content)
    exp_title = str(exp_spec["title"]).strip()
    prediction = str(exp_spec["hypothesis_prediction"]).strip()
    py_code = str(exp_spec["python_code"]).strip()

    exp_id = store.register_prediction(domain_key, exp_title, prediction, py_code)
    print(f"[Prediction #{exp_id} committed] {exp_title}")

    # 3. Execute experiment independently (with bug-fix repair if code crashes,
    #    keeping the pre-registered `hypothesis_prediction` strictly immutable).
    obs = run_python_experiment(py_code, timeout_seconds=15)
    repair_attempt = 0
    while (obs.exit_code != 0 or not obs.stdout.strip()) and repair_attempt < 2:
        repair_attempt += 1
        fix_prompt = (
            f"Your Python experiment crashed before producing observations (attempt {repair_attempt}/2).\n"
            f"Do NOT change the mathematical experiment or prediction; ONLY fix the Python bug.\n\n"
            f"Immutable prediction:\n{prediction}\n\n"
            f"Broken Python code:\n```python\n{py_code}\n```\n\n"
            f"Traceback / stderr:\n```\n{obs.stderr}\n```\n\n"
            f"Return ONLY the corrected runnable Python 3 script inside a ```python ... ``` block."
        )
        fix_resp = client.chat(
            "You fix Python runtime/import bugs in mathematical experiment scripts. Return only a ```python ... ``` code block.",
            fix_prompt,
            temperature=0.1,
            max_tokens=2000,
            thinking_override=False,
        )
        py_code = extract_code_block(fix_resp.content)
        store.conn.execute("UPDATE experiments SET python_code = ? WHERE id = ?", (py_code, exp_id))
        store.conn.commit()
        obs = run_python_experiment(py_code, timeout_seconds=15)
        print(f"[Experiment #{exp_id} repair {repair_attempt}] exit={obs.exit_code} in {obs.elapsed_ms:.0f}ms")

    store.record_observation(exp_id, obs.exit_code, obs.stdout, obs.stderr, obs.elapsed_ms)
    print(f"[Experiment #{exp_id}] exit={obs.exit_code} in {obs.elapsed_ms:.0f}ms")

    if obs.exit_code != 0 or not obs.stdout.strip():
        print(f"[Experiment #{exp_id} failed] Skipping question generation.\n{(obs.stderr or '')[:400]}")
        return {"iteration": iteration, "experiment_id": exp_id, "status": "experiment_failed"}

    # 4 & 5. Detect tension and formulate candidate question.
    qgen_user = (
        f"Domain: {domain_key}\n"
        f"Experiment title: {exp_title}\n\n"
        f"Pre-registered prediction (recorded BEFORE execution):\n{prediction}\n\n"
        f"Executed Python code:\n```python\n{py_code}\n```\n\n"
        f"Raw observed stdout:\n```\n{obs.stdout}\n```\n\n"
        f"Identify any prediction mismatch, threshold anomaly, or structural tension, and formulate "
        f"one precise mathematical research question."
    )
    q_resp = client.chat(QUESTION_GENERATOR_SYSTEM, qgen_user, temperature=0.5, max_tokens=2500)
    print(
        f"[QuestionGen] {q_resp.completion_tokens} tok in {q_resp.elapsed_seconds:.1f}s "
        f"({q_resp.tokens_per_second:.1f} tok/s)"
    )
    q_spec = extract_json_object(q_resp.content)
    q_id = store.add_question(
        experiment_id=exp_id,
        domain=domain_key,
        title=str(q_spec["title"]).strip(),
        statement=str(q_spec["statement"]).strip(),
        assumptions=q_spec.get("assumptions", []),
        explanatory_gap=str(q_spec.get("explanatory_gap", "")).strip(),
        prediction_mismatch=str(q_spec.get("prediction_mismatch", "")).strip(),
        status="candidate",
    )
    print(f"[Candidate Q#{q_id}] {q_spec['title']}")

    # 6. Independent Critic (fresh session, strictly blind to generator confidence,
    #    WITH full visibility of known baselines & prior questions to reject duplicates).
    prior_before_current = "\n".join(
        line for line in recent_summary.splitlines() if not line.startswith(f"- Q#{q_id} ")
    ) or "None yet."
    critic_user = (
        f"Domain: {domain_key}\n\n"
        f"Known Baselines (REJECT with novelty=0 if the candidate re-discovers or trivially restates any of these):\n"
        f"{baselines_text}\n\n"
        f"Previously Recorded Questions in Database (REJECT with novelty=0 if duplicate/near-duplicate):\n"
        f"{prior_before_current}\n\n"
        f"Candidate Question Title: {q_spec['title']}\n\n"
        f"Assumptions:\n"
        + "\n".join(f"- {a}" for a in q_spec.get("assumptions", []))
        + f"\n\nProposed Mathematical Question:\n{q_spec['statement']}\n\n"
        f"Claimed Explanatory Gap:\n{q_spec.get('explanatory_gap', '')}\n\n"
        f"Motivating Experiment Code:\n```python\n{py_code}\n```\n\n"
        f"Raw Experiment Output:\n```\n{obs.stdout[:4000]}\n```\n\n"
        f"Perform your independent duplicate/code-bug/triviality/counterexample check and score all 7 rubric dimensions."
    )
    crit_resp = client.chat(CRITIC_SYSTEM, critic_user, temperature=0.2, max_tokens=2048)
    print(
        f"[Critic] {crit_resp.completion_tokens} tok in {crit_resp.elapsed_seconds:.1f}s "
        f"({crit_resp.tokens_per_second:.1f} tok/s)"
    )
    crit_spec = extract_json_object(crit_resp.content)
    scores = crit_spec.get("scores") or {}
    precision = int(scores.get("precision", 0))
    evidence = int(scores.get("evidence", 0))
    novelty = int(scores.get("novelty", 0))
    consequence = int(scores.get("consequence", 0))
    gap = int(scores.get("explanatory_gap", 0))
    total_score = sum(max(0, min(4, int(scores.get(k, 0)))) for k in (
        "precision", "evidence", "explanatory_gap", "generativity", "novelty", "consequence", "unification"
    ))

    # Enforce hard programmatic gates regardless of prose leniency.
    raw_verdict = str(crit_spec.get("verdict", "reject")).strip().lower()
    accepted = (
        raw_verdict == "accept"
        and precision >= 3
        and evidence >= 3
        and novelty >= 2
        and consequence >= 3
        and gap >= 3
        and total_score >= 20
    )
    verdict = "accept" if accepted else "reject"
    store.add_review(
        question_id=q_id,
        reviewer_model=crit_resp.model,
        scores=scores,
        verdict=verdict,
        triviality_check=str(crit_spec.get("triviality_check", "")).strip(),
        critique=str(crit_spec.get("critique", "")).strip(),
    )
    print(f"[Review Q#{q_id}] verdict={verdict.upper()} | score={total_score}/28 | scores={scores}")

    # 7. Lean 4 formalization gate (for accepted questions, or when --formalize-all is passed).
    compiled_ok = False
    if accepted or formalize_all:
        lean_code, compiled_ok, compiler_out, attempts = formalize_with_repair(
            client,
            q_spec,
            py_code=py_code,
            observed_stdout=obs.stdout,
            lean_bin=lean_bin,
            max_attempts=3,
        )
        store.add_formalization(q_id, lean_code, compiled_ok, compiler_out, attempts)
        print(f"[Lean 4 Q#{q_id}] compiled_ok={compiled_ok} (attempts={attempts})")

    final_status = (
        "open-status-unconfirmed"
        if (accepted and compiled_ok)
        else ("evidence-supported" if accepted else "rejected")
    )
    store.update_question_status(q_id, final_status)
    return {
        "iteration": iteration,
        "experiment_id": exp_id,
        "question_id": q_id,
        "title": q_spec["title"],
        "verdict": verdict,
        "total_score": total_score,
        "lean_compiled": compiled_ok,
        "status": final_status,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations", type=int, default=1, help="Number of discovery iterations.")
    parser.add_argument(
        "--domains",
        nargs="+",
        default=["boolean_systems", "finite_algebra", "additive_combinatorics"],
        help=f"Domain keys ({', '.join(DOMAINS)}) or custom domain descriptions.",
    )
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:1234/v1",
        help="OpenAI-compatible local server URL (default: LM Studio on port 1234).",
    )
    parser.add_argument(
        "--model",
        default="qwen3-32b",
        help="Local model identifier (default: qwen3-32b).",
    )
    parser.add_argument(
        "--auto-llama",
        action="store_true",
        help="Automatically start headless native CUDA `llama-server` (Flash Attention + q8_0 KV cache).",
    )
    parser.add_argument(
        "--auto-lms",
        action="store_true",
        help="Automatically start LM Studio server and load `--model` onto the RTX 4090 GPU.",
    )
    parser.add_argument(
        "--context-length",
        type=int,
        default=16384,
        help="Context length (default: 16384 with --auto-llama q8_0 KV cache; capped to 4096 if --auto-lms).",
    )
    parser.add_argument(
        "--thinking",
        action="store_true",
        help="Enable Qwen3 `<think>` reasoning traces (slower, deeper multi-step reasoning).",
    )
    parser.add_argument(
        "--formalize-all",
        action="store_true",
        help="Also test Lean 4 formalization on rejected candidates (useful for pipeline smoke tests).",
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=Path("agent/state/discovery.db"),
        help="Path to persistent SQLite knowledge graph.",
    )
    parser.add_argument(
        "--report-out",
        type=Path,
        default=Path("agent/runs/latest_report.md"),
        help="Markdown report path updated live after every completed iteration.",
    )
    parser.add_argument(
        "--lean-bin",
        default=None,
        help="Optional explicit path to `lean` executable.",
    )
    args = parser.parse_args()

    llama_proc = None
    if args.auto_llama:
        print(f"Ensuring headless CUDA `llama-server` is running `{args.model}` (ctx={args.context_length}, KV=q8_0)...")
        llama_proc = start_headless_llama_server(
            context_length=args.context_length,
            model_alias=args.model,
        )
    elif args.auto_lms:
        lms_ctx = min(args.context_length, 8192)
        print(f"Ensuring LM Studio server is running with `{args.model}` on GPU (ctx={lms_ctx})...")
        ensure_lms_model_loaded(
            model_key=args.model,
            context_length=lms_ctx,
            gpu_offload="max",
        )

    lean_bin = find_lean_executable(args.lean_bin)
    print(f"Lean 4 compiler: {lean_bin or 'NOT FOUND'}")

    client = LocalLLMClient(
        base_url=args.base_url,
        model=args.model,
        thinking=args.thinking,
        auto_reload_lms=args.auto_lms,
        context_length=args.context_length,
    )
    store = KnowledgeStore(args.db)
    summary = []
    try:
        for i in range(1, args.iterations + 1):
            d_key = args.domains[(i - 1) % len(args.domains)]
            d_desc = DOMAINS.get(d_key, d_key)
            try:
                res = run_iteration(
                    iteration=i,
                    domain_key=d_key,
                    domain_desc=d_desc,
                    client=client,
                    store=store,
                    lean_bin=lean_bin,
                    formalize_all=args.formalize_all,
                )
            except Exception as exc:
                print(f"[Iteration {i} error] {exc}")
                res = {"iteration": i, "domain": d_key, "status": "iteration_error", "error": str(exc)}
            summary.append(res)
            if args.report_out:
                args.report_out.parent.mkdir(parents=True, exist_ok=True)
                live_md = build_report(args.db)
                tmp_path = args.report_out.with_suffix(".md.tmp")
                tmp_path.write_text(live_md + "\n", encoding="utf-8")
                tmp_path.replace(args.report_out)
                summary_path = args.report_out.with_name("latest_summary.json")
                summary_path.write_text(
                    json.dumps(
                        {
                            "completed_iterations": i,
                            "target_iterations": args.iterations,
                            "results": summary,
                        },
                        indent=2,
                        ensure_ascii=False,
                    )
                    + "\n",
                    encoding="utf-8",
                )
                print(f"[Live report updated] {args.report_out} ({i}/{args.iterations})")
    finally:
        store.close()
        if llama_proc is not None:
            llama_proc.terminate()

    print("\n=== Run Summary ===")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    if all(r.get("status") == "experiment_failed" for r in summary):
        sys.exit(1)


if __name__ == "__main__":
    main()
