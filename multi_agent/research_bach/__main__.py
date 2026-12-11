"""Command-line entry point for the BACH read-only CPU study."""

import argparse
import json
from pathlib import Path

from .study import run


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="New result directory")
    args = parser.parse_args()
    summary = run(args.out)
    print(json.dumps({k: v for k, v in summary.items() if k != "strata"}, indent=2))


if __name__ == "__main__":
    main()
