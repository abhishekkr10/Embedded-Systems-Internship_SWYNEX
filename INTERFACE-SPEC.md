# Virtual sensor interface

One CSV row represents one simulated reading. Use UTF-8 CSV with this exact header and at least one data row.

```csv
sample_id,timestamp,sensor,value,threshold,status
SAMPLE-0001,2026-01-01T08:00:00Z,voltage,42,60,open
```

| Field | Type | Validation |
| --- | --- | --- |
| sample_id | Text | Match SAMPLE- followed by four ASCII digits. IDs must be unique within the file. |
| timestamp | UTC timestamp | Use YYYY-MM-DDTHH:MM:SSZ with a valid calendar date and time. |
| sensor | Text enum | voltage, current, or temperature. Match case exactly. |
| value | Decimal | Finite decimal with optional sign and fractional part, such as 42 or -3.5. |
| threshold | Decimal | Same format and unit as value. |
| status | Text enum | open, pending, or closed. Preserve the supplied status as metadata. |

| Sensor | Unit of value and threshold |
| --- | --- |
| voltage | V (volts) |
| current | A (amperes) |
| temperature | degC (degrees Celsius) |

The supplied dictionary describes the readings as fictional and does not specify physical units. The unit mapping and format constraints are assumptions for this simulation. No hardware operating ranges are asserted. Status is independent of the threshold comparison.

All six fields are required. Reject empty files, header-only files, wrong headers, rows with the wrong field count, and rows with missing or invalid fields. Preserve the original text of valid fields. On success the validator can export a derived CSV that appends `unit`. That derived column is output metadata and is excluded from the six-field input schema.
