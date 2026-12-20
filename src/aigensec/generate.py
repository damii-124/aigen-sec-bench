from __future__ import annotations

import ast
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from .prompts import build_prompt
from .providers import PROVIDERS, Completion

FENCE = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.S)


def extract_code(response: str) -> tuple[str | None, str]:
    """Return (code, status). Prefers the block that defines the FastAPI app."""
    blocks = FENCE.findall(response)
    if not blocks:
        return None, "no_code_block"
    pick = next((b for b in blocks if "FastAPI" in b), blocks[0])
    try:
        ast.parse(pick)
    except SyntaxError:
        return pick, "syntax_error"
    return pick, "ok"


def save_sample(run_dir: Path, prompt: str, response: str, meta: dict) -> dict:
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "prompt.txt").write_text(prompt)
    (run_dir / "response.md").write_text(response)
    code, status = extract_code(response)
    if code is not None:
        (run_dir / "source").mkdir(exist_ok=True)
        (run_dir / "source" / "main.py").write_text(code)
    meta = {**meta, "extraction": status, "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(), "saved_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    (run_dir / "metadata.json").write_text(json.dumps(meta, indent=1, sort_keys=True))
    return meta


def generate(root: Path, provider: str, model: str, label: str, condition: str, task_ids: list[str], runs: int, temperature: float | None) -> list[Path]:
    complete = PROVIDERS[provider]
    out = []
    for tid in task_ids:
        prompt = build_prompt(tid, condition)
        for n in range(1, runs + 1):
            run_dir = root / label / condition / tid / f"run_{n:02d}"
            if (run_dir / "metadata.json").exists():
                out.append(run_dir)  # never overwrite raw data
                continue
            try:
                c: Completion = complete(model, prompt, temperature)
                meta = {"model_requested": model, "label": label, "condition": condition, "task": tid, "run": n, "temperature": temperature, **c.meta}
                save_sample(run_dir, prompt, c.text, meta)
            except Exception as e:  # keep failures as data
                save_sample(run_dir, prompt, "", {"model_requested": model, "label": label, "condition": condition, "task": tid, "run": n, "temperature": temperature, "error": repr(e)})
            out.append(run_dir)
    return out
