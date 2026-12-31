import csv
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
CASES = [
    ("T01", "Normal input", "practice-data.csv",
     (0, "ACCEPT: 24 readings, 11 NORMAL, 13 ALERT",
      [f"SAMPLE-{i:04}" for i in (3, 4, 7, 8, 9, 12, 14, 15, 18, 19, 21, 23, 24)], True)),
    ("T02", "Missing or empty input", "synthetic-empty.csv",
     (1, "REJECT: no data rows after header", None, None)),
    ("T03", "Constraint violation", "synthetic-invalid.csv",
     (1, "REJECT: line 2: unsupported sensor 'humidity'", None, None)),
    ("T04", "Below, equal, and above threshold", "synthetic-boundary.csv",
     (0, "ACCEPT: 3 readings, 1 NORMAL, 2 ALERT", ["SAMPLE-9002", "SAMPLE-9003"], True)),
]


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def describe(result):
    code, message, alerts, preserved = result
    detail = ("no output produced" if alerts is None
              else f"alert IDs={','.join(alerts)}; input fields and units correct={preserved}")
    return f"exit {code} | {message} | {detail}"


def main():
    (ROOT / "evidence").mkdir(exist_ok=True)
    passed = 0
    with (ROOT / "validation-results.csv").open("w", encoding="utf-8", newline="") as report:
        writer = csv.writer(report)
        with (ROOT / "inputs/validation-template.csv").open(encoding="utf-8", newline="") as template:
            writer.writerow(next(csv.reader(template)))
        for test_id, label, filename, expected in CASES:
            source = Path("inputs") / filename
            with TemporaryDirectory() as folder:
                output = Path(folder) / "result.csv"
                command = [sys.executable, "-B", "simulate.py", source, "--output", output]
                result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
                message = (result.stdout + result.stderr).strip()
                alerts = preserved = None
                if output.exists():
                    output_rows = read_rows(output)
                    alerts = [row["sample_id"] for row in output_rows if row["threshold_state"] == "ALERT"]
                    units = {"voltage": "V", "current": "A", "temperature": "degC"}
                    expected_rows = [
                        dict(row, unit=units[row["sensor"]])
                        for row in read_rows(ROOT / source)
                    ]
                    actual_rows = [
                        {k: v for k, v in row.items() if k != "threshold_state"}
                        for row in output_rows
                    ]
                    preserved = actual_rows == expected_rows and all(
                        row["threshold_state"] in {"NORMAL", "ALERT"} for row in output_rows
                    )
                observed = (result.returncode, message, alerts, preserved)

            ok = expected == observed
            passed += ok
            evidence = f"evidence/{test_id}.txt"
            (ROOT / evidence).write_text(
                f"Command: python -B simulate.py {source.as_posix()} --output <temporary result.csv>\n"
                f"Expected: {describe(expected)}\n"
                f"Observed: {describe(observed)}\n"
                f"Result: {'PASS' if ok else 'FAIL'}\n", encoding="utf-8",
            )
            writer.writerow((test_id, label, describe(expected), describe(observed),
                             "PASS" if ok else "FAIL", evidence))
    print(f"{passed}/{len(CASES)} validation cases passed.")
    return 0 if passed == len(CASES) else 1


if __name__ == "__main__":
    sys.exit(main())
