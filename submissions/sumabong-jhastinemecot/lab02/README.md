# Lab 02 — Reservoir Stage Analysis

**Student:** SUMABONG, JHASTINE MECOT  
**Section:** BSCE - 3H

## Input
`Data 01.xlsx` is the supplied workbook. The analysis reads the `Sensor Log` worksheet. It contains 288 valid readings sampled every 15 minutes.

**Data-quality correction:** the workbook's `Timestamp` column is inconsistent with its `Date` and `Time` columns. The script reconstructs timestamps as `Date + Time` and documents this choice in the run summary.

## Run
From this folder:

```bash
python -m pip install -r ../requirements.txt
python lab02_sumabong.py --input "Data 01.xlsx"
```

## Method
1. Load and validate the sensor log.
2. Compute first and second derivatives using three-point forward/backward differences at the endpoints and central differences for interior observations.
3. Fit a four-parameter logistic model with `scipy.optimize.curve_fit(method="lm")`. Initial estimates are derived from the measured data.
4. Calculate SSE, SST, R-squared, standard error, parameter standard errors, t-statistics, and p-values.
5. Integrate the fitted depth curve using adaptive quadrature and compare it with the trapezoidal rule.
6. Generate an HTML dashboard and reproducible CSV/PNG/TXT outputs.

## Outputs
- `lab02_sumabong.html` — self-contained interactive-free HTML report with embedded plots.
- `outputs/lab02_computed_results.csv` — timestamp, measured depth, derivatives, fitted depth, and residual for every reading.
- `outputs/lab02_summary.txt` — key numerical results and model statistics.
- `outputs/lab02_run_log.txt` — console run record.
- `outputs/01_sensor_log.png` through `05_area_under_curve.png` — five analysis figures.

The area unit is m·h (depth × time), not volume. No reservoir plan area or stage-storage relationship was supplied.
