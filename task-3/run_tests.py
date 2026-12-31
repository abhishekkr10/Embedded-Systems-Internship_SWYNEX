import csv
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from decimal import Decimal

ROOT = Path(__file__).resolve().parent
BASELINE = ROOT.parent / "task-2"
PRACTICE = ROOT / "inputs/practice-data.csv"
EXPECTED_IDS = {f"SAMPLE-{i:04}" for i in range(1, 25)}
MINIMUM = Decimal("0")
MAXIMUM = Decimal("100")


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        return reader.fieldnames, list(reader)


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def audit(rows):
    missing = sorted(EXPECTED_IDS - {row["sample_id"] for row in rows})
    outside = [
        f'{row["sample_id"]}={row["value"]} {row["unit"]}'
        for row in rows
        if not MINIMUM <= Decimal(row["value"]) <= MAXIMUM
    ]
    return f"missing={', '.join(missing) or 'none'}; out_of_range={', '.join(outside) or 'none'}"


def main():
    fields, rows = read_csv(PRACTICE)
    cases = [
        ("T01", "Normal input", PRACTICE,
         "exit 0 | ACCEPT: 24 readings, 11 NORMAL, 13 ALERT | missing=none; out_of_range=none | Task 2 output matches"),
        ("T02", "Empty input", "synthetic-empty.csv",
         "exit 1 | REJECT: no data rows after header | no output"),
        ("T03", "Out-of-range readings", "synthetic-out-of-range.csv",
         "exit 0 | ACCEPT: 24 readings, 11 NORMAL, 13 ALERT | missing=none; out_of_range=SAMPLE-0001=100.01 V, SAMPLE-0003=-0.01 degC"),
        ("T04", "Missing sample row", "synthetic-missing-sample.csv",
         "exit 0 | ACCEPT: 23 readings, 11 NORMAL, 12 ALERT | missing=SAMPLE-0003; out_of_range=none"),
        ("T05", "Missing reading value", "synthetic-missing-value.csv",
         "exit 1 | REJECT: line 2: missing value | no output"),
        ("T06", "Inclusive range boundaries", "synthetic-range-boundaries.csv",
         "exit 0 | ACCEPT: 24 readings, 10 NORMAL, 14 ALERT | missing=none; out_of_range=none"),
    ]
    evidence = ROOT / "evidence"
    evidence.mkdir(exist_ok=True)
    working_output = ROOT / "output"
    working_output.mkdir(exist_ok=True)
    fixture_dir = ROOT / "inputs"
    write_csv(fixture_dir / cases[1][2], fields, [])
    write_csv(fixture_dir / cases[2][2], fields,
              [dict(row, value={0: "100.01", 2: "-0.01"}.get(i, row["value"])) for i, row in enumerate(rows)])
    write_csv(fixture_dir / cases[3][2], fields,
              [row for row in rows if row["sample_id"] != "SAMPLE-0003"])
    write_csv(fixture_dir / cases[4][2], fields, [dict(rows[0], value=""), *rows[1:]])
    write_csv(fixture_dir / cases[5][2], fields,
              [dict(rows[0], value="100"), dict(rows[1], value="0"), *rows[2:]])

    passed = 0
    with (ROOT / "validation-results.csv").open("w", encoding="utf-8", newline="") as report:
        writer = csv.writer(report)
        with (fixture_dir / "validation-template.csv").open(encoding="utf-8", newline="") as template:
            writer.writerow(next(csv.reader(template)))
        for test_id, label, source, expected in cases:
            source = fixture_dir / source
            with TemporaryDirectory() as folder:
                output = Path(folder) / "states.csv"
                result = subprocess.run(
                    [sys.executable, "-B", str(BASELINE / "simulate.py"), str(source), "--output", str(output)],
                    capture_output=True, text=True,
                )
                message = (result.stdout + result.stderr).strip()
                observed = f"exit {result.returncode} | {message}"
                if output.exists():
                    output_fields, output_rows = read_csv(output)
                    observed += f" | {audit(output_rows)}"
                    if test_id == "T01":
                        write_csv(working_output / "practice-sensor-states.csv", output_fields, output_rows)
                        baseline = read_csv(BASELINE / "output/sensor-states.csv")
                        comparison = "matches" if (output_fields, output_rows) == baseline else "differs"
                        observed += f" | Task 2 output {comparison}"
                else:
                    observed += " | no output"

            ok = expected == observed
            passed += ok
            status = "PASS" if ok else "FAIL"
            log = evidence / f"{test_id}.txt"
            log.write_text(
                f"Input: inputs/{source.name}\nSimulator: ../task-2/simulate.py\n"
                f"Expected: {expected}\nObserved: {observed}\nResult: {status}\n",
                encoding="utf-8",
            )
            writer.writerow((test_id, label, expected, observed, status, f"evidence/{log.name}"))
            print(f"{test_id} {status} | {label}")

    print(f"{passed}/{len(cases)} validation cases passed.")
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())
