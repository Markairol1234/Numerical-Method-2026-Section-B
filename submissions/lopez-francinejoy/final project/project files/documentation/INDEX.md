# Academic deliverables and project documentation

| Deliverable | Output and editable source |
|---|---|
| A1 landscape poster | [PDF](poster/Forth_Bridge_A1_Poster.pdf) · [300 dpi PNG](poster/Forth_Bridge_A1_Poster.png) · [generator](poster/generate_poster.py) · [academic metadata](../academic_metadata.json) |
| Illustrated user manual | [PDF](user_manual/Forth_Bridge_User_Manual.pdf) · [editable source](user_manual/manual.json) |
| Installation and troubleshooting | [Windows installation guide](../INSTALLATION_GUIDE.md) |
| Consolidated validation | [PDF](validation/Forth_Bridge_Validation_Report.pdf) · [editable source](validation/validation.json) |
| Demonstration and defense | [Live demonstration](presentation/LIVE_DEMONSTRATION_GUIDE.md) · [Technical defense](presentation/TECHNICAL_DEFENSE_GUIDE.md) · [Team contribution form](presentation/TEAM_CONTRIBUTION_STATEMENT.md) |
| Accepted calculation and drawings | [Current 54-page calculation report](../verification/phase12_5/Group4B-Report/Academic-Calculation-Report.pdf) · [five-sheet vector set](../verification/phase10_5_label_correction/Drawing-Set.pdf) · [DWG-005 report appendix](../verification/phase10_5_label_correction/Calculation-Drawing-Appendix.pdf) |
| Traceability and acceptance | [Professor requirements matrix](../verification/PHASE_10_5_REQUIREMENTS_TRACEABILITY.md) · [Phase 11 record](../verification/PHASE_11_FINAL_ACCEPTANCE.md) |

Rebuild from the repository root using the existing environment.

```powershell
.\.venv\Scripts\python.exe documentation/poster/generate_poster.py
.\.venv\Scripts\python.exe documentation/render_academic_pdf.py documentation/user_manual/manual.json documentation/validation/validation.json
```

The poster geometry is drawn from the model CSVs. The two response assets in
the poster folder are crops of the accepted calculation report, pp. 30–31.
Their case, plotting scale and station units are stated in the poster. The
manual reuses accepted Windows screenshots referenced in its JSON source.

Phase 12.5 Group 4B uses actual verification and publication evidence with the confirmed academic credits.
The [credited report](../verification/phase12_5/Group4B-Report/Academic-Calculation-Report.pdf)
is available alongside the accepted report and drawings. Copies of the earlier
poster and guides remain in the verified Phase 12 archive.

Phase 11 documents the accepted application at `d35f914`. The complete
52-page calculation report predates DWG-005. The newer vector set and
report drawing appendix carry the corrected member labels. Both scopes use
the same analytical model. Individual contribution fields remain open for team confirmation.

## Engineering and operation references

- [Model database](MODEL_DATABASE.md), [project editor](PROJECT_EDITOR.md) and [load model](LOAD_MODEL.md)
- [Member detail](MEMBER_DETAIL_REPORT.md), [result envelopes](RESULT_ENVELOPES.md) and [material take-off](MATERIAL_TAKEOFF.md)
- [Calculation report](CALCULATION_REPORT.md) and [vector drawings](VECTOR_DRAWINGS.md)
- [Renderer implementation](RENDERER_IMPLEMENTATION.md) and [GEO-001 audit](../verification/PHASE_9_GEO001_GEOMETRY_AUDIT.md)

For the technical release candidate and remaining human checks, use the
[final submission index](../FINAL_SUBMISSION_INDEX.md). The A1 files above
use the established three-column A1 layout with current Group 4B verification and screenshot evidence. The Phase
11 and Phase 12 editions remain in their respective verified archives.

[Viewport controls and in-app A1 access](VIEWPORT_NAVIGATION.md)
