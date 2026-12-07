#!/usr/bin/env python3
"""Render optional host configuration without installing it."""
import argparse
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "infrastructure/monitoring/logrotate/ais.conf.in"
OUTPUT = ROOT / "runtime/host-config/ais-logrotate.conf"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    project = str(ROOT)
    if any(character in project for character in ('"', "\n", "\r")):
        raise ValueError("Project path cannot be safely rendered")
    rendered = TEMPLATE.read_text().replace("@PROJECT_DIR@", project)
    if "@PROJECT_DIR@" in rendered:
        raise ValueError("Unresolved project path placeholder")
    if not args.apply:
        print("Would render:", OUTPUT)
        print("No host configuration will be installed.")
        return
    OUTPUT.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    temporary = OUTPUT.with_suffix(".tmp")
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as stream:
        stream.write(rendered)
    temporary.replace(OUTPUT)
    print("Rendered:", OUTPUT)
    print("Review it before any separately authorized host installation.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        print("FAIL:", error, file=sys.stderr)
        raise SystemExit(1)
