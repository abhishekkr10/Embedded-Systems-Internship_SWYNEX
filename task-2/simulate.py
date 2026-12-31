import argparse
import csv
from decimal import Decimal
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validate import FIELDS, read_validated

OUTPUT_FIELDS = (*FIELDS, "unit", "threshold_state")


def simulate(readings):
    """Replay validated virtual readings in input order."""
    for reading in readings:
        value, threshold = map(Decimal, reading[3:5])
        state = "ALERT" if value >= threshold else "NORMAL"
        yield [*reading, state]


def main():
    parser = argparse.ArgumentParser(description="Replay virtual readings and evaluate thresholds.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.input.resolve() == args.output.resolve():
            raise ValueError("output must be separate from the input")
        # Validate the entire input before opening the output file.
        records = list(simulate(read_validated(args.input)))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(OUTPUT_FIELDS)
            writer.writerows(records)
    except (OSError, ValueError, csv.Error) as error:
        print(f"REJECT: {error}", file=sys.stderr)
        return 1

    alerts = sum(row[-1] == "ALERT" for row in records)
    print(f"ACCEPT: {len(records)} readings, {len(records) - alerts} NORMAL, {alerts} ALERT")
    return 0


if __name__ == "__main__":
    sys.exit(main())
