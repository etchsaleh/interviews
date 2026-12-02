import json
import shutil
import subprocess
from pathlib import Path

import pytest

from drills import DRILLS
from problems import ALL_PROBLEMS

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_autocomplete_and_missing_imports(tmp_path):
    sols = tmp_path / "solutions.json"
    sols.write_text(json.dumps({p["id"]: p["solution"] for p in ALL_PROBLEMS + DRILLS}))
    out = subprocess.run(["node", str(ROOT / "tests/js/pycomplete_check.js"), str(sols)],
                         capture_output=True, text=True, timeout=60)
    assert out.stdout.strip() == "OK", out.stdout + out.stderr


def test_editor_pages_have_the_autocomplete_controls(client):
    for path in ["/problem/two-sum", "/playground", "/drills"]:
        page = client.get(path).get_data(as_text=True)
        assert "complete-toggle" in page and "imports-btn" in page and "pycomplete.js" in page, path
