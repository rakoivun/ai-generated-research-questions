"""Render a readable Markdown report from the local discovery SQLite knowledge graph."""

from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path


def build_report(db_path: Path) -> str:
    if not db_path.exists():
        return f"No database found at `{db_path}`."
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row

    questions = conn.execute(
        """
        SELECT q.*,
               e.title AS exp_title, e.hypothesis_prediction, e.stdout AS exp_stdout, e.elapsed_ms,
               r.precision_score, r.evidence_score, r.explanatory_gap_score,
               r.generativity_score, r.novelty_score, r.consequence_score, r.unification_score,
               r.total_score, r.verdict, r.triviality_check, r.critique,
               f.compiled_ok, f.attempts, f.lean_code, f.compiler_output
          FROM questions q
          LEFT JOIN experiments e ON e.id = q.experiment_id
          LEFT JOIN reviews r ON r.question_id = q.id
          LEFT JOIN formalizations f ON f.question_id = q.id
         ORDER BY q.id ASC
        """
    ).fetchall()
    conn.close()

    accepted = sum(1 for row in questions if row["verdict"] == "accept")
    rejected = sum(1 for row in questions if row["verdict"] == "reject")
    lean_ok = sum(1 for row in questions if row["compiled_ok"] == 1)

    lines = [
        "# Autonomous Question Discovery Run Report",
        "",
        f"- **Total candidate questions:** {len(questions)}",
        f"- **Accepted by blind critic:** {accepted}",
        f"- **Rejected by blind critic:** {rejected}",
        f"- **Compiled cleanly in Lean 4:** {lean_ok}",
        "",
    ]

    for row in questions:
        verdict_badge = "ACCEPTED" if row["verdict"] == "accept" else "REJECTED"
        lines.extend(
            [
                f"---",
                f"## Q#{row['id']} [{verdict_badge} · {row['total_score']}/28 · `{row['status']}`] — {row['title']}",
                f"**Domain:** `{row['domain']}`",
                "",
                f"### 1. Pre-registered prediction (`Experiment #{row['experiment_id']}: {row['exp_title']}`)",
                f"> {row['hypothesis_prediction']}",
                "",
                f"### 2. Observed Python output (`{row['elapsed_ms']} ms`)",
                "```text",
                (row["exp_stdout"] or "").strip()[:1500],
                "```",
                "",
                "### 3. Prediction mismatch & explanatory gap",
                f"- **Mismatch:** {row['prediction_mismatch']}",
                f"- **Explanatory gap:** {row['explanatory_gap']}",
                "",
                "### 4. Formulated mathematical question",
                row["statement"],
                "",
            ]
        )
        try:
            assumptions = json.loads(row["assumptions"] or "[]")
        except Exception:
            assumptions = [row["assumptions"]] if row["assumptions"] else []
        if assumptions:
            lines.append("**Assumptions:**")
            for a in assumptions:
                lines.append(f"- {a}")
            lines.append("")

        lines.extend(
            [
                f"### 5. Blind Critic Review (`{row['verdict'].upper()}` — `{row['total_score']}/28`)",
                (
                    f"- **Scores:** precision={row['precision_score']}, evidence={row['evidence_score']}, "
                    f"gap={row['explanatory_gap_score']}, generativity={row['generativity_score']}, "
                    f"novelty={row['novelty_score']}, consequence={row['consequence_score']}, "
                    f"unification={row['unification_score']}"
                ),
                f"- **Triviality / counterexample check:** {row['triviality_check']}",
                f"- **Critique:** {row['critique']}",
                "",
            ]
        )
        if row["lean_code"]:
            status_str = f"COMPILED OK (attempts={row['attempts']})" if row["compiled_ok"] else f"FAILED (attempts={row['attempts']})"
            lines.extend(
                [
                    f"### 6. Lean 4 Formalization (`{status_str}`)",
                    "```lean",
                    row["lean_code"].strip(),
                    "```",
                ]
            )
            if not row["compiled_ok"] and row["compiler_output"]:
                lines.extend(["**Compiler diagnostics:**", "```text", row["compiler_output"][:800], "```"])
            lines.append("")

    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("agent/state/discovery.db"))
    parser.add_argument("--out", type=Path, default=None, help="Optional Markdown file output path.")
    args = parser.parse_args()

    report = build_report(args.db)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(report + "\n", encoding="utf-8")
        print(f"Wrote report to {args.out}")
    else:
        print(report)


if __name__ == "__main__":
    main()
