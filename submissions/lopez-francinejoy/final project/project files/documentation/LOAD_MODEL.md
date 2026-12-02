# Load model

Global Y is vertical. Member point locations are fractions from end i. Loads use kN, kN/m, kN.m and degrees Celsius. The Loads tab can display and export physical application rows for the selected basic case or factor-weighted terms of a combination. The direction suffix and signed value both affect the global component.

C9 uses uniform temperature change on the modeled members, default +15 degrees Celsius. Its temperature change is saved with the active project and participates in the existing stale-results check. Thermal strain is alpha times temperature change. Equivalent axial pairs enter the solver. Heating/cooling colors indicate thermal input and do not convey member failure or reaction size.

The independent resultant CSV compares physical force and moment about the model origin against full nodal-equivalent force and moment before constraint condensation. C9 contributes no external mechanical force or moment. The combination CSV lists the provisional factors, default eligibility and isolated solve status.

## Manual assignments and combination execution

Open **Edit manual loads and combinations** in Loads or Combinations. The model data editor offers the same controls for drafts. The dialog edits validated JSON. Each manual case has a unique integer ID starting at 100, a name, and a nonempty list of assignments. Keep manual loads in their own cases. Use Nodal Force or Moment with integer node IDs and member assignments with IDs such as M1. Supply a positive value and a signed global direction. Point loads require a fraction between zero and one from end i. Exact duplicate applications within one case are rejected. Correct the original record to change its magnitude.

Each user combination has an independent ID starting at 100, a name and one nonzero signed factor per case. A negative factor reverses the linear model response. It does not establish physical reverse wind or seismic loading. Leave execution selection null for the default set, or enter an explicit array of combination IDs. An empty array executes basic cases only. Change or remove the related references when deleting an assignment, case, or combination. Generated cases and default factors are protected. Model-only projects use the selected manual cases and user combinations without inheriting the bridge generators.

Use **Validate and apply**, then **Run Analysis** to refresh displayed definitions and results, and **Save Project** for persistence. Save As stores an isolated copy. The report runs fresh against the current draft. It exports application, resultant, and combination-status CSVs. Nodal couples are listed in the table rather than shown as translational arrows. Full glyph parity remains in Phase 8.
