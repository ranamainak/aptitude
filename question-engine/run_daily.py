#!/usr/bin/env python3
"""CLI entrypoint for the daily Bhajjoray Aptitude question-generation engine."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ENGINE_ROOT = Path(__file__).resolve().parent
if str(ENGINE_ROOT) not in sys.path:
    sys.path.insert(0, str(ENGINE_ROOT))

from engine.config import DIFFICULTIES
from engine.pipeline import run_daily_pipeline


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate daily dynamic aptitude question packs across all difficulties."
    )
    parser.add_argument(
        "--levels",
        default="all",
        help="Comma-separated difficulties or 'all' (kindergarten,easy,medium,hard,expert).",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=250,
        help="Target number of unique questions per difficulty pack (default: 250).",
    )
    parser.add_argument(
        "--output-dir",
        default="output",
        help="Directory where v2/ and legacy hard/expert JSON files are written.",
    )
    parser.add_argument(
        "--scripts-dir",
        default="generated_scripts",
        help="Directory storing validated daily LLM-authored Python scripts.",
    )
    parser.add_argument(
        "--history-file",
        default="history.json",
        help="Rolling archetype history JSON used to prevent daily repetition.",
    )
    parser.add_argument(
        "--date",
        default=None,
        help="Override ISO run date (YYYY-MM-DD).",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Skip calling the LLM container and build packs from evergreen + recent cached scripts.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.levels.strip().lower() == "all":
        levels = list(DIFFICULTIES)
    else:
        levels = [x.strip().lower() for x in args.levels.split(",") if x.strip()]
        invalid = [x for x in levels if x not in DIFFICULTIES]
        if invalid:
            print(f"ERROR: Unknown difficulty level(s): {invalid}. Valid: {DIFFICULTIES}", file=sys.stderr)
            return 2

    if args.count < 10:
        print("ERROR: --count must be at least 10.", file=sys.stderr)
        return 2

    report = run_daily_pipeline(
        levels=levels,
        count_per_level=args.count,
        output_dir=Path(args.output_dir),
        scripts_dir=Path(args.scripts_dir),
        history_file=Path(args.history_file),
        run_date=args.date,
        offline=args.offline,
    )
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
