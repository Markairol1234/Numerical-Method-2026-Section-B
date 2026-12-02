# Result envelopes

Open Results > Result Envelopes after solving. Select basic cases, executed LRFD or ASD definitions, all executed combinations, all executed scenarios, or explicit case/combination IDs. LRFD and ASD are the existing academic classifications. The table previews up to 300 records and filters by exact entity. CSV exports all rows. Each component has signed minimum, signed maximum and signed maximum-absolute records. Repeated ties retain the first sorted scenario and station. The complete compatible component vector comes from the same record.

The member-wide force table uses endpoints, analytical transverse-shear roots and exact one-sided point-load states. Deflection and displacement extrema are sampled at recovered member stations. A station-wise member request compares the union of physical coordinates and both sides in every scenario. This mode is selected-member only. The compatible-state lookup also accepts a recovered profile plus its exact physical coordinate and side.

The envelope CSV stores one extremum per row. Columns identify scope, entity, component/units, signed value, magnitude, scenario type, stable ID, name, factors, physical and normalized station, side, compatible state, active project path, model and analysis hashes, current result validity and execution flag. The report summarizes the maximum-absolute entity for each component, including that entity's signed range. The envelope is not a simultaneous displaced structure.

## Background scope recovery and full-model station CSV

Compute selected scope runs a Qt worker over a copied analysis snapshot. The dialog reports scenario progress. Cancel is cooperative at scenario and CSV batch boundaries. A finished worker result is accepted only if the current model/load analysis revision still matches. Identical computations within the dialog can reuse the same revision, exact scenario set and selected member cache entry.

The station export button accepts a blank member field for all members or comma-separated member IDs. Each member's scenarios are evaluated at the same union of physical stations, including both sides of every point load. The writer emits min, max and signed maximum-absolute rows for each force component at each coordinate and side. It retains compact force inputs and streams one member at a time. Completion publishes the staged file only while current. Member/side, normalized station, factors, compatible state, scope and revision are present. Sampled deflection is an envelope of actual compatible displacement magnitudes, never a plotted combination of unrelated governing values.

Selected scenario companions preserve station, node, support and member action values and use the stable scenario ID and shared model/analysis revisions. The member-end companion gives raw local end actions, while station results give internal section forces. The legacy summary keeps its established layout.
