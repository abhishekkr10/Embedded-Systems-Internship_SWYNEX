# Task 3 — Test sensor logic

This suite runs the Task 2 firmware simulator on the supplied practice input and on five synthetic variations. It checks simulator diagnostics, output consistency with the previous task, missing sample IDs, and readings outside the test range.

## Reproduce

Use Python 3.10 or newer. From this directory, run:

```sh
python -B run_tests.py
```

The script preserves [practice-data.csv](inputs/practice-data.csv) as the original input, generates the synthetic CSVs, runs [the Task 2 simulator](../task-2/simulate.py) with fresh temporary outputs, and audits the emitted rows. It saves [the reproduced normal output](output/practice-sensor-states.csv), [test results](validation-results.csv) using the supplied template, and [case evidence](evidence/).

## Assumptions and findings

- The supplied replay batch expects SAMPLE-0001 through SAMPLE-0024. The audit detects absent IDs by comparing with that known set. It does not infer dropped samples in an arbitrary stream.
- The dataset guide supplies no operating ranges. Task 3 uses an inclusive 0–100 test envelope for the reading field in its mapped unit (V, A, or degC). These bounds are chosen for this fictional dataset and are not hardware ratings. Threshold state still uses the per-row threshold.
- Task 2 rejects a header-only CSV and an empty required value. It accepts a well-formed batch with a missing row or a numeric reading outside the Task 3 test range. The audit flags both conditions without inventing or replacing samples.
- Normal output is compared field-for-field against the saved Task 2 baseline. The suite tests file replay and does not measure hardware timing or calibration.
