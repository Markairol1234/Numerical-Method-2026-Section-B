# Numerical Methods Portfolio — SUMABONG, JHASTINE MECOT

**Section:** BSCE - 3H  
**GitHub folder:** `sumabong-jhastinemecot`

This repository organizes the supplied Numerical Methods activities and the Rev. 1 structural-model visualization. The source topics and datasets are retained where available; code identifiers, output paths, and student metadata have been standardized.

## Repository structure

```text
sumabong-jhastinemecot/
├── README.md
├── requirements.txt
├── student_info.txt
├── lab00/
├── lab02/
│   └── prompts/
├── lab03/
│   └── outputs/
├── lab04/
│   └── outputs/
└── rev1/
    └── outputs/
```

## Setup

Use Python 3.10 or newer. From this folder, install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run each activity

### Lab 00 — Environment/platform check

```bash
cd lab00
python lab00_check_sumabong.py
```

The script reports Python/library versions, checks NumPy and SciPy calculations, and writes a platform-check plot.

### Lab 02 — Reservoir stage analysis

The supplied `Data 01(1).xlsx` workbook has been added to `lab02/` as `Data 01.xlsx`. The analysis reconstructs timestamps from the workbook Date and Time columns because its Timestamp column is inconsistent. Run:

```bash
cd lab02
python lab02_sumabong.py --input "Data 01.xlsx"
```

The workbook must contain the `Sensor Log` sheet and the expected Reading/Timestamp/Date/Time/Depth columns. The script generates a fresh HTML dashboard, detailed CSV results, a numerical summary, a run log, and five PNG plots in `lab02/outputs/`.

### Lab 03 — Linear regression

```bash
cd lab03
python lab03_sumabong.py
```

The script performs least-squares regression on the included annual CO₂ dataset and saves its plots in `lab03/outputs/`. The dataset is the same one supplied in the source script; verify its provenance and suitability against your instructor's activity sheet.

### Lab 04 — Series approximation

```bash
cd lab04
python lab04_sumabong.py
```

The script evaluates geometric and power series, Maclaurin and Taylor approximations, error comparisons, and saves three plots in `lab04/outputs/`.

### Rev. 1 — 3D cube model visualization

```bash
cd rev1
python rev1_sumabong.py
```

This is a geometry/support/local-axis visualization of the 6 m cube model. It is **not** a completed structural stiffness solver: it does not calculate global stiffness, displacements, reactions, or member forces. The visualization is saved in `rev1/outputs/`.

## Important validation notes

- Lab 02 uses the supplied 288-reading Excel workbook. The original Timestamp column is inconsistent with Date + Time, so the script reconstructs timestamps from those two fields and records the correction.
- Lab 03 uses the numerical observations embedded in the supplied source code. Confirm that the assignment permits this dataset.
- Rev. 1 is a model-visualization stage only; do not describe it as a full structural analysis solver.
- Review the activity instructions and run the scripts on your own computer before submission.
