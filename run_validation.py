import csv
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
CASES = (
    ("T01", "Normal input", "inputs/practice-data.csv", 0, "ACCEPT: 24 valid record(s)"),
    ("T02", "Missing or empty input", "inputs/synthetic-empty.csv", 1, "REJECT: no data rows after header"),
    ("T03", "Constraint violation", "inputs/synthetic-unsupported-sensor.csv", 1,
     "REJECT: line 2: unsupported sensor 'humidity'"),
)


def main():
    evidence_dir = ROOT / "evidence"
    evidence_dir.mkdir(exist_ok=True)
    passed = 0
    with (ROOT / "validation-results.csv").open("w", encoding="utf-8", newline="") as report:
        writer = csv.writer(report)
        writer.writerow(("test_id", "test_case", "expected", "observed", "pass_fail", "evidence"))
        for test_id, label, input_path, expected_code, expected_message in CASES:
            command = ["-B", "validate.py", input_path]
            result = subprocess.run(
                [sys.executable, *command], cwd=ROOT, capture_output=True, text=True
            )
            message = (result.stdout + result.stderr).strip()
            ok = (result.returncode, message) == (expected_code, expected_message)
            passed += int(ok)

            log = evidence_dir / f"{test_id}.txt"
            log.write_text(
                f"Command: python {' '.join(command)}\n"
                f"Exit code: {result.returncode}\n"
                f"Output:\n{message}\n",
                encoding="utf-8",
            )
            writer.writerow((
                test_id, label,
                f"exit {expected_code} | {expected_message}",
                f"exit {result.returncode} | {message}",
                "PASS" if ok else "FAIL",
                log.relative_to(ROOT).as_posix(),
            ))
    print(f"{passed}/{len(CASES)} validation cases passed.")
    return 0 if passed == len(CASES) else 1


if __name__ == "__main__":
    sys.exit(main())
