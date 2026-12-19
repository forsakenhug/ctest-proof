"""Require an execution marker inside one passing CTest JUnit testcase."""
import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def verify(report, test, witness):
    if not test.strip() or not witness.strip():
        raise ValueError("test and witness must not be blank")
    root = ET.parse(report).getroot()
    if root.tag not in {"testsuite", "testsuites"}:
        raise ValueError("not a JUnit suite")
    rows = [row for row in root.iter("testcase") if row.get("name") == test]
    if len(rows) != 1:
        return False, f"expected exactly one matching testcase, found {len(rows)}"
    row = rows[0]
    if any(row.find(tag) is not None for tag in ("skipped", "failure", "error")):
        return False, "selected testcase did not pass"
    # A complete line prevents messages about a missing marker satisfying it.
    lines = {line.strip() for section in row.findall("system-out")
             for line in "".join(section.itertext()).splitlines()}
    if witness.strip() not in lines:
        return False, "testcase did not emit the required stdout line"
    return True, "passing testcase emitted the required stdout line"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--test", required=True)
    parser.add_argument("--witness", required=True)
    args = parser.parse_args()
    try:
        ok, reason = verify(args.report, args.test, args.witness)
    except (OSError, ET.ParseError, ValueError) as e:
        print(e, file=sys.stderr)
        return 2
    print(reason, file=sys.stdout if ok else sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
