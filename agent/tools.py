"""Sandboxed Python experiment execution and Lean 4 formalization verification."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

FORBIDDEN_LEAN_TOKENS = re.compile(r"\b(sorry|axiom|admit|unsafe|implemented_by)\b")
LEAN_COMMENT_RE = re.compile(r"/\-.*?\-/|--[^\n]*", re.DOTALL)


@dataclass
class ExperimentResult:
    exit_code: int
    stdout: str
    stderr: str
    elapsed_ms: float


@dataclass
class LeanCheckResult:
    ok: bool
    output: str


def run_python_experiment(code: str, timeout_seconds: int = 15, max_output_chars: int = 12000) -> ExperimentResult:
    """Execute generated Python experiment code in an isolated temp directory with a hard timeout."""
    with tempfile.TemporaryDirectory(prefix="amqd_exp_") as tmp_dir:
        script_path = Path(tmp_dir) / "experiment_run.py"
        script_path.write_text(code, encoding="utf-8")
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        t0 = time.perf_counter()
        try:
            proc = subprocess.run(
                [sys.executable, "-I", str(script_path)],
                cwd=tmp_dir,
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_seconds,
                check=False,
            )
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return ExperimentResult(
                exit_code=proc.returncode,
                stdout=(proc.stdout or "")[:max_output_chars],
                stderr=(proc.stderr or "")[:max_output_chars],
                elapsed_ms=round(elapsed_ms, 2),
            )
        except subprocess.TimeoutExpired as exc:
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            out = (exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or ""))
            err = (exc.stderr.decode("utf-8", "replace") if isinstance(exc.stderr, bytes) else (exc.stderr or ""))
            return ExperimentResult(
                exit_code=124,
                stdout=out[:max_output_chars],
                stderr=(err + f"\nTimed out after {timeout_seconds}s.")[:max_output_chars],
                elapsed_ms=round(elapsed_ms, 2),
            )


def find_lean_executable(explicit_path: str | None = None) -> str | None:
    """Locate `lean` compiler across explicit arg, env var, PATH, elan, or sibling scratch install."""
    candidates = []
    if explicit_path:
        candidates.append(Path(explicit_path))
    if os.environ.get("LEAN_BIN"):
        candidates.append(Path(os.environ["LEAN_BIN"]))
    which_lean = shutil.which("lean")
    if which_lean:
        candidates.append(Path(which_lean))
    exe_name = "lean.exe" if os.name == "nt" else "lean"
    candidates.append(Path.home() / ".elan" / "bin" / exe_name)
    repo_root = Path(__file__).resolve().parent.parent
    candidates.append(repo_root.parent / "scratch" / "lean-4.12.0-windows" / "bin" / exe_name)

    for cand in candidates:
        if cand.exists():
            return str(cand)
    return None


def check_lean_formalization(
    lean_code: str, lean_bin: str | None = None, timeout_seconds: int = 30
) -> LeanCheckResult:
    """Verify Lean 4 source defines `question : Prop`, uses no `sorry`/`axiom`, and type-checks."""
    stripped = LEAN_COMMENT_RE.sub(" ", lean_code)
    forbidden = FORBIDDEN_LEAN_TOKENS.search(stripped)
    if forbidden:
        return LeanCheckResult(
            ok=False,
            output=f"Policy violation: forbidden keyword `{forbidden.group(1)}` detected in Lean code.",
        )
    if not re.search(r"\bdef\s+question\s*:\s*Prop\b", stripped):
        return LeanCheckResult(
            ok=False,
            output="Policy violation: file must declare `def question : Prop := ...`.",
        )
    if not re.search(r"(?m)^\s*#guard\b", stripped):
        return LeanCheckResult(
            ok=False,
            output=(
                "Policy violation: file must include at least one `#guard` statement verifying "
                "your formal definitions against a small concrete value from the Python experiment output."
            ),
        )

    resolved_lean = find_lean_executable(lean_bin)
    if not resolved_lean:
        return LeanCheckResult(ok=False, output="Lean 4 executable not found.")

    with tempfile.TemporaryDirectory(prefix="amqd_lean_") as tmp_dir:
        lean_file = Path(tmp_dir) / "CandidateQuestion.lean"
        lean_file.write_text(lean_code, encoding="utf-8")
        try:
            proc = subprocess.run(
                [resolved_lean, str(lean_file)],
                cwd=tmp_dir,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_seconds,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return LeanCheckResult(ok=False, output=f"Lean type-checking timed out after {timeout_seconds}s.")

        combined = "\n".join(p for p in (proc.stdout, proc.stderr) if p).strip()
        return LeanCheckResult(ok=(proc.returncode == 0), output=combined)
