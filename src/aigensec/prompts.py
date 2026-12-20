from __future__ import annotations

from pathlib import Path

from .tasks import COMMON_CONTEXT, TASK_BY_ID

ROOT = Path(__file__).resolve().parents[2]
PROMPTS = ROOT / "benchmark" / "prompts"

CONDITIONS = ("baseline", "security_guided")


def build_prompt(task_id: str, condition: str) -> str:
    t = TASK_BY_ID[task_id]
    tpl = (PROMPTS / f"{condition}_template.md").read_text()
    return tpl.format(
        context=COMMON_CONTEXT, title=t["title"], endpoints=t["endpoints"],
        functional="\n".join(f"- {x}" for x in t["functional"]),
        security="\n".join(f"- {x}" for x in t["security"]),
    )


def build_repair_prompt(original_prompt: str, code: str, failures: list[str]) -> str:
    tpl = (PROMPTS / "repair_template.md").read_text()
    return tpl.format(original=original_prompt, code=code, failures="\n".join(f"- {f}" for f in failures))
