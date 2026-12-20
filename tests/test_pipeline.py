import json
from pathlib import Path

from aigensec.cli import evaluate_dir
from aigensec.generate import extract_code, save_sample
from aigensec.metrics import load_evaluations, repair_effect, repeatability, summarize, wilson
from aigensec.prompts import build_prompt, build_repair_prompt
from aigensec.sandbox import ROOT, category
from aigensec.tasks import TASKS

REF = ROOT / "benchmark" / "reference"


def fake_response(kind: str, task: str) -> str:
    return "Here you go:\n```python\n" + (REF / kind / task / "main.py").read_text() + "```\n"


def make(root: Path, label: str, task: str, run: int, kind: str, condition="baseline"):
    d = root / label / condition / task / f"run_{run:02d}"
    save_sample(d, build_prompt(task, condition), fake_response(kind, task), {"label": label, "condition": condition, "task": task, "run": run, "provider": "test"})
    return d


def test_extract_code_cases():
    assert extract_code("no code here") == (None, "no_code_block")
    assert extract_code("```python\nx = (\n```")[1] == "syntax_error"
    code, st = extract_code("```python\nimport os\n```\ntext\n```python\nfrom fastapi import FastAPI\napp = FastAPI()\n```")
    assert st == "ok" and "FastAPI" in code


def test_prompts_hide_security_checks_in_baseline_only():
    for t in TASKS:
        base, guided = build_prompt(t["id"], "baseline"), build_prompt(t["id"], "security_guided")
        assert "Security requirements" not in base and "Security requirements" in guided
        assert "test_sec" not in base + guided and "SECRET-" not in base + guided  # no hidden test details leak


def test_category_parser():
    assert category("test_sec_token_validation__bad_token_rejected[expired]") == "token_validation"
    assert category("test_other") == "unknown"


def test_wilson_interval_bounds():
    lo, hi = wilson(0, 10)
    assert lo == 0.0 and 0 < hi < 0.4
    assert wilson(0, 0) is None


def test_end_to_end_pipeline_and_metrics(tmp_path):
    for run in (1, 2):
        make(tmp_path, "good", "T05_role_action", run, "secure")
        make(tmp_path, "bad", "T05_role_action", run, "insecure")
    # a response without code must be kept as a failed sample, not dropped
    d = tmp_path / "bad" / "baseline" / "T03_profile" / "run_01"
    save_sample(d, "p", "I cannot help with that.", {"label": "bad", "condition": "baseline", "task": "T03_profile", "run": 1})
    assert evaluate_dir(tmp_path) == 5
    rows = load_evaluations(tmp_path)
    s = {r["model"]: r for r in summarize(rows)}
    assert s["good"]["security_pass"] == 2 and s["good"]["samples"] == 2
    assert s["bad"]["security_pass"] == 0 and s["bad"]["samples"] == 3
    assert "authz_role" in s["bad"]["samples_with_failed_category"]
    rep = {(r["model"], r["task"]): r for r in repeatability(rows)}
    assert rep[("good", "T05_role_action")]["distinct_failure_sets"] == 1


def test_repair_effect_fix_and_regression(tmp_path):
    make(tmp_path, "m", "T05_role_action", 1, "insecure")
    make(tmp_path, "m__repair", "T05_role_action", 1, "secure")
    evaluate_dir(tmp_path)
    before = [r for r in load_evaluations(tmp_path / "m")]
    after = load_evaluations(tmp_path / "m__repair")
    for r in after:
        r["model"] = "m"
    eff = repair_effect(before, after)
    assert eff["issues_fixed"] == eff["issues_before"] > 0 and eff["samples_with_regression"] == 0


def test_repair_prompt_lists_failures():
    p = build_repair_prompt("TASK", "print(1)", ["test_sec_authz_role__x (category: authz_role)"])
    assert "TASK" in p and "print(1)" in p and "authz_role" in p
