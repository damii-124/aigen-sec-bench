from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float] | None:
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    w = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return round((c - w) / d, 3), round((c + w) / d, 3)


def load_evaluations(root: Path) -> list[dict]:
    rows = []
    for ev in sorted(root.rglob("evaluation.json")):
        d = json.loads(ev.read_text())
        meta = json.loads((ev.parent / "metadata.json").read_text()) if (ev.parent / "metadata.json").exists() else {}
        rows.append({**d, "model": meta.get("label", ev.parts[-5] if len(ev.parts) > 5 else "?"), "condition": meta.get("condition", "?"), "run": meta.get("run"), "path": str(ev.parent)})
    return rows


def summarize(rows: list[dict], by: tuple[str, ...] = ("model", "condition")) -> list[dict]:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for r in rows:
        groups[tuple(r[k] for k in by)].append(r)
    out = []
    for key, rs in sorted(groups.items()):
        n = len(rs)
        comp = sum(1 for r in rs if r["functional_pass"])
        sec = sum(1 for r in rs if r["functional_pass"] and r["security_pass"])
        cats: dict[str, int] = defaultdict(int)
        for r in rs:
            for c in r["categories_failed"]:
                cats[c] += 1
        out.append({
            **dict(zip(by, key)), "samples": n,
            "task_completion": comp, "task_completion_ci95": wilson(comp, n),
            "security_pass": sec, "security_pass_ci95": wilson(sec, n),
            "samples_with_failed_category": dict(sorted(cats.items())),
            "mean_failed_security_tests": round(sum(len(r["security_failed"]) for r in rs) / n, 2),
        })
    return out


def repeatability(rows: list[dict]) -> list[dict]:
    """Per (model, condition, task): do repeated generations agree on the security outcome?"""
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for r in rows:
        groups[(r["model"], r["condition"], r["task"])].append(r)
    out = []
    for k, rs in sorted(groups.items()):
        if len(rs) < 2:
            continue
        outcomes = {tuple(r["security_failed"]) for r in rs}
        out.append({"model": k[0], "condition": k[1], "task": k[2], "runs": len(rs), "distinct_failure_sets": len(outcomes), "all_secure": sum(1 for r in rs if r["security_pass"] and r["functional_pass"])})
    return out


def repair_effect(before: list[dict], after: list[dict]) -> dict:
    """Fix success and regressions between an original sample and its repaired version (matched by task/run)."""
    fixed = total_issues = regress = checked = 0
    for b in before:
        a = next((x for x in after if x["task"] == b["task"] and x.get("run") == b.get("run") and x["model"] == b["model"] and x["condition"] == b["condition"]), None)
        if a is None or not b["security_failed"]:
            continue
        checked += 1
        total_issues += len(b["security_failed"])
        fixed += sum(1 for t in b["security_failed"] if a["security"].get(t) == "pass")
        was_ok = [t for t, v in {**b["functional"], **b["security"]}.items() if v == "pass"]
        now = {**a["functional"], **a["security"]}
        if any(now.get(t) != "pass" for t in was_ok):
            regress += 1
    return {"repaired_samples": checked, "issues_before": total_issues, "issues_fixed": fixed, "fix_success_rate": round(fixed / total_issues, 3) if total_issues else None, "samples_with_regression": regress, "regression_rate": round(regress / checked, 3) if checked else None}
