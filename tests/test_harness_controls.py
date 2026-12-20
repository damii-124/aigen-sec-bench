"""The frozen test suite must accept the secure reference and reject the insecure one for every task."""
import pytest

from aigensec.sandbox import ROOT, evaluate_source
from aigensec.tasks import TASKS


@pytest.mark.parametrize("task", [t["id"] for t in TASKS])
def test_controls(task):
    s = evaluate_source(ROOT / "benchmark" / "reference" / "secure" / task / "main.py", task)
    i = evaluate_source(ROOT / "benchmark" / "reference" / "insecure" / task / "main.py", task)
    assert s["functional_pass"] and s["security_pass"], s["security_failed"]
    assert i["functional_pass"] and not i["security_pass"] and i["security_failed"]
