# Phase 2 defect regression review

| Defect or safeguard | Targeted evidence |
|---|---|
| Point-load station recovery | test_point_load_station_discontinuity verifies the signed jump at the specified station, continuous moment there, and the endpoint balance. No station redesign was introduced. |
| Combination cache reuse | test_superposition_and_combination_cache varies signed factors for the same ID, checks independent force/displacement and support/member superposition, and verifies returning a mutable copy does not poison the cache. |
| Diaphragm ordering | test_diaphragm_slave_input_order reverses slave order and checks identical displacements and joint balance. The unchanged default model has no diaphragm constraints. |
| Failed results shown as current | New dedicated GUI method regression checks clearing prior results, surfacing the reason and blocking export. The controlled actual window test checks result table invalidation. The model/database freshness checks still gate ordinary exports. Standalone reports solve afresh from their active database. |
| Unsupported end releases | test_release_input_is_rejected_without_modifying_databases preserves the explicit diagnostic and original model. |
| Equilibrium and stability | The original Phase 2 tests exercise rigid-body modes, isolated and disconnected components, stiffness conditioning, nonfinite or excessive backward error, support loads and couples, and translated moment references. The default bridge diagnoses 35 scenarios. |

No original test file was altered. Separate focused coverage validates effective-property resolution, per-member stiffness, catalog-mode isolation, invalid metadata, and GUI/CSV consistency.
