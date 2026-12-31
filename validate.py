import argparse
import csv
from datetime import datetime
from pathlib import Path
import re
import sys

FIELDS = ("sample_id", "timestamp", "sensor", "value", "threshold", "status")
UNITS = {"voltage": "V", "current": "A", "temperature": "degC"}
STATUSES = {"open", "pending", "closed"}
SAMPLE_ID = re.compile(r"SAMPLE-[0-9]{4}")
TIMESTAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
DECIMAL = re.compile(r"[+-]?[0-9]+(?:\.[0-9]+)?")


def read_validated(path):
    records = []
    seen_ids = set()
    with path.open(encoding="utf-8", newline="") as source:
        reader = csv.reader(source, strict=True)
        header = next(reader, None)
        if header is None:
            raise ValueError("input file is empty")
        if tuple(header) != FIELDS:
            raise ValueError("expected header " + ",".join(FIELDS))

        for row in reader:
            location = f"line {reader.line_num}"
            if len(row) != len(FIELDS):
                raise ValueError(f"{location}: expected {len(FIELDS)} fields")
            for field, value in zip(FIELDS, row):
                if not value.strip():
                    raise ValueError(f"{location}: missing {field}")

            sample_id, timestamp, sensor, value, threshold, status = row
            if not SAMPLE_ID.fullmatch(sample_id):
                raise ValueError(f"{location}: invalid sample_id {sample_id!r}")
            if sample_id in seen_ids:
                raise ValueError(f"{location}: duplicate sample_id {sample_id!r}")
            try:
                if not TIMESTAMP.fullmatch(timestamp):
                    raise ValueError
                datetime.strptime(timestamp, "%Y-%m-%dT%H:%M:%SZ")
            except ValueError:
                raise ValueError(f"{location}: invalid UTC timestamp {timestamp!r}") from None
            if sensor not in UNITS:
                raise ValueError(f"{location}: unsupported sensor {sensor!r}")
            if not DECIMAL.fullmatch(value):
                raise ValueError(f"{location}: invalid value {value!r}")
            if not DECIMAL.fullmatch(threshold):
                raise ValueError(f"{location}: invalid threshold {threshold!r}")
            if status not in STATUSES:
                raise ValueError(f"{location}: invalid status {status!r}")

            seen_ids.add(sample_id)
            records.append([*row, UNITS[sensor]])

    if not records:
        raise ValueError("no data rows after header")
    return records


def main():
    parser = argparse.ArgumentParser(description="Validate virtual sensor readings.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        if args.output and args.output.resolve() == args.input.resolve():
            raise ValueError("output must be separate from the input")
        records = read_validated(args.input)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("w", encoding="utf-8", newline="") as output:
                writer = csv.writer(output)
                writer.writerow((*FIELDS, "unit"))
                writer.writerows(records)
    except (OSError, ValueError, csv.Error) as error:
        print(f"REJECT: {error}", file=sys.stderr)
        return 1
    print(f"ACCEPT: {len(records)} valid record(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
