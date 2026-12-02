# Solver performance

Same Windows interpreter and libraries, Phase 1 run first. Setup measures the workflow model construction. CSV validation was measured separately with a warm filesystem. Sparse array sizes exclude factor workspace, other caches and process memory. The active and reduced arrays share storage in the unconstrained bridge.

```text
_phase1_core: setup 0.203s; cases 2.484s; combinations 0.056s; wall 2.743s; CPU 2.422s
bridge_core: setup 0.137s; cases 1.810s; combinations 0.182s; wall 2.129s; CPU 1.938s
Current validated CSV load: 0.018s
Current measured stages: {'restraint_check_s': 0.009551800030749291, 'active_assembly_s': 0.6020281999954022, 'factorization_s': 0.08854269998846576, 'conditioning_s': 0.03235990001121536, 'full_assembly_s': 0.2258348999894224, 'equilibrium_s': 0.14699320023646578}
active sparse storage: shape=(5118, 5118), nonzeros=92606, bytes=1131748
full sparse storage: shape=(5166, 5166), nonzeros=93318, bytes=1140484
reduced sparse storage: shape=(5118, 5118), nonzeros=92606, bytes=1131748
Scaled condition estimate: 345136.3449785478
Diagnostics warnings: []
```

The combination stage includes 26 new equilibrium checks. These single-run timings can reflect process warm-up, so they do not establish a speedup.
