# pytest discovery lab

Find tests that disappear when you change a pytest configuration, move files, or switch Python environments. Save two lists of test IDs, then compare them without parsing console output.

**[Try the browser demo](https://kardoonin.github.io/pytest-discovery-lab/)** · [Report a discovery problem](https://github.com/kardoonIN/pytest-discovery-lab/issues/new/choose)

Suppose CI collects 200 tests both times. One new test can hide the loss of another. Comparing IDs shows exactly what changed.

```text
- tests/test_auth.py::test_logout
+ tests/test_auth.py::test_reset
1 missing, 1 added
```

## Install in your project's virtual environment

Use Python 3.10 or newer with pytest 8 or 9. Install [pytest-discovery-lab from PyPI](https://pypi.org/project/pytest-discovery-lab/).

```sh
python -m pip install pytest-discovery-lab
pytest-discovery capture baseline.json
```

Run both captures from the project root. Leave out explicit paths to check changes to `testpaths`. If CI runs `pytest tests`, append `tests` to both capture commands to match CI instead.

```sh
pytest-discovery capture current.json
pytest-discovery compare baseline.json current.json
```

Each capture requires a fresh filename. Keep the original baseline until you have reviewed missing and renamed tests.

## Try it in this repository

Use Python 3.13 and pytest 9. In a fresh checkout, run these commands in PowerShell.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install "pytest>=9,<10"
.venv\Scripts\python discovery.py capture before.json test_discovery.py
.venv\Scripts\python discovery.py capture after.json test_discovery.py -k "not empty_collection"
.venv\Scripts\python discovery.py compare before.json after.json
```

On Linux and macOS, use `python3` and `.venv/bin/python`. The example deliberately excludes one test. Expect exit code 1 and this report.

```text
- test_discovery.py::test_empty_collection
1 missing, 0 added
```

## Check pull requests

Review the baseline for sensitive names before committing it. After installing the project and the tool in a fresh CI checkout, add these steps. A missing test fails the comparison even if every remaining test passes.

```yaml
- run: pytest-discovery capture current.json
- run: pytest-discovery compare baseline.json current.json
- run: python -m pytest tests
```

See [our workflow](.github/workflows/check.yml) for a working example. Update the baseline after reviewing intentional changes. Use separate baselines for environments that collect different tests.

Capture uses pytest collection. It imports test modules, plugins, and conftest files, so use trusted projects. Collection does not run test bodies in normal pytest operation. A successful empty collection saves an empty list. Keep snapshots private if test names or parameter values contain sensitive information.

| Compare exit code | Meaning |
| --- | --- |
| 0 | All baseline IDs are present. Additions are allowed. |
| 1 | At least one baseline ID is missing. |
| 2 | Invalid arguments, unreadable files, or invalid snapshot data. |

Order does not matter. Duplicate IDs count separately. Renamed tests appear as one missing and one added. This checks selection, not execution or test results.

## Why did pytest select different tests?

Run `python lab.py` for six isolated examples. With a local checks directory and an importable package of the same name, pytest can select different files when you add `--pyargs`. The examples use disposable directories.

## Contribute

Run `python -m pytest -q test_discovery.py` and `python lab.py` before submitting a change. For a bug report, include Python and pytest versions, the commands, and a minimal example with fictional names. Please omit private project files.

MIT licensed.
