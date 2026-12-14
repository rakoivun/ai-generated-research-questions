"""Persistent SQLite knowledge graph for autonomous mathematical question discovery."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS experiments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    domain TEXT NOT NULL,
    title TEXT NOT NULL,
    hypothesis_prediction TEXT NOT NULL,
    python_code TEXT NOT NULL,
    predicted_at TEXT NOT NULL,
    observed_at TEXT,
    exit_code INTEGER,
    stdout TEXT,
    stderr TEXT,
    elapsed_ms REAL
);

CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    experiment_id INTEGER REFERENCES experiments(id),
    domain TEXT NOT NULL,
    title TEXT NOT NULL,
    statement TEXT NOT NULL,
    assumptions TEXT NOT NULL,
    explanatory_gap TEXT NOT NULL,
    prediction_mismatch TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'candidate',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question_id INTEGER NOT NULL REFERENCES questions(id),
    reviewer_model TEXT NOT NULL,
    precision_score INTEGER NOT NULL,
    evidence_score INTEGER NOT NULL,
    explanatory_gap_score INTEGER NOT NULL,
    generativity_score INTEGER NOT NULL,
    novelty_score INTEGER NOT NULL,
    consequence_score INTEGER NOT NULL,
    unification_score INTEGER NOT NULL,
    total_score INTEGER NOT NULL,
    verdict TEXT NOT NULL,
    triviality_check TEXT NOT NULL,
    critique TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS formalizations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    question_id INTEGER NOT NULL REFERENCES questions(id),
    lean_code TEXT NOT NULL,
    compiled_ok INTEGER NOT NULL,
    compiler_output TEXT NOT NULL,
    attempts INTEGER NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS edges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_type TEXT NOT NULL,
    source_id INTEGER NOT NULL,
    relation TEXT NOT NULL,
    target_type TEXT NOT NULL,
    target_id INTEGER NOT NULL,
    note TEXT,
    created_at TEXT NOT NULL
);
"""


class KnowledgeStore:
    """SQLite store enforcing prediction-before-observation and full archive retention."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA_SQL)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def register_prediction(
        self, domain: str, title: str, hypothesis_prediction: str, python_code: str
    ) -> int:
        """Commit prediction and exact code BEFORE running the experiment."""
        cur = self.conn.execute(
            """
            INSERT INTO experiments (domain, title, hypothesis_prediction, python_code, predicted_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (domain, title, hypothesis_prediction, python_code, utc_now()),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def record_observation(
        self, exp_id: int, exit_code: int, stdout: str, stderr: str, elapsed_ms: float
    ) -> None:
        """Attach raw execution outputs after running the registered experiment."""
        self.conn.execute(
            """
            UPDATE experiments
               SET observed_at = ?, exit_code = ?, stdout = ?, stderr = ?, elapsed_ms = ?
             WHERE id = ?
            """,
            (utc_now(), exit_code, stdout, stderr, elapsed_ms, exp_id),
        )
        self.conn.commit()

    def add_question(
        self,
        experiment_id: int,
        domain: str,
        title: str,
        statement: str,
        assumptions: list[str] | str,
        explanatory_gap: str,
        prediction_mismatch: str,
        status: str = "candidate",
    ) -> int:
        assumptions_text = (
            json.dumps(assumptions, ensure_ascii=False)
            if isinstance(assumptions, list)
            else str(assumptions)
        )
        cur = self.conn.execute(
            """
            INSERT INTO questions (
                experiment_id, domain, title, statement, assumptions,
                explanatory_gap, prediction_mismatch, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                experiment_id,
                domain,
                title,
                statement,
                assumptions_text,
                explanatory_gap,
                prediction_mismatch,
                status,
                utc_now(),
            ),
        )
        q_id = int(cur.lastrowid)
        self.add_edge("experiment", experiment_id, "motivates", "question", q_id)
        self.conn.commit()
        return q_id

    def update_question_status(self, question_id: int, status: str) -> None:
        self.conn.execute("UPDATE questions SET status = ? WHERE id = ?", (status, question_id))
        self.conn.commit()

    def add_review(
        self,
        question_id: int,
        reviewer_model: str,
        scores: dict[str, int],
        verdict: str,
        triviality_check: str,
        critique: str,
    ) -> int:
        dims = [
            "precision",
            "evidence",
            "explanatory_gap",
            "generativity",
            "novelty",
            "consequence",
            "unification",
        ]
        vals = [max(0, min(4, int(scores.get(d, 0)))) for d in dims]
        total = sum(vals)
        cur = self.conn.execute(
            """
            INSERT INTO reviews (
                question_id, reviewer_model,
                precision_score, evidence_score, explanatory_gap_score,
                generativity_score, novelty_score, consequence_score, unification_score,
                total_score, verdict, triviality_check, critique, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                question_id,
                reviewer_model,
                *vals,
                total,
                verdict,
                triviality_check,
                critique,
                utc_now(),
            ),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def add_formalization(
        self,
        question_id: int,
        lean_code: str,
        compiled_ok: bool,
        compiler_output: str,
        attempts: int,
    ) -> int:
        cur = self.conn.execute(
            """
            INSERT INTO formalizations (
                question_id, lean_code, compiled_ok, compiler_output, attempts, created_at
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (question_id, lean_code, int(compiled_ok), compiler_output, attempts, utc_now()),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def add_edge(
        self,
        source_type: str,
        source_id: int,
        relation: str,
        target_type: str,
        target_id: int,
        note: str | None = None,
    ) -> None:
        self.conn.execute(
            """
            INSERT INTO edges (source_type, source_id, relation, target_type, target_id, note, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (source_type, source_id, relation, target_type, target_id, note, utc_now()),
        )

    def recent_context_summary(self, domain: str, limit: int = 8) -> str:
        """Summarize recent questions (including rejected ones) to avoid duplicates."""
        rows = self.conn.execute(
            """
            SELECT q.id, q.title, q.statement, q.status, r.verdict, r.total_score, r.critique
              FROM questions q
              LEFT JOIN reviews r ON r.question_id = q.id
             WHERE q.domain = ?
             ORDER BY q.id DESC
             LIMIT ?
            """,
            (domain, limit),
        ).fetchall()
        if not rows:
            return "No prior questions recorded in this domain yet."
        lines = []
        for row in rows:
            stmt_preview = (row["statement"] or "").replace("\n", " ")[:220]
            crit_preview = (row["critique"] or "").replace("\n", " ")[:160]
            lines.append(
                f"- Q#{row['id']} [{row['status']} / score={row['total_score']}]: "
                f"{row['title']} | Statement: {stmt_preview} | Critic: {crit_preview}"
            )
        return "\n".join(lines)
