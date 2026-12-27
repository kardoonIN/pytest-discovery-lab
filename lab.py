"""Show how pytest resolves testpaths, using disposable test files."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def main():
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name, path in (("local", "checks"), ("package", "lib/checks"), ("other", "other")):
            folder = root / path
            folder.mkdir(parents=True)
            if name == "package":
                (folder / "__init__.py").touch()
            (folder / f"test_{name}.py").write_text("def test_ok(): pass\n", encoding="utf8")

        env = dict(os.environ, PYTHONPATH=str(root / "lib"), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
        for key in ("PYTEST_ADDOPTS", "PYTEST_PLUGINS"):
            env.pop(key, None)
        cases = [
            ("checks", [], "local"),
            ("checks", ["--pyargs"], "package"),
            ("checks", ["--pyargs", "other"], "other"),
            ("other", ["--pyargs"], "other"),
            ("chec*", [], "local"),
            ("chec*", ["--pyargs"], None),
        ]
        for paths, args, expected in cases:
            (root / "pytest.ini").write_text(f"[pytest]\ntestpaths = {paths}\n", encoding="utf8")
            run = subprocess.run(
                [sys.executable, "-m", "pytest", "--collect-only", "-q", *args],
                cwd=root, env=env, text=True, capture_output=True, timeout=30,
            )
            if expected is None:
                passed = run.returncode == 4 and "chec*" in run.stderr
            else:
                passed = (run.returncode == 0 and f"test_{expected}.py::test_ok" in run.stdout
                          and run.stdout.count("::test_ok") == 1)
            print(f"testpaths={paths:7} pytest {' '.join(args):16}", end=" ")
            if not passed:
                raise SystemExit(f"Unexpected collection result\n{run.stdout}\n{run.stderr}")
            print("->", expected or "expected wildcard lookup error")


if __name__ == "__main__":
    main()
