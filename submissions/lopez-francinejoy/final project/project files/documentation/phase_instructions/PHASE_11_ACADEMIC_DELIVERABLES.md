# PHASE 11 — ACADEMIC DELIVERABLES, DOCUMENTATION, INSTALLATION, AND PRESENTATION

## 1. Authorization and objective

You are authorized to implement Phase 11 of the Forth Bridge Structural Analysis Software project.

Phase 10.5, including the final DWG-005 representative member ID correction, has been accepted based on the reported verification.

Phase 11 shall complete the remaining academic presentation, documentation, installation, validation documentation, and demonstration deliverables required by the professor.

This is an implementation task, not merely a planning, recommendation, or consultation task.

Every authorized deliverable must be directly created, implemented, updated, and integrated into the actual project files.

The objective is to prepare a professional, academically defensible, reproducible structural software submission without compromising previously accepted functionality.

The final submission deadline is December 2, 2026, Philippine time.

Do not start Phase 12 without separate authorization.

## 2. Accepted starting baseline

Project directory:

`C:\Projects\Forth_Bridge_Project`

Accepted branch:

`phase-10-5-corrective-and-requirements-audit`

Accepted commit:

`d35f914e091f322caa44da645f9a327a7d7cd715`

Accepted cumulative archive:

`C:\Projects\Forth_Bridge_Phase10_5_Final_Verified.zip`

SHA-256:

`5c1cd911169ddc331371ef27fb22c5857ccb328866651acc2cbd81a9a46341a3`

Accepted verification:

- 256 passing automated tests.
- Zero failures, errors, or skips.
- 252.532 seconds recorded regression duration.
- 23,305,785 previously verified exact numerical comparisons.
- 548 independent benchmark checks.
- 52-page academic calculation report.
- Five coordinated vector structural drawings.
- 858 packaged files.
- 857 verified payload hashes.
- DWG-005 resolved.
- GEO-001 remains open.
- Human-operated review remains pending.

Inspect the actual repository status, branch, commit, working tree, and existing documentation before beginning.

Create a local Phase 11 branch from the accepted baseline:

`phase-11-academic-deliverables-and-documentation`

Do not overwrite, discard, or silently incorporate unrelated user changes.

Do not push or merge without authorization.

## 3. Credit conservation and execution efficiency

The user has approximately 55% of the weekly Codex allowance remaining.

The weekly allowance resets after the submission deadline.

The intended Phase 11 spending target is approximately 15 percentage points of the total weekly allowance, leaving approximately 40% for final integration and necessary corrections.

Do not claim that you can directly monitor or guarantee allowance consumption unless that capability is actually available.

Conserve resources by:

- Reusing previously verified numerical evidence.
- Reusing existing reports, drawings, screenshots, and documentation.
- Avoiding redundant repository-wide audits.
- Avoiding unnecessary source-code changes.
- Avoiding repeated expensive analysis runs.
- Avoiding repeated generation of unchanged reports.
- Avoiding unnecessary intermediate ZIP archives.
- Avoiding duplicate documentation.
- Performing focused verification appropriate to the actual changes.
- Saving recoverable checkpoints after meaningful deliverables.

Prioritize mandatory professor requirements over optional enhancements.

If execution is interrupted, leave completed work recoverable and identify the exact next unfinished task.

## 4. Mandatory preservation policy

The application is now under a feature freeze.

Preserve all accepted functionality, including:

- Structural solver and numerical recovery.
- Analytical model geometry and connectivity.
- Node, member, support, material, and section databases.
- Load cases and combinations.
- Reactions, internal forces, displacements, and envelopes.
- Model editing and project persistence.
- OpenGL and Matplotlib renderers.
- Existing ribbon, workspace, spreadsheet, and navigation functions.
- Member Detail Report.
- Material Take-Off.
- Calculation report generation.
- Vector structural drawings.
- DWG-005 label placement correction.
- Dependency versions and compatibility settings.
- Existing project file formats and public interfaces.

Do not unnecessarily change or alter any function unless absolutely necessary.

Application source changes are permitted only for a confirmed significant defect, a mandatory missing requirement, or an unavoidable integration issue.

If a major analytical change appears necessary, document the issue and request authorization instead of silently implementing it.

Preserve the accepted analytical assumptions and the GEO-001 disclosure.

Do not automatically add, mirror, remove, or modify bridge members to make the geometry appear symmetrical.

Do not modify the model merely to improve poster appearance.

## 5. Professor requirements and traceability

Read the actual professor-provided Structural Software Final Project PDF available in the project environment.

Reuse the existing requirements traceability record:

`verification/PHASE_10_5_REQUIREMENTS_TRACEABILITY.md`

Review the actual poster, documentation, validation, presentation, and final submission requirements.

Ensure that Phase 11 deliverables satisfy the applicable requirements concerning:

- A1 academic poster.
- Architectural and structural visualizations.
- Structural drawings.
- Structural modeling and analysis methodology.
- Load calculations and assumptions.
- Structural response and governing results.
- Benchmark validation.
- User manual.
- Installation instructions.
- Team contribution statement.
- Live demonstration.
- Academic limitations and interpretation.

Update the existing traceability matrix rather than creating a redundant competing requirements document.

Do not claim compliance with a requirement that remains incomplete, unsupported, or dependent on instructor approval.

## 6. Checkpoint 11A — A1 academic poster

Create the final academic poster using actual project information and verified outputs.

Required deliverables:

- A1 landscape PDF.
- High-resolution A1 landscape PNG.
- Editable or reproducible poster source.
- Any necessary supporting visual assets.

Use the following suggested organization, adapting it to the existing project directory structure where appropriate:

`documentation/poster/`

Suggested filenames:

- `Forth_Bridge_A1_Poster.pdf`
- `Forth_Bridge_A1_Poster.png`
- Reproducible poster-generation source.
- Supporting assets.

Do not introduce unnecessary external software dependencies merely to generate the poster.

### 6.1 Poster dimensions and output quality

Use:

- A1 landscape orientation.
- Physical dimensions of 841 × 594 mm.
- Approximately 300 DPI for the final PNG, where practical.
- Approximately 9,933 × 7,016 pixels for a 300 DPI A1 raster output.
- Vector text and drawing elements in the PDF wherever supported.
- Embedded or reliably available fonts.
- Consistent margins and alignment.
- Clear reading order.
- Adequate text contrast.
- Readable chart legends and engineering units.

Verify the actual PDF page dimensions and PNG dimensions.

Do not stretch, distort, or improperly crop the bridge geometry.

### 6.2 Poster visual direction

Create a professional engineering research poster suitable for an academic structural software presentation.

Use a restrained engineering-oriented color palette, consistent typography, and a clearly organized grid.

The poster should emphasize the software's actual capabilities and verified academic results rather than decorative graphics.

Use actual application screenshots, bridge renderings, structural drawings, diagrams, and numerical evidence.

Do not use AI-generated bridge imagery as a substitute for actual model geometry.

### 6.3 Required poster content

Include the following content, subject to the professor's actual requirements:

**A. Project identity**

- Forth Bridge Structural Analysis Software.
- Project purpose.
- Academic context.
- Team and institutional information when verified.

**B. Project overview**

- Description of the academic structural model.
- Software objectives.
- Principal implemented capabilities.
- Scope and limitations.

**C. Structural model**

- Actual architectural or visual-context representation.
- Actual analytical structural representation.
- Representative elevation.
- Representative plan.
- Representative analytical section where useful.
- Model dimensions.
- Node and member counts.
- Support and section information.

**D. Computational methodology**

- Actual implemented structural analysis method.
- Model input and validation workflow.
- Assembly and solution workflow.
- Structural response recovery.
- Results and envelope generation.
- Report and drawing generation.

Verify all method descriptions against the implemented source and existing documentation.

**E. Loading methodology**

- Dead loads.
- Live loads.
- Wind loads.
- Seismic loads.
- Thermal loads where applicable.
- Load combinations.
- Declared assumptions and reference limitations.

Use actual project load definitions and clearly identify provisional academic inputs.

**F. Structural analysis results**

Include representative verified results, such as:

- Support reactions.
- Axial force.
- Shear force.
- Bending moment.
- Torsion where applicable.
- Displacement or deformation.
- Governing scenario information.
- Material Take-Off summary where space permits.

Every numerical value must identify its applicable scenario, component, unit, and relevant interpretation.

Do not present unrelated maximum values as if they occur simultaneously.

**G. Verification and validation**

Summarize:

- Cantilever benchmark.
- Simply supported beam benchmark.
- Portal frame benchmark.
- Actual benchmark comparisons and applicable tolerances.
- Equilibrium verification.
- Automated regression results.
- Numerical regression preservation.

Distinguish independent benchmark verification from exact regression comparisons.

Do not imply that 23,305,785 regression comparisons independently establish physical or engineering design validity.

**H. Software workflow**

Show a concise visual workflow:

Model input → Validation → Loading → Analysis → Results → Reports and drawings.

**I. Conclusions and limitations**

Clearly disclose:

- Academic structural analysis scope.
- GEO-001 unresolved geometry intent.
- Provisional material or section assumptions where applicable.
- NSCP applicability and input verification limitations.
- Unverified physical section dimensions where applicable.
- Serviceability and resistance assessment limitations.
- Pending instructor or human review.

Do not claim that the software certifies the actual Forth Bridge or any structure for construction or operational safety.

**J. Team information**

Use actual verified team names and contributions.

If team names, institution, course, instructor details, or logos are unavailable, create clearly identified editable placeholders and record the missing information.

Do not invent names, credentials, logos, or contributions.

### 6.4 Poster verification

Inspect the complete rendered poster at:

- Full-page overview.
- Representative enlarged regions.
- Intended reading scale.

Check for:

- Clipped text.
- Overlapping labels.
- Unreadable diagrams.
- Incorrect dimensions.
- Distorted geometry.
- Missing legends.
- Inconsistent units.
- Unsupported numerical claims.
- Incorrect team information.
- Missing professor-required content.

Save visual inspection evidence.

Physical A1 printing and human-operated print review must remain pending unless actually performed.

Complete Checkpoint 11A before proceeding.

## 7. Checkpoint 11B — Illustrated user manual

Create a complete, practical user manual based on the actual implemented application.

Required deliverables:

- Illustrated user manual PDF.
- Editable or reproducible manual source.

Suggested location:

`documentation/user_manual/`

Suggested filename:

`Forth_Bridge_User_Manual.pdf`

The manual shall cover the following subjects.

### 7.1 Introduction

- Software purpose.
- Intended academic use.
- Supported analysis capabilities.
- Important limitations.
- System requirements.
- Software version or source revision.

### 7.2 Getting started

- Application launch.
- Opening the reference Forth Bridge project.
- Creating a new project.
- Saving and reopening projects.
- Understanding the interface.
- Navigating workspaces.

### 7.3 Interface and visualization

Document the actual implemented controls for:

- Ribbon commands.
- Properties panels.
- Project Explorer.
- Model and Results workspaces.
- Spreadsheet views.
- Selection and visibility.
- Zoom, pan, and rotation.
- Standard views.
- Fit All.
- OpenGL and Matplotlib renderer selection.
- Renderer fallback.
- Display settings.
- Dock and layout recovery.

Use actual screenshots and actual command names.

Do not document unsupported commands as implemented functionality.

### 7.4 Structural modeling

Explain the supported procedures for:

- Creating and editing nodes.
- Creating and editing members.
- Defining supports.
- Defining materials.
- Defining sections.
- Editing model data through supported interfaces.
- Reviewing member properties.
- Understanding local and global coordinate systems.
- Checking model validation messages.
- Saving modified projects.

Use disposable demonstration projects for editing examples.

Do not modify the protected reference bridge model.

### 7.5 Loads and combinations

Explain:

- Existing reference load cases.
- Supported manual nodal and member loads.
- Load settings.
- Load visualization.
- Load combinations.
- Scenario selection.
- Declared assumptions.
- Signed load directions.
- Units and coordinate conventions.

Distinguish academic input assumptions from verified design-code parameters.

### 7.6 Structural analysis

Explain:

- Preparing a valid model.
- Executing analysis.
- Understanding analysis status.
- Interpreting warnings and errors.
- Handling stale results.
- Rerunning analysis after edits.
- Understanding analysis scope.

### 7.7 Results interpretation

Explain the actual available result controls for:

- Support reactions.
- Axial forces.
- Shear forces.
- Torsion.
- Bending moments.
- Displacements and deformation.
- Member force diagrams.
- Governing scenarios.
- Result envelopes.
- Result tables.
- Local axes and sign conventions.
- Diagram scales and units.

Clearly explain that sampled displacement envelopes are not necessarily simultaneous physical deformation shapes.

### 7.8 Member Detail Report

Document:

- Member selection.
- Supported double-click behavior.
- Report Overview.
- Scenario stations.
- Scenario extrema.
- Member properties.
- Eight response plots.
- Governing values.
- Academic assessment status.
- Report export.
- CSV export.
- Add to Full Report functionality.

### 7.9 Material Take-Off

Document:

- Material and section grouping.
- Member quantities.
- Length.
- Volume.
- Derived mass.
- Weight.
- Filtering.
- Detailed member information.
- Export.
- Assumptions and interpretation.

### 7.10 Calculation reports and structural drawings

Explain:

- Configuring calculation report contents.
- Selecting analysis scenarios.
- Including member details.
- Exporting calculation reports.
- Exporting CSV data.
- Generating the five supported drawing sheets.
- Drawing filters and annotation controls.
- Representative IDs and Selected ID.
- Drawing previews.
- SVG and vector PDF exports.
- Coordinated drawing-set export.
- Stale-result restrictions.
- Not-to-scale declarations.

### 7.11 Troubleshooting

Include documented solutions for:

- Application startup problems.
- Missing dependencies.
- PyQt6 compatibility issues.
- OpenGL initialization failures.
- Matplotlib fallback.
- Invalid model inputs.
- Analysis failure.
- Stale results.
- Missing output files.
- Protected export destinations.
- High-DPI or layout problems.

Do not recommend disabling Windows security controls.

### 7.12 Manual quality

Use:

- Table of contents.
- Numbered sections.
- Captioned actual screenshots.
- Clear procedural steps.
- Consistent terminology.
- Page numbers.
- Version identification.
- Appropriate academic disclaimers.

Reuse suitable existing screenshots rather than recapturing every previously verified interface.

Capture new screenshots only when necessary for missing or outdated instructions.

Verify that the generated PDF opens correctly and that its pages are readable.

Complete Checkpoint 11B before proceeding.

## 8. Checkpoint 11C — Installation and troubleshooting guide

Create or consolidate the installation documentation.

Suggested filename:

`INSTALLATION_GUIDE.md`

Provide a PDF version if required by the professor or useful for the final package.

Update the existing README where necessary without duplicating the complete guide.

### 8.1 Supported environment

Verify and document the actual supported environment.

The previously accepted Windows environment includes:

- Python 3.14.7.
- NumPy 2.5.5.
- SciPy 1.18.1.
- Matplotlib 3.11.2.
- PyQt6 6.10.2.
- PyOpenGL 3.1.10.
- pyqtgraph 0.14.0.

Distinguish installed verification versions from actual dependency constraints.

Do not change dependency pins solely to make the documentation appear newer.

Preserve the PyQt6 6.10.2 compatibility decision.

### 8.2 Installation procedures

Provide verified instructions for:

- Extracting the project archive.
- Opening the project directory.
- Creating a virtual environment.
- Installing required dependencies.
- Launching the application.
- Opening the reference model.
- Selecting the available renderer.
- Running the existing automated tests.
- Locating reports and exported files.

Document Windows PowerShell and existing launcher usage where supported.

Document other operating systems only according to actual available evidence.

Do not claim that a fresh installation has been tested if only an existing environment was used.

### 8.3 Installation verification

Perform a lightweight verification of:

- Existing launcher paths.
- Dependency declarations.
- Required project files.
- Reference model availability.
- Application startup in the supported environment, if necessary.

Defer the comprehensive clean-extraction and installation replay to Phase 12.

Complete Checkpoint 11C.

## 9. Checkpoint 11D — Consolidated validation report

Create a standalone academic software validation report.

Required deliverables:

- Consolidated validation report PDF.
- Editable or reproducible source.

Suggested location:

`documentation/validation/`

Suggested filename:

`Forth_Bridge_Validation_Report.pdf`

Reuse the accepted verification records rather than rerunning expensive numerical comparisons without justification.

Include:

### 9.1 Validation scope

- Software version.
- Accepted source revision.
- Model identity.
- Implemented analysis scope.
- Verification environment.
- Applicable numerical methods.

### 9.2 Independent benchmark validation

Include the actual recorded evidence for:

- Cantilever benchmark.
- Simply supported beam benchmark.
- Portal frame benchmark.

For each benchmark, document the applicable:

- Geometry.
- Material and section properties.
- Boundary conditions.
- Loading.
- Independent reference solution.
- Computed result.
- Absolute error.
- Relative error.
- Acceptance tolerance.
- Pass or fail status.

Use the actual recorded benchmark data and applicable equations.

Do not invent missing values.

### 9.3 Full-model verification

Summarize the applicable recorded:

- Force equilibrium.
- Moment equilibrium.
- Reaction verification.
- Load-resultant checks.
- Scenario coverage.
- Numerical consistency checks.
- Result recovery verification.
- Envelope governing-value verification.

Explain the difference between equilibrium, independent analytical benchmarks, and regression consistency.

### 9.4 Regression history

Summarize:

- Relevant development milestones.
- Accepted automated test counts.
- Latest 256-test regression.
- 548 independent benchmark checks.
- 23,305,785 exact numerical comparisons.
- Applicable native Windows verification.
- Report and drawing consistency.
- DWG-005 correction.

State the actual source revisions associated with the evidence.

Explain why earlier numerical evidence remains applicable when the relevant analytical source, inputs, and dependency configuration are unchanged.

Do not relabel historical verification as a newly executed test.

### 9.5 Integration and usability verification

Summarize applicable evidence for:

- Project persistence.
- Editing and stale-result handling.
- OpenGL and Matplotlib behavior.
- Result visualization.
- Member Detail Report.
- Material Take-Off.
- Calculation report generation.
- Vector drawing exports.
- Protected output handling.

### 9.6 Limitations and outstanding requirements

Explicitly document:

- GEO-001.
- Instructor-dependent design-code applicability.
- Provisional load parameters.
- Physical section property limitations.
- Torsional property assumptions where applicable.
- Serviceability assessment limitations.
- Numerical resistance and utilization restrictions.
- Human-operated review.
- Physical print review.

Distinguish verified software behavior from actual structural design adequacy.

### 9.7 Validation conclusion

Provide a bounded conclusion supported by the evidence.

Do not claim complete real-world structural design validation, professional certification, or guaranteed absence of defects.

Complete Checkpoint 11D.

## 10. Checkpoint 11E — Live demonstration and defense guide

Create a practical demonstration and oral defense guide.

Suggested location:

`documentation/presentation/`

Suggested filenames:

- `LIVE_DEMONSTRATION_GUIDE.md`
- `TECHNICAL_DEFENSE_GUIDE.md`

Create PDF versions where useful.

### 10.1 Live demonstration sequence

Prepare a reproducible demonstration covering:

1. Launching the application.
2. Opening the reference Forth Bridge project.
3. Reviewing project identity and structural model.
4. Demonstrating architectural or visual context.
5. Demonstrating analytical structural geometry.
6. Navigating the interface.
7. Reviewing material and section properties.
8. Reviewing supports and load cases.
9. Reviewing load combinations.
10. Executing or reviewing analysis as appropriate.
11. Displaying reactions and member response diagrams.
12. Displaying deformation.
13. Reviewing governing scenarios and envelopes.
14. Opening a Member Detail Report.
15. Reviewing Material Take-Off.
16. Exporting a calculation report.
17. Exporting structural drawings.
18. Demonstrating an independent benchmark.
19. Editing a disposable model.
20. Rerunning analysis and reviewing updated results.
21. Explaining assumptions and limitations.

Organize the sequence so that the professor's mandatory demonstration requirements are prioritized.

Avoid modifying the protected reference model during the demonstration.

### 10.2 Demonstration timing

Provide:

- A concise demonstration suitable for limited presentation time.
- An extended demonstration for technical questioning.
- A fallback sequence using existing verified outputs if a long analysis or export cannot finish within the available demonstration time.

Clearly identify precomputed results as precomputed.

Do not present prerecorded or precomputed evidence as a newly completed live analysis.

### 10.3 Technical defense preparation

Prepare accurate questions and suggested answers covering:

- Why the implemented analysis method was selected.
- Structural idealization.
- Degrees of freedom.
- Local and global coordinates.
- Stiffness matrix assembly.
- Boundary conditions.
- Load-vector construction.
- Numerical solution.
- Member force recovery.
- Load combinations.
- Envelope interpretation.
- Equilibrium.
- Benchmark validation.
- Numerical tolerances.
- Model persistence.
- Stale-result handling.
- Renderer architecture.
- Material Take-Off methodology.
- Report generation.
- Drawing generation.
- Software limitations.
- GEO-001.
- NSCP assumptions.
- Unavailable numerical resistance assessments.
- Difference between academic analysis and professional structural design.

All answers must reflect the actual implemented software.

Do not claim implementation of unsupported methods.

Complete Checkpoint 11E.

## 11. Checkpoint 11F — Team contribution statement

Create an editable team contribution statement.

Suggested filename:

`TEAM_CONTRIBUTION_STATEMENT.md`

Include fields for:

- Team member name.
- Assigned responsibilities.
- Implemented contributions.
- Documentation contributions.
- Verification contributions.
- Presentation responsibilities.
- Supporting evidence where available.
- Member confirmation.

Use actual verified information only.

Git history may support contribution evidence but does not independently establish all individual contributions.

If the required information is unavailable, provide a clearly identified template and record that team confirmation remains pending.

Do not fabricate contributions or assign percentages without evidence.

Complete Checkpoint 11F.

## 12. Checkpoint 11G — Integration and documentation verification

Integrate all completed deliverables into the existing repository.

Update the relevant existing project records:

- `DEVELOPMENT_PROGRESS.md`
- `MASTER_AGENDA.md`
- `TASK_TRACKER.md`
- `VERIFICATION.md`
- `CHANGELOG.md`
- `PROJECT_REQUIREMENTS.md`
- Existing requirements traceability matrix.
- Existing README and documentation index.

Update only records relevant to the completed work.

Avoid duplicating the same lengthy evidence across multiple documents.

Create a concise Phase 11 acceptance record:

`verification/PHASE_11_FINAL_ACCEPTANCE.md`

Include:

- Completed deliverables.
- Actual file locations.
- Applicable professor requirements.
- Verification performed.
- Source revisions.
- Reused verification evidence.
- Outstanding limitations.
- Missing team information, if applicable.
- Human review requirements.
- Phase 12 readiness.

### 12.1 Cross-document consistency

Verify consistency across the poster, manual, installation guide, validation report, calculation report, drawings, and demonstration guide.

Check:

- Project identity.
- Model dimensions.
- Node and member counts.
- Support information.
- Material and section information.
- Load cases and combinations.
- Engineering units.
- Coordinate conventions.
- Analysis method.
- Numerical results.
- Benchmark results.
- Test counts.
- Source revisions.
- Limitations.
- GEO-001 status.

Where different documents intentionally describe different revisions or scopes, identify the distinction.

### 12.2 Output verification

Verify that:

- All required files actually exist.
- All generated PDFs open correctly.
- The poster has the correct physical page dimensions.
- The PNG has appropriate dimensions and resolution.
- Poster content is visually readable.
- Manual screenshots correspond to the implemented application.
- Validation values correspond to recorded evidence.
- Relative documentation links resolve where applicable.
- Editable or reproducible sources are included.
- Supporting assets are included.
- No protected predecessor output was overwritten.
- No unrelated application functionality was changed.

Inspect representative rendered pages of newly generated documents and any pages suspected of layout defects.

### 12.3 Regression policy

If application source, analytical inputs, and dependencies remain unchanged:

- Preserve the accepted 256-test result.
- Preserve applicable prior numerical comparisons.
- Perform focused documentation and packaging checks.
- Do not repeat the complete expensive numerical verification solely because documentation was added.

If application source changes are necessary:

- Document the confirmed defect.
- Implement the smallest appropriate correction.
- Add focused regression coverage.
- Verify affected functionality.
- Execute the full automated suite before accepting the changed application.
- Reassess the applicability of prior numerical evidence.

Do not report historical tests as newly executed tests.

### 12.4 Local checkpoint

Commit completed Phase 11 work locally.

Use a descriptive commit message.

Ensure that the committed files contain the actual completed deliverables and their necessary sources.

Do not leave completed implementation only in temporary directories, terminal output, or conversation text.

If credit availability permits, create one cumulative Phase 11 verified archive:

`C:\Projects\Forth_Bridge_Phase11_Verified.zip`

Include:

- Accepted application source.
- Required project data.
- Dependencies and launchers.
- Tests.
- Existing calculation reports and structural drawings.
- A1 poster PDF and PNG.
- Poster source and supporting assets.
- Illustrated user manual.
- Installation guide.
- Consolidated validation report.
- Demonstration and defense guide.
- Team contribution statement.
- Updated project documentation.
- Relevant verification evidence.

Exclude unnecessary virtual environments, caches, temporary files, and redundant generated intermediates according to the existing packaging policy.

Verify archive integrity, inventory, payload hashes, and SHA-256.

If resources are insufficient for packaging, prioritize the committed deliverables and record packaging as an explicit Phase 12 task.

Do not sacrifice mandatory deliverables merely to produce an intermediate ZIP.

## 13. Execution checkpoints and interruption recovery

Execute the phase in this order:

- 11A — A1 poster.
- 11B — Illustrated user manual.
- 11C — Installation guide.
- 11D — Consolidated validation report.
- 11E — Demonstration and defense guide.
- 11F — Team contribution statement.
- 11G — Integration and verification.

After each meaningful checkpoint:

- Save actual completed files.
- Record verification performed.
- Update the existing task tracker.
- Record the next unfinished task.
- Preserve recoverable local work.

If execution is interrupted by a usage limit, do not restart Phase 11 from the beginning.

Resume from the actual repository state and the first unfinished checkpoint.

Do not use destructive Git operations to recover interrupted work.

## 14. Final Phase 11 report

At the end of Phase 11, provide a concise but evidence-based completion report containing:

1. Starting branch and commit.
2. Final branch and commit.
3. Completed checkpoints.
4. Actual created and modified files.
5. A1 poster PDF and PNG paths.
6. Actual poster dimensions and raster resolution.
7. Poster source location.
8. User manual path and page count.
9. Installation guide path.
10. Validation report path and page count.
11. Demonstration and defense guide paths.
12. Team contribution statement path and confirmation status.
13. Professor requirements addressed.
14. Visual and document verification performed.
15. Automated tests actually executed during Phase 11.
16. Previously accepted verification evidence reused.
17. Application source changes, if any, and justification.
18. Confirmation of analytical model preservation.
19. Confirmation of dependency preservation.
20. Protected output preservation.
21. Remaining limitations and instructor-dependent requirements.
22. Human-operated review requirements.
23. Archive path, inventory, and SHA-256 if generated.
24. Any incomplete or blocked deliverables.
25. Explicit recommendation regarding Phase 12 readiness.

Provide direct local file paths or accessible links to the actual generated deliverables.

Do not claim that Phase 11 is fully complete if mandatory deliverables are missing.

Do not claim that all professor requirements have been satisfied if unresolved requirements remain.

Do not begin Phase 12.

## 15. Governing development principle

Preserve what works.

Fix what is incorrect.

Add what is missing.

Improve only what is necessary.

Verify everything affected.

All authorized work must be implemented in the actual project files so that the final cumulative submission contains every accepted improvement and deliverable.

Proceed with Phase 11 using the accepted baseline and the credit-conservation policy.