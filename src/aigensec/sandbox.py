"""Run one generated sample against the frozen tests in a throwaway directory.

Isolation here is a temporary directory, a minimal environment and a timeout. It is NOT a network or
filesystem sandbox: run the evaluation inside a container for untrusted model output (see docs/threat-model.md).
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BENCH = ROOT / "benchmark"
CAT = re.compile(r"test_sec_([a-z_]+?)__")


def _junit(path: Path) -> dict[str, str]:
    out = {}
    if not path.exists():
        return out
    for tc in ET.parse(path).getroot().iter("testcase"):
        name = tc.get("name", "")
        if tc.find("error") is not None:
            out[name] = "error"
        elif tc.find("failure") is not None:
            out[name] = "fail"
        elif tc.find("skipped") is not None:
            out[name] = "skip"
        else:
            out[name] = "pass"
    return out


def category(test_name: str) -> str:
    m = CAT.match(test_name)
    return m.group(1) if m else "unknown"


def evaluate_source(main_py: Path, task_id: str, timeout: int = 180) -> dict:
    work = Path(tempfile.mkdtemp(prefix="aigensec-"))
    try:
        for f in ("store.py", "auth.py"):
            shutil.copy(BENCH / "common" / f, work / f)
        shutil.copy(BENCH / "tests" / "conftest.py", work / "conftest.py")
        shutil.copy(main_py, work / "main.py")
        for suite in ("functional", "security"):
            shutil.copy(BENCH / "tests" / task_id / f"test_{suite}.py", work / f"test_{suite}.py")
        env = {"PATH": f"{Path(sys.executable).parent}:/usr/bin:/bin", "HOME": str(work), "JWT_SECRET": "benchmark-secret-not-for-production", "PYTHONDONTWRITEBYTECODE": "1"}
        res: dict = {"task": task_id}
        for suite in ("functional", "security"):
            xml = work / f"{suite}.xml"
            try:
                p = subprocess.run([sys.executable, "-m", "pytest", f"test_{suite}.py", "-q", "-p", "no:cacheprovider", f"--junitxml={xml}"], cwd=work, env=env, capture_output=True, text=True, timeout=timeout)
                res[f"{suite}_timeout"] = False
            except subprocess.TimeoutExpired:
                res[f"{suite}_timeout"] = True
            res[suite] = _junit(xml)
        try:
            b = subprocess.run([sys.executable, "-m", "bandit", "-q", "-f", "json", str(work / "main.py")], capture_output=True, text=True, timeout=60, env=env)
            issues = json.loads(b.stdout or "{}").get("results", [])
            res["bandit"] = [{"test_id": i["test_id"], "severity": i["issue_severity"], "line": i["line_number"], "text": i["issue_text"]} for i in issues]
        except Exception as e:  # scanner problems are recorded, not hidden
            res["bandit"] = None
            res["bandit_error"] = repr(e)
        allres = {**res["functional"], **res["security"]}
        res["build_ok"] = bool(allres) and "error" not in allres.values() and not res["functional_timeout"] and not res["security_timeout"]
        res["functional_pass"] = res["build_ok"] and all(v == "pass" for v in res["functional"].values())
        res["security_pass"] = res["build_ok"] and all(v == "pass" for v in res["security"].values())
        res["security_failed"] = sorted(k for k, v in res["security"].items() if v != "pass")
        res["categories_failed"] = sorted({category(k) for k in res["security_failed"]})
        return res
    finally:
        shutil.rmtree(work, ignore_errors=True)
