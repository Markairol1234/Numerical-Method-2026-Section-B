# STRUX — Forth Bridge User and Demonstration Guide

## Scope

This is a teaching model for a simplified three-dimensional, linear-elastic
Forth Bridge frame. It is not a bridge assessment or a design tool.

## Installation

Use Python 3.10 or later in a virtual environment. Install the dependencies
listed in `requirements.txt`; SciPy is required for sparse matrix assembly and
factorization.

The analysis model loads nodes, individual member assignments, six-DOF
supports, sections, materials, and visual context from `model_data`.
Use **File > Open Project** for a STRUX file or **File > Open Legacy Database
Folder** for a copied CSV database. Select
a member and use **Assign Selected Member** to save a catalog assignment,
or edit the copied CSVs and choose **Reopen Current Database**.
Use **Model Data → Reference Libraries** to search the supplied unit, RISA
material, and AISC shape references. These lookups are read-only and do not
change the active project or its analysis inputs.
See [model database documentation](documentation/MODEL_DATABASE.md). CSV coordinates are in metres and are remapped from file
(X, Y, Z) to solver (X, Z, Y), with solver Y vertical. Geometry, loads, and
analysis are implemented together in `bridge_core.py`.

## Run the application

From the project folder (the folder containing the Python scripts), run
`python bridge_app.py` or double-click `run_app.bat` on Windows. Use the
Model tab to inspect the bridge and the Loads tab to choose a bridge load case.
In Model View Settings, enable **Show Member Numbers** and choose **Material**
under Labeling to display assigned material designations; choose **By Material**
under Color Coding to color members by their assigned material.
Run the analysis before opening result tables or exporting case/combination
results. The current application export button saves result CSV data for the
selected analysis view.

## Regenerate deliverables

Run `python bridge_reports.py`. It validates the geometry,
solves all basic cases and combinations, checks equilibrium and vector
superposition, then writes reports, CSVs, an S-01 SVG drawing, an A1 PDF/PNG
poster, and `Forth_Bridge_Calculation_Report.pdf` to `forth_bridge_outputs`.

To refresh only the calculation PDF, run
`python forth_bridge_calculation_report.py`.

Set `FORTH_BRIDGE_PROJECT_TITLE` and `FORTH_BRIDGE_TEAM` before running the
generator to replace the poster title and team placeholder.

## Live demonstration workflow

1. Open the model and inspect the 861-node, 2008-member geometry and its 16
   pinned supports.
2. Select a bridge dead/live load case in the Loads tab and run analysis.
3. On the Loads tab, use the load parameter controls to edit deck dead load,
   railway live load, point load, CF_WIND, Cs, or the self-weight factor.
4. Rerun analysis; inspect reactions, member forces, and deflected shape.
5. Export current result CSV from the application, or rerun the generator to
   refresh all documented reports and sheets.

## Limitations to disclose

The model labels its material ASTM A709 and uses nominal Grade 50 strengths
(Fy = 345 MPa, Fu = 450 MPa) as a material basis only; verify the applicable
standard edition, product form, thickness-specific requirements, supplementary
requirements, and mill certificates before use. The 14 section groups, plate
thicknesses, other material constants, and teaching loads remain illustrative
assumptions. The
deck has no rigid in-plane diaphragm. A case 1 self-weight smoke solve checks
model stability at startup and reports candidate node IDs if a mechanism is
detected. The CSV geometry itself is conceptual/interpolated and is not a
verified bridge model. NSCP 2015-style factors have not been verified against
the printed code.
Approach spans, cables, staged construction, geometric nonlinearity, fatigue,
connections, member design checks, and real-bridge assessment are outside
scope. The drift value in the report is a deck horizontal-displacement ratio
proxy, not a building story drift check.


## Solver diagnostics

After analysis, the status bar summarizes global force and moment residuals and the scaled stiffness condition estimate. Failed runs invalidate old results. The generated analysis report includes global and joint equilibrium. See verification/PHASE_2_BENCHMARK_REPORT.md for benchmark reproduction and verification limits.


## Torsional property display

Select a member in Model to see catalog J, effective analysis J, the active convention and verification status. The original model's provisional analysis uses Iy + Iz. The results CSV has a companion .torsion.csv, and generated reports disclose both J values. See documentation/TORSIONAL_MODELING_ASSUMPTION.md.


## Project editing and persistence

Use **File > New Project**, **Open Project**, **Save Project**, or **Save As** to
work with portable `.strx` projects. Open a copy before experimenting with
bridge geometry. When the analysis window opens a saved edit, it starts a
fresh solver process. New model-only drafts have no bridge-load profile.
See the [project editor documentation](documentation/PROJECT_EDITOR.md) for
coordinates, warnings, and recovery.

## Manual loads and combinations

Use **Edit manual loads and combinations** on the Loads or Combinations tab. Choose **Validate and apply**, run analysis, and save the project. **Inspect applied loads** filters the selected case or combination and can export CSV. The calculation PDF includes companion exports. See documentation/LOAD_MODEL.md for editing syntax and units.
