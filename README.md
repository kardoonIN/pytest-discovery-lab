# pytest discovery lab

Why does pytest find a different test when you add --pyargs? Run six small experiments with a local checks folder and a same-named Python package on PYTHONPATH.

## Run on Windows with Python 3.13

    python -m venv .venv
    .venv\Scripts\python -m pip install "pytest>=9,<10"
    .venv\Scripts\python lab.py

On Linux or macOS, use python3 and .venv/bin/python instead.

The first row finds the local folder. The second prefers the importable package because --pyargs tries Python module lookup first. An explicit target overrides testpaths. If module lookup fails, pytest tries a literal path. That explains why the last row expects a lookup error for the wildcard.

The script collects dummy tests in a temporary directory and removes it afterward. It never runs your test suite. An unexpected result exits with a nonzero status.

Inspired by [pytest issue 6451](https://github.com/pytest-dev/pytest/issues/6451). Independent example created with OpenAI Codex (GPT-6).
