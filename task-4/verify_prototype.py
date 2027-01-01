import csv
from pathlib import Path
import subprocess
import sys

TASK = Path(__file__).resolve().parent
ROOT = TASK.parent
CASES = [
    ("T01", "Interface validation", ["run_validation.py"], "3/3 validation cases passed."),
    ("T02", "Practice replay", [
        "task-2/simulate.py", "task-2/inputs/practice-data.csv",
        "--output", "task-4/output/sensor-states.csv",
    ], "ACCEPT: 24 readings, 11 NORMAL, 13 ALERT | Task 2 baseline matches"),
    ("T03", "Firmware error handling and threshold boundary", [
        "task-2/run_validation.py",
    ], "4/4 validation cases passed."),
    ("T04", "Missing samples and range audit", ["task-3/run_tests.py"], "6/6 validation cases passed."),
]


def csv_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.reader(stream))


def main():
    (TASK / "evidence").mkdir(exist_ok=True)
    passed = 0
    with (TASK / "validation-results.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("test_id", "test_case", "expected", "observed", "pass_fail", "evidence"))
        for test_id, label, args, expected in CASES:
            result = subprocess.run([sys.executable, "-B", *args], cwd=ROOT, capture_output=True, text=True)
            output = (result.stdout + result.stderr).strip()
            observed = output.splitlines()[-1] if output else "(no output)"
            if test_id == "T02" and result.returncode == 0:
                matches = csv_rows(TASK / "output/sensor-states.csv") == csv_rows(
                    ROOT / "task-2/output/sensor-states.csv"
                )
                observed += " | Task 2 baseline " + ("matches" if matches else "differs")
            ok = result.returncode == 0 and observed == expected
            passed += ok
            status = "PASS" if ok else "FAIL"
            log = f"evidence/{test_id}.txt"
            (TASK / log).write_text(
                f"Command: python -B {' '.join(args)}\nExit code: {result.returncode}\n"
                f"Output:\n{output}\nExpected: {expected}\nObserved: {observed}\nResult: {status}\n",
                encoding="utf-8",
            )
            writer.writerow((test_id, label, f"exit 0 | {expected}",
                             f"exit {result.returncode} | {observed}", status, log))
    print(f"{passed}/{len(CASES)} prototype verification checks passed.")
    return 0 if passed == len(CASES) else 1


if __name__ == "__main__":
    sys.exit(main())
