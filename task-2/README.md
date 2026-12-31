# Task 2 — Simulate firmware

Replay virtual sensor readings from CSV and calculate a threshold state for each sample.

## Run locally

Use Python 3.10 or newer. No third-party packages are required. Run these commands from the `task-2` directory in the repository.

```sh
python -B simulate.py inputs/practice-data.csv --output output/sensor-states.csv
python -B run_validation.py
```

## Input to output

1. The supplied [practice input](inputs/practice-data.csv) and [data dictionary](inputs/data-dictionary.csv) are retained as provided. The data is fictional.
2. The simulator reuses the [Task 1 validator](../validate.py), including the [six-field interface and unit assumptions](../INTERFACE-SPEC.md). Once validated, rows act as virtual sensor reads in file order.
3. Compare each reading against its threshold using exact decimal arithmetic. A value equal to or higher than the threshold produces `ALERT`. A lower value produces `NORMAL`. This inclusive boundary is a simulation assumption.
4. Write a [new CSV](output/sensor-states.csv), preserving the six input fields and adding `unit` and `threshold_state`. The input `status` is carried through as metadata.
5. Review [expected and observed results](validation-results.csv) and the per-case [logs](evidence/). Files prefixed with `synthetic-` exercise empty input, an unsupported sensor, and the below/equal/above boundary.

Malformed or missing fields reject the batch with a diagnostic before any new output is written. Readings and thresholds are assumed to be in V, A, or degC according to the sensor. State is evaluated independently for each sample. This is file replay on a desktop, with no real sensor timing, hardware I/O, debounce, or hysteresis.
