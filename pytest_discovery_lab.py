"""Record and compare the tests selected by pytest."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile


class Collector:
    def __init__(self):
        self.ids = None

    def pytest_collection_finish(self, session):
        self.ids = [item.nodeid for item in session.items]


def capture(path, args):
    import pytest

    if path.suffix.lower() != ".json" or path.exists():
        raise ValueError("Choose a new .json file for the snapshot.")
    collector = Collector()
    status = pytest.main(["--collect-only", "-q", *args], plugins=[collector])
    if status not in (pytest.ExitCode.OK, pytest.ExitCode.NO_TESTS_COLLECTED):
        raise ValueError("Collection failed. Do not reuse a previous snapshot.")
    if collector.ids is None:
        raise ValueError("No collection took place.")
    with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temporary = Path(tmp.name)
    try:
        temporary.write_text(json.dumps(collector.ids, indent=2) + "\n", encoding="utf8")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    print(f"Saved {len(collector.ids)} tests to {path}")
    return 0


def read_snapshot(path):
    ids = json.loads(path.read_text(encoding="utf8"))
    if not isinstance(ids, list) or not all(isinstance(i, str) and i for i in ids):
        raise ValueError(f"{path} must contain a JSON array of test IDs.")
    return Counter(ids)


def compare(before, after):
    base, current = read_snapshot(before), read_snapshot(after)
    removed, added = base - current, current - base
    for marker, group in [("-", removed), ("+", added)]:
        for name in sorted(group.elements()):
            print(marker, name)
    print(f"{sum(removed.values())} missing, {sum(added.values())} added")
    return int(bool(removed))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    save = commands.add_parser("capture", help="collect from the current project")
    save.add_argument("snapshot", type=Path)
    save.add_argument("pytest_args", nargs=argparse.REMAINDER)
    diff = commands.add_parser("compare", help="report missing and new test IDs")
    diff.add_argument("before", type=Path)
    diff.add_argument("after", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "capture":
            return capture(args.snapshot, args.pytest_args)
        return compare(args.before, args.after)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
