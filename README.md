# SWYNEX Embedded Systems Internship

A simulated sensor monitor for voltage, current, and temperature readings. The project progresses from defining the CSV interface to replaying readings, testing missing or out-of-range data, and documenting the prototype.

| Task | What it covers | Validation |
| --- | --- | --- |
| 1. Define interfaces | [CSV fields, units, and validation rules](INTERFACE-SPEC.md) | [3/3 cases passed](validation-results.csv) |
| 2. Simulate firmware | [Replay readings and classify each sample against its threshold](task-2/README.md) | [4/4 cases passed](task-2/validation-results.csv) |
| 3. Test sensor logic | [Check missing samples, missing values, and range boundaries](task-3/README.md) | [6/6 cases passed](task-3/validation-results.csv) |
| 4. Document prototype | [Prototype design, demo, assumptions, and limitations](task-4/README.md) | [4/4 verification checks passed](task-4/validation-results.csv) |

## Run the project

Use Python 3.10 or newer. Run these commands from the repository root.

```sh
python -B run_validation.py
python -B task-2/simulate.py task-2/inputs/practice-data.csv --output task-2/output/sensor-states.csv
python -B task-2/run_validation.py
python -B task-3/run_tests.py
python -B task-4/verify_prototype.py
```

## Task 1 — Define interfaces

This simulated sensor monitor project defines a CSV interface for voltage, current, and temperature readings. See [the specification](INTERFACE-SPEC.md) for the field rules and assumed units.

### Reproduce the results

Use Python 3.10 or newer with its standard library. Run these commands from the repository root.

```text
python -B run_validation.py
python -B validate.py inputs/practice-data.csv --output output/validated-readings.csv
```

The first command runs the three cases and regenerates [validation-results.csv](validation-results.csv) and the logs under [evidence](evidence). The second validates all supplied records and writes a working output with the unit for each reading.

### Original-to-output workflow

1. Retain the supplied [practice CSV](inputs/practice-data.csv) and [data dictionary](inputs/data-dictionary.csv) in their original form.
2. Define the interface and record assumptions before processing the input.
3. Run the validator on the original CSV and export the [validated readings](output/validated-readings.csv). All six original field values are preserved. The output adds a unit column.
4. Compare the expected and observed outcomes for the original input and two clearly labeled synthetic cases. The synthetic cases use a header-only file and an unsupported sensor type.

Physical limits, calibration, hardware communication, and threshold-triggered firmware behavior are outside the scope of this interface exercise. The CSV tests verify the documented interface rules against the three supplied test scenarios.
