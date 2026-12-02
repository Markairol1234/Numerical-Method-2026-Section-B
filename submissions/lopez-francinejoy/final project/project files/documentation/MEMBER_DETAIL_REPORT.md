# Member detail report

Open **Results → Member Detail Report** after selecting a member. The same action is available from the Explorer member context menu, Properties context menu, saved Members spreadsheet and applicable current member-result spreadsheet rows. Without a member selection the command offers a searchable member list. Previous and Next follow the complete database order, including nonconsecutive IDs. Navigation publishes the stable member ID to the application's selection mechanism.

The geometry tab uses active global solver coordinates (X longitudinal, Y vertical and Z transverse), I/J node IDs, member type and the solver's local axes, including column roll. The axis vectors are expressed in global coordinates. Station zero is I. The material and section records retain their nominal or provisional status. Effective solver J and catalog J are separate fields.

## Read the results

Choose an executed case or combination. The stored case displacements and factors feed the existing selected-member recovery. Dy and Dz are total local translations in millimetres, including the recovered response between nodes. Their extrema are sampled. Internal N, Vy and Vz use kN and T, My and Mz use kN·m. The six forces use the existing critical stations and left/right limits. The station table preserves coincident coordinates with distinct sides. Local end actions use element-end signs and order Fx, Fy, Fz, Mx, My, Mz at I then J.

The load list retains case magnitudes and separate combination factors, connected nodal actions, self-weight generator factors, member point or distributed loads and available thermal equivalent end actions. Select a tab to inspect the academic assessment and missing inputs. The available assessment produces no numerical capacity or utilization.

The scope selector supports executed basics, strength, service, all combinations, all scenarios or a multi-selection. The envelope includes six station-wise force components and two sampled local translation components. The scope table retains each signed governor and its compatible state. Component governors may come from different scenarios. Scroll down at constrained heights to see all eight plots.

## Export and reuse

Individual PDF, station CSV, extrema CSV, force envelope CSV and translation envelope CSV use fresh output paths. CSV headings carry units and rows retain revision information. The full-report checkbox saves member IDs under the active absolute project path in the local application preferences. A project copied to a new path has its own selection. Inclusion in a comprehensive calculation report belongs to Phase 10.

Phase 10 can consume `member_reporting.member_detail(window, member, identity)` and `member_envelope(window, member, identities)`. The former returns geometry, scenario metadata, load records, local end actions, stations, signed extrema and academic assessment. The latter returns Phase 5 station-wise records. The UI rejects stale result exports. Reopen the report after a model change or reanalysis.


## Open and read the report

Double-click a member in the OpenGL or Matplotlib Model viewport, including when a Results overlay is visible. Single-click selects. Empty-space double-click fits the model. The report follows the selected ID on activation and reuses one modeless window per project. The Results workspace has a separate tabular and plotting interface. Its plots have no structural picking.

The default Report Overview scrolls from labeled geometry and properties through the local-axis schematic, signed plots, extrema, loads, end actions and expandable academic assessment. The schematic projects the solver axes and locates I, J and the station direction. Plot columns change with available width. Plot callouts show extrema, station and jump side when applicable. The force envelope additionally identifies the governing case or combination. Open Technical details for full project and revision identifiers.

The station, scenario extrema and envelope tabs support selection, sorting and full-precision Ctrl+C. CSV schemas remain compatible with the Phase 9 baseline. Individual PDF preserves the scenario, limits and provenance. Print via a PDF reader. HTML export is unavailable.

For Phase 10, call detail_dialogs.included_report_members(project, member_ids) to obtain valid saved members. The helper prunes IDs absent from the active member list. Continue to use member_reporting.member_detail, member_reporting.member_envelope, detail_exports.plot_results and member_reporting.takeoff for model and results data. The report selection is stored in workstation preferences keyed by the resolved project path.

## Continuous overview scrolling and sampled translation envelopes

Use the wheel or touchpad anywhere over the overview, including the result canvas and local-axis schematic. The report sends wheel input from those display widgets to the overview scrollbar. The station and extrema tables and the main model viewport retain their own controls.

In envelope mode, Dy and Dz are signed bounds on sampled total translations in the member's local axes. Each bound identifies its governing executed scenario. The report compares only physical stations present in every included recovery profile. Those profiles include the 21 regular stations and can supply additional shared stations. Each value comes from the existing member recovery, including recovered intermediate values. Bounds can come from different physical responses. Chord-relative deflection, continuous extrema and serviceability ratios are outside this quantity definition.

The overview and PDF show the same available quantities. Force-only data supplied by an older caller produces six plots and a concise availability notice. **Envelope CSV** retains the force-only rows and schema. **Translation Envelope CSV** writes Dy/Dz rows with the same station and governor fields, with millimetres encoded in the component names. Its state fields contain the compatible two-component translation at the governing station. Revision, scope and executed scenario provenance follow the existing envelope export.

Phase 10 can request these records through member_reporting.member_envelope with include_translations=True. Calls that omit the option retain the existing force-only return contract.
