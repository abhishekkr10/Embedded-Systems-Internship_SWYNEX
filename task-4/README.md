# Task 4 — Document the sensor monitor prototype

The prototype replays simulated voltage, current, and temperature readings from CSV, assigns a threshold state to each sample, and provides test evidence for missing and out-of-range data.

## Design

| Stage | Input | Behavior and output |
| --- | --- | --- |
| Interface | `sample_id,timestamp,sensor,value,threshold,status` | [Task 1](../INTERFACE-SPEC.md) checks the six required fields, validates UTC timestamps and unique sample IDs, and maps sensors to V, A, or degC. |
| Firmware replay | Validated readings, in CSV order | [Task 2](../task-2/README.md) compares the reading and threshold as exact decimals. The state is `ALERT` at or above the threshold and `NORMAL` below it. Output retains the input fields and appends `unit` and `threshold_state`. |
| Test audit | Simulator diagnostics and emitted rows | [Task 3](../task-3/README.md) checks replay consistency, missing IDs, blank values, and readings outside the simulated range. |

## Reproduce the demonstration

Use Python 3.10 or later. No third-party Python packages are needed. Run from the repository root:

```sh
python -B run_validation.py
python -B task-2/simulate.py task-2/inputs/practice-data.csv --output task-4/output/sensor-states.csv
python -B task-2/run_validation.py
python -B task-3/run_tests.py
```

Run `python -B task-4/verify_prototype.py` to execute all four checks and regenerate the summary and logs.

The repository retains the original [fictional CSV](../task-2/inputs/practice-data.csv) and [data dictionary](../task-2/inputs/data-dictionary.csv). The simulator reads the CSV, validates the full batch, then writes a separate [working output](output/sensor-states.csv). The [validation summary](validation-results.csv) links to the captured reruns.

## Demonstration and validation

- **Normal run:** All 24 rows replayed in file order, yielding 11 `NORMAL` and 13 `ALERT`. For example, SAMPLE-0001 (42 V versus 60 V) is `NORMAL`, while SAMPLE-0003 (71 degC versus 56 degC) is `ALERT`. The reproduced output matches Task 2's saved baseline.
- **Missing input:** Header-only input and a blank required field are rejected before a fresh output is created. A well-formed batch missing SAMPLE-0003 still replays its available rows. The separate audit flags the missing ID.
- **Out-of-range input:** The audit flags 100.01 V and −0.01 degC, and accepts readings exactly at 0 and 100. These checks are independent of firmware threshold states. The firmware can still compute a threshold state for a well-formed out-of-range number.
- **Threshold equality:** The Task 2 boundary case produces `NORMAL`, `ALERT`, and `ALERT` for readings below, equal to, and above the threshold.

## Decisions and limitations

Units are simulation assumptions because the data dictionary does not provide physical units. Input `status` is preserved as metadata. The Task 3 audit uses a documented 0–100 inclusive test envelope in the reading's unit and expects SAMPLE-0001 through SAMPLE-0024 for this particular practice batch. The range does not represent hardware ratings.

The prototype runs on a desktop with finite CSV input. It has no physical sensor I/O, sampling timer, calibration, hysteresis, or alert delivery. Missing-ID detection depends on the known batch roster. Tests show the observed behavior of this simulation.
