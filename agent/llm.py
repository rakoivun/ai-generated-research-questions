"""OpenAI-compatible local LLM client optimized for Qwen3-32B on RTX 4090 (LM Studio / llama.cpp)."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

THINK_BLOCK_RE = re.compile(r"<think>.*?</think>", re.DOTALL)
JSON_FENCE_RE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL)
CODE_FENCE_RE = re.compile(r"```(?:[a-zA-Z0-9_+-]*)?[ \t]*\r?\n(.*?)\s*```", re.DOTALL)


@dataclass
class LLMResponse:
    content: str
    reasoning: str
    model: str
    elapsed_seconds: float
    prompt_tokens: int
    completion_tokens: int

    @property
    def tokens_per_second(self) -> float:
        if self.elapsed_seconds <= 0:
            return 0.0
        return self.completion_tokens / self.elapsed_seconds


def find_llama_server_setup() -> tuple[str, str, str] | None:
    """Auto-detect native CUDA `llama-server`, CUDA DLL path, and Qwen3-32B GGUF on disk."""
    roots = [Path("G:/ai"), Path.home() / ".lmstudio"]
    server_exe: Path | None = None
    cuda_dir: Path | None = None
    gguf_path: Path | None = None

    for root in roots:
        backends_dir = root / "lmstudio-home" / "extensions" / "backends"
        if not backends_dir.exists():
            backends_dir = root / "extensions" / "backends"
        if backends_dir.exists():
            exes = sorted(backends_dir.glob("llama.cpp-*cuda12*/llama-server*"))
            if exes:
                server_exe = exes[-1]
            vendor = backends_dir / "vendor" / "win-llama-cuda12-vendor-v2"
            if vendor.exists():
                cuda_dir = vendor

        for models_dir in (root / "lmstudio_models", root / "models"):
            if models_dir.exists():
                matches = sorted(models_dir.rglob("*Qwen3-32B*Q4_K_M*.gguf"))
                if matches:
                    gguf_path = matches[-1]

    if server_exe and gguf_path:
        return (str(server_exe), str(cuda_dir or ""), str(gguf_path))
    return None


def start_headless_llama_server(
    port: int = 1234,
    context_length: int = 16384,
    model_alias: str = "qwen3-32b",
    gguf_override: str | None = None,
) -> subprocess.Popen | None:
    """Start headless C++/CUDA `llama-server` with Flash Attention and q8_0 KV cache if not up."""
    health_url = f"http://127.0.0.1:{port}/health"
    try:
        with urllib.request.urlopen(health_url, timeout=2) as resp:
            if resp.status == 200:
                return None
    except Exception:
        pass

    detected = find_llama_server_setup()
    if not detected:
        raise RuntimeError("Could not auto-detect `llama-server` and Qwen3-32B GGUF on disk.")
    server_exe, cuda_dir, detected_gguf = detected
    gguf = gguf_override or detected_gguf

    env = os.environ.copy()
    if cuda_dir:
        env["PATH"] = f"{cuda_dir}{os.pathsep}{env.get('PATH', '')}"

    cmd = [
        server_exe,
        "-m",
        gguf,
        "--alias",
        model_alias,
        "--host",
        "127.0.0.1",
        "--port",
        str(port),
        "-ngl",
        "99",
        "-c",
        str(context_length),
        "-fa",
        "on",
        "-ctk",
        "q8_0",
        "-ctv",
        "q8_0",
    ]
    proc = subprocess.Popen(
        cmd,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    for _ in range(45):
        if proc.poll() is not None:
            raise RuntimeError(f"llama-server exited prematurely with code {proc.returncode}.")
        try:
            with urllib.request.urlopen(health_url, timeout=2) as resp:
                if resp.status == 200:
                    return proc
        except Exception:
            time.sleep(1.0)
    proc.terminate()
    raise RuntimeError("Timed out waiting for headless llama-server to become healthy.")


def find_lms_executable() -> str | None:
    """Locate LM Studio's `lms` CLI on Windows, macOS, or Linux."""
    on_path = shutil.which("lms")
    if on_path:
        return on_path
    home_candidate = Path.home() / ".lmstudio" / "bin" / ("lms.exe" if os.name == "nt" else "lms")
    if home_candidate.exists():
        return str(home_candidate)
    return None


def ensure_lms_model_loaded(
    model_key: str = "qwen3-32b",
    port: int = 1234,
    context_length: int = 4096,
    gpu_offload: str = "max",
) -> None:
    """Ensure LM Studio's local server is running and `model_key` is loaded on the GPU."""
    lms = find_lms_executable()
    if not lms:
        raise RuntimeError(
            "LM Studio CLI (`lms`) not found. Start your OpenAI-compatible server manually "
            "or pass --base-url."
        )

    # Check whether the HTTP API is already reachable.
    models_url = f"http://127.0.0.1:{port}/v1/models"
    server_up = False
    try:
        with urllib.request.urlopen(models_url, timeout=2) as resp:
            server_up = resp.status == 200
    except Exception:
        server_up = False

    if not server_up:
        subprocess.run([lms, "server", "start", "--port", str(port)], check=True)
        for _ in range(15):
            try:
                with urllib.request.urlopen(models_url, timeout=2) as resp:
                    if resp.status == 200:
                        break
            except Exception:
                time.sleep(1.0)

    # Check `lms ps` (both stdout and stderr) so we do not reload an already-loaded model.
    ps_proc = subprocess.run([lms, "ps"], capture_output=True, text=True, check=False)
    ps_text = f"{ps_proc.stdout or ''}\n{ps_proc.stderr or ''}".lower()
    if model_key.lower() not in ps_text:
        subprocess.run(
            [
                lms,
                "load",
                model_key,
                "--identifier",
                model_key,
                "--gpu",
                gpu_offload,
                "-c",
                str(context_length),
                "--ttl",
                "3600",
                "-y",
            ],
            check=True,
        )


def strip_thinking(raw_text: str) -> tuple[str, str]:
    """Separate `<think>...</think>` blocks from final assistant output."""
    thoughts = [m.group(0) for m in THINK_BLOCK_RE.finditer(raw_text)]
    cleaned = THINK_BLOCK_RE.sub("", raw_text)
    # If an unclosed <think> occurred due to token limit, strip it safely.
    if "<think>" in cleaned:
        before, _, after = cleaned.partition("<think>")
        thoughts.append("<think>" + after)
        cleaned = before
    return cleaned.strip(), "\n".join(thoughts).strip()


def extract_json_object(text: str) -> dict:
    """Extract a JSON object from model output, tolerating markdown fences and prose."""
    cleaned, _ = strip_thinking(text)
    fence_match = JSON_FENCE_RE.search(cleaned)
    candidates = []
    if fence_match:
        candidates.append(fence_match.group(1))

    # Balanced-brace scan for outermost JSON object(s)
    start = cleaned.find("{")
    while start != -1:
        depth = 0
        in_str = False
        esc = False
        for idx in range(start, len(cleaned)):
            ch = cleaned[idx]
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
            else:
                if ch == '"':
                    in_str = True
                elif ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        candidates.append(cleaned[start : idx + 1])
                        break
        start = cleaned.find("{", start + 1)

    last_err: Exception | None = None
    for cand in candidates:
        try:
            obj = json.loads(cand)
            if isinstance(obj, dict):
                return obj
        except Exception as exc:
            last_err = exc
    raise ValueError(f"Could not parse JSON object from LLM output ({last_err}):\n{cleaned[:800]}")


def extract_code_block(text: str) -> str:
    """Extract code from a fenced block (or return stripped content if unfenced)."""
    cleaned, _ = strip_thinking(text)
    match = CODE_FENCE_RE.search(cleaned)
    if match:
        return match.group(1).strip()
    return cleaned.strip()


class LocalLLMClient:
    """Minimal zero-dependency client for local Qwen3-32B inference."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:1234/v1",
        model: str = "qwen3-32b",
        api_key: str = "lm-studio",
        thinking: bool = False,
        timeout_seconds: int = 300,
        auto_reload_lms: bool = False,
        context_length: int = 4096,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.thinking = thinking
        self.timeout_seconds = timeout_seconds
        self.auto_reload_lms = auto_reload_lms
        self.context_length = context_length

    def chat(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.6,
        max_tokens: int = 3072,
        thinking_override: bool | None = None,
    ) -> LLMResponse:
        """Execute an isolated single-turn role invocation (no shared chat history across roles)."""
        use_thinking = self.thinking if thinking_override is None else thinking_override
        if use_thinking:
            mode_directive = (
                "(Keep your internal <think> reasoning concise—under 450 words—and do NOT compute "
                "large tables by hand; finish </think> promptly and output the required response.)\n/think"
            )
        else:
            mode_directive = "/no_think"
        effective_user = f"{user_prompt.rstrip()}\n\n{mode_directive}"
        effective_max_tokens = max(max_tokens, 4096) if use_thinking else max_tokens

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": effective_user},
            ],
            "temperature": temperature,
            "top_p": 0.95,
            "max_tokens": effective_max_tokens,
        }

        t0 = time.perf_counter()
        last_exc: Exception | None = None
        body: dict | None = None
        for attempt in range(2):
            req = urllib.request.Request(
                f"{self.base_url}/chat/completions",
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.api_key}",
                },
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=self.timeout_seconds) as resp:
                    body = json.loads(resp.read().decode("utf-8"))
                break
            except (urllib.error.HTTPError, urllib.error.URLError) as exc:
                detail = ""
                if isinstance(exc, urllib.error.HTTPError):
                    detail = exc.read().decode("utf-8", errors="replace")
                last_exc = RuntimeError(f"LLM request failed ({exc}): {detail}")
                if attempt == 0 and self.auto_reload_lms:
                    time.sleep(2.0)
                    ensure_lms_model_loaded(
                        model_key=self.model,
                        context_length=self.context_length,
                        gpu_offload="max",
                    )
                    continue
                raise last_exc from exc
        assert body is not None
        elapsed = time.perf_counter() - t0

        choice = body["choices"][0]["message"]
        raw_content = choice.get("content") or ""
        api_reasoning = choice.get("reasoning_content") or ""
        cleaned_content, inline_reasoning = strip_thinking(raw_content)
        reasoning = "\n".join(p for p in (api_reasoning, inline_reasoning) if p).strip()

        # If `<think>` consumed the entire token budget without producing an answer, retry once with /no_think.
        if not cleaned_content and use_thinking:
            fallback = self.chat(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=temperature,
                max_tokens=max_tokens,
                thinking_override=False,
            )
            fallback.reasoning = reasoning
            return fallback

        usage = body.get("usage") or {}
        return LLMResponse(
            content=cleaned_content,
            reasoning=reasoning,
            model=body.get("model", self.model),
            elapsed_seconds=elapsed,
            prompt_tokens=int(usage.get("prompt_tokens", 0)),
            completion_tokens=int(usage.get("completion_tokens", 0)),
        )
