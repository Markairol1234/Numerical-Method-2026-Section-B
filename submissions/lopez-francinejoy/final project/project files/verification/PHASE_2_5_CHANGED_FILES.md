# Phase 2.5 file and function changes

| File and functions | Change and verification |
|---|---|
| bridge_core.py resolve_torsion, _torsion_properties, torsion_disclosure | Replaced an internal bare J selection with a validated traceable value shared by the solver and presentation surfaces. Dedicated tests cover legacy and catalog values, missing/invalid inputs and the effective GJ/L value. |
| bridge_core.py element_stiffness_global, _element_stiffness_for_torsion, FrameModel.__init__, _verify_torsion_snapshot, assemble_stiffness, _reduced_system_cached | Include convention in the element cache and associate a model with a resolved section snapshot. Reject configuration changes instead of reusing a stale model. Dedicated sensitivity test changes torsion without manual cache clearing, checks independent twist and then restores the original solve. Comprehensive bridge parity covers physical behavior unchanged. |
| bridge_app.py _show_detail, _export_results_csv | Expose distinct catalog and effective J with status. Keep original result schema and add an analysis-specific companion file. Dedicated method tests and controlled actual GUI verify result export and failed-analysis invalidation. |
| bridge_reports.py write_torsional_properties_csv, generate | Add companion metadata and active-model disclosure without changing existing catalog columns. Controlled report generation inspected actual text and CSVs. |
| forth_bridge_calculation_report.py _build_document | Separate catalog and effective J tables. Include convention, verification status and benchmark versus physical validation statement. Temporary report content was extracted and checked. |
| verification/render_phase_2_benchmarks.py make_pdf | Optional Phase 2.5 wording from the new authorization, retaining previous behavior by default. Updated PDF generated from rerun CSV and visually checked. |
| test_phase_2_5_torsion.py, verification/compare_phase_2_5.py | New focused tests and direct Phase 2 reference comparison, including existing joint and global diagnostics. |
| .gitattributes | Preserve the new validation PDF as binary. |
| documentation, verification, and project governance | Recorded exact authorization, physical evidence requirements, closeout decision, test evidence, numeric data, manual status and checksums. No prior verification outputs were rewritten. |

Original databases, geometry, historic exports, renderer code, dependencies and previous tests are unchanged.
