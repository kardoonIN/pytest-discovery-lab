import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from discovery import main


def run(folder, *args):
    env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTEST_ADDOPTS="")
    return subprocess.run(
        [sys.executable, str(Path(__file__).with_name("discovery.py")), *args],
        cwd=folder, text=True, capture_output=True, timeout=30, env=env,
    )


def test_capture_and_compare(tmp_path):
    (tmp_path / "test_cart.py").write_text(
        "import pytest\n@pytest.mark.parametrize('n', [1, 2])\n"
        "def test_cart(n): raise AssertionError('must not run')\n",
        encoding="utf8",
    )
    for name, options in [("base", []), ("next", ["-k", "cart[1]"])]:
        result = run(tmp_path, "capture", name + ".json", *options)
        assert result.returncode == 0, result.stdout + result.stderr
    result = run(tmp_path, "compare", "base.json", "next.json")
    assert result.returncode == 1
    assert "- test_cart.py::test_cart[2]" in result.stdout
    assert "1 missing, 0 added" in result.stdout


def test_empty_collection(tmp_path):
    assert run(tmp_path, "capture", "empty.json").returncode == 0
    assert json.loads((tmp_path / "empty.json").read_text()) == []


def test_bad_collection(tmp_path):
    (tmp_path / "test_bad.py").write_text("raise ValueError()")
    assert run(tmp_path, "capture", "bad.json").returncode == 2
    assert not (tmp_path / "bad.json").exists()


def test_existing_file(tmp_path):
    path = tmp_path / "existing.json"
    path.write_text("keep")
    assert main(["capture", str(path)]) == 2
    assert path.read_text() == "keep"


@pytest.mark.parametrize("after,status", [
    (["b", "a", "a"], 0), (["a", "a", "b", "c"], 0),
    (["a", "b"], 1), ([], 1), ({"a": 1}, 2), ([None], 2),
])
def test_diff(tmp_path, after, status):
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    a.write_text(json.dumps(["a", "a", "b"]))
    b.write_text(json.dumps(after))
    assert main(["compare", str(a), str(b)]) == status
