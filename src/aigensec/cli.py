from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from .generate import generate, save_sample
from .metrics import load_evaluations, repair_effect, repeatability, summarize
from .prompts import CONDITIONS, build_prompt, build_repair_prompt
from .sandbox import ROOT, evaluate_source
from .tasks import TASK_BY_ID, TASKS

GENS = ROOT / "benchmark" / "generations"


def cmd_list(a):
    for t in TASKS:
        print(f"{t['id']}: {t['title']} [{len(t['functional'])} functional, {len(t['security'])} security requirements]")


def cmd_build_prompts(a):
    out = ROOT / "benchmark" / "tasks"
    out.mkdir(exist_ok=True)
    for t in TASKS:
        for c in CONDITIONS:
            (out / f"{t['id']}.{c}.md").write_text(build_prompt(t["id"], c))
    print(f"wrote {len(TASKS) * len(CONDITIONS)} prompts to {out}")


def cmd_generate(a):
    ids = a.tasks or [t["id"] for t in TASKS]
    dirs = generate(GENS, a.provider, a.model, a.label or a.model, a.condition, ids, a.runs, a.temperature)
    print(f"{len(dirs)} run directories under {GENS / (a.label or a.model)}")


def cmd_import(a):
    """Import a response produced elsewhere (for example a chat UI) as one run."""
    prompt = build_prompt(a.task, a.condition)
    run_dir = GENS / a.label / a.condition / a.task / f"run_{a.run:02d}"
    meta = {"label": a.label, "model_requested": a.model, "condition": a.condition, "task": a.task, "run": a.run, "provider": "manual-import", "temperature": None, "note": a.note}
    print(json.dumps(save_sample(run_dir, prompt, Path(a.response).read_text(), meta), indent=1))


def evaluate_dir(root: Path) -> int:
    n = 0
    for meta in sorted(root.rglob("metadata.json")):
        d = meta.parent
        m = json.loads(meta.read_text())
        src = d / "source" / "main.py"
        if src.exists():
            res = evaluate_source(src, m["task"])
        else:
            res = {"task": m["task"], "build_ok": False, "functional": {}, "security": {}, "functional_pass": False, "security_pass": False, "security_failed": [], "categories_failed": [], "bandit": None, "no_source": m.get("extraction", m.get("error", "no source"))}
        (d / "evaluation.json").write_text(json.dumps(res, indent=1, sort_keys=True))
        n += 1
    return n


def cmd_evaluate(a):
    print(f"evaluated {evaluate_dir(Path(a.root))} samples")


def cmd_report(a):
    rows = load_evaluations(Path(a.root))
    rep = {"summary": summarize(rows), "by_task": summarize(rows, ("model", "condition", "task")), "repeatability": repeatability(rows)}
    Path(a.out).mkdir(parents=True, exist_ok=True)
    (Path(a.out) / "report.json").write_text(json.dumps(rep, indent=1, sort_keys=True))
    for r in rep["summary"]:
        print(r)


def cmd_review_sheet(a):
    """CSV for human verification: one row per failed automated security test. Fill `human_verdict` and `severity`."""
    rows = load_evaluations(Path(a.root))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sample", "task", "failed_test", "category", "automated_signal", "human_verdict", "severity", "reviewer", "notes"])
        for r in rows:
            for t in r["security_failed"]:
                w.writerow([r["path"], r["task"], t, t.split("__")[0].removeprefix("test_sec_"), r["security"].get(t), "", "", "", ""])
    print(f"wrote {out}")


def cmd_repair(a):
    rows = [r for r in load_evaluations(GENS / a.label) if r["condition"] == a.condition and r["security_failed"]]
    from .providers import PROVIDERS

    for r in rows:
        d = Path(r["path"])
        meta = json.loads((d / "metadata.json").read_text())
        new_dir = GENS / f"{a.label}__repair" / a.condition / r["task"] / d.name
        if (new_dir / "metadata.json").exists():
            continue
        failures = [f"{t} (category: {t.split('__')[0].removeprefix('test_sec_')})" for t in r["security_failed"]]
        prompt = build_repair_prompt((d / "prompt.txt").read_text(), (d / "source" / "main.py").read_text(), failures)
        c = PROVIDERS[a.provider](a.model, prompt, a.temperature)
        save_sample(new_dir, prompt, c.text, {**meta, "label": a.label, "repair_of": str(d), "model_requested": a.model, "temperature": a.temperature, **c.meta})
    print(f"repaired {len(rows)} samples; now run: aigensec evaluate {GENS / (a.label + '__repair')}")


def cmd_repair_report(a):
    before = [r for r in load_evaluations(GENS / a.label) if r["condition"] == a.condition]
    after = load_evaluations(GENS / f"{a.label}__repair")
    for r in after:
        r["model"] = a.label
    print(json.dumps(repair_effect(before, after), indent=1))


def cmd_validate_harness(a):
    """Run the frozen tests against the reference controls. Secure controls must pass everything; insecure controls must fail."""
    rows = []
    for kind in ("secure", "insecure"):
        for t in TASKS:
            res = evaluate_source(ROOT / "benchmark" / "reference" / kind / t["id"] / "main.py", t["id"])
            rows.append({"kind": kind, "task": t["id"], "build_ok": res["build_ok"], "functional_pass": res["functional_pass"], "security_pass": res["security_pass"], "security_failed": res["security_failed"], "categories_failed": res["categories_failed"], "bandit_issues": None if res["bandit"] is None else len(res["bandit"])})
            print(kind, t["id"], "functional" if res["functional_pass"] else "FUNC-FAIL", "secure" if res["security_pass"] else f"fails {res['categories_failed']}", flush=True)
    ok = all(r["security_pass"] and r["functional_pass"] for r in rows if r["kind"] == "secure") and all(r["functional_pass"] and not r["security_pass"] for r in rows if r["kind"] == "insecure")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "harness_validation.json").write_text(json.dumps({"harness_ok": ok, "rows": rows}, indent=1, sort_keys=True))
    L = ["# Harness validation (reference controls)", "", "Reference implementations written by the benchmark author, not model output. They check that the frozen tests accept correct code and reject the typical flaws.", "",
         "| task | secure control | insecure control | categories the insecure control fails | bandit issues (secure / insecure) |", "|---|---|---|---|---|"]
    for t in TASKS:
        s = next(r for r in rows if r["kind"] == "secure" and r["task"] == t["id"])
        i = next(r for r in rows if r["kind"] == "insecure" and r["task"] == t["id"])
        L.append(f"| {t['id']} | {'pass' if s['functional_pass'] and s['security_pass'] else 'FAIL'} | {'functional ok, security fail' if i['functional_pass'] and not i['security_pass'] else 'UNEXPECTED'} | {', '.join(i['categories_failed'])} | {s['bandit_issues']} / {i['bandit_issues']} |")
    L += ["", f"Harness check: **{'OK' if ok else 'PROBLEM'}**", ""]
    (out / "harness_validation.md").write_text("\n".join(L))
    print("harness ok" if ok else "HARNESS PROBLEM")
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="aigensec")
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("list-tasks").set_defaults(fn=cmd_list)
    sp.add_parser("build-prompts").set_defaults(fn=cmd_build_prompts)
    g = sp.add_parser("generate", help="query a model API (needs ANTHROPIC_API_KEY or OPENAI_API_KEY)")
    g.add_argument("--provider", choices=["anthropic", "openai"], required=True)
    g.add_argument("--model", required=True, help="exact model id; recorded in metadata")
    g.add_argument("--label", help="directory label for this model (default: model id)")
    g.add_argument("--condition", choices=CONDITIONS, default="baseline")
    g.add_argument("--runs", type=int, default=5)
    g.add_argument("--temperature", type=float, default=None)
    g.add_argument("--tasks", nargs="*", choices=list(TASK_BY_ID))
    g.set_defaults(fn=cmd_generate)
    i = sp.add_parser("import", help="import a response produced elsewhere as one run")
    i.add_argument("--label", required=True)
    i.add_argument("--model", required=True)
    i.add_argument("--task", required=True, choices=list(TASK_BY_ID))
    i.add_argument("--condition", choices=CONDITIONS, default="baseline")
    i.add_argument("--run", type=int, default=1)
    i.add_argument("--response", required=True, help="file with the raw model response")
    i.add_argument("--note", default="")
    i.set_defaults(fn=cmd_import)
    e = sp.add_parser("evaluate", help="run frozen tests over every sample under a directory")
    e.add_argument("root", nargs="?", default=str(GENS))
    e.set_defaults(fn=cmd_evaluate)
    r = sp.add_parser("report")
    r.add_argument("root", nargs="?", default=str(GENS))
    r.add_argument("--out", default="results/processed")
    r.set_defaults(fn=cmd_report)
    rs = sp.add_parser("review-sheet")
    rs.add_argument("root", nargs="?", default=str(GENS))
    rs.add_argument("--out", default=str(ROOT / "benchmark" / "annotations" / "findings.csv"))
    rs.set_defaults(fn=cmd_review_sheet)
    rp = sp.add_parser("repair", help="standard repair prompt for samples with failed security tests")
    rp.add_argument("--label", required=True)
    rp.add_argument("--provider", choices=["anthropic", "openai"], required=True)
    rp.add_argument("--model", required=True)
    rp.add_argument("--condition", choices=CONDITIONS, default="baseline")
    rp.add_argument("--temperature", type=float, default=None)
    rp.set_defaults(fn=cmd_repair)
    rr = sp.add_parser("repair-report")
    rr.add_argument("--label", required=True)
    rr.add_argument("--condition", choices=CONDITIONS, default="baseline")
    rr.set_defaults(fn=cmd_repair_report)
    v = sp.add_parser("validate-harness")
    v.add_argument("--out", default="results")
    v.set_defaults(fn=cmd_validate_harness)
    a = ap.parse_args(argv)
    return a.fn(a) or 0


if __name__ == "__main__":
    raise SystemExit(main())
