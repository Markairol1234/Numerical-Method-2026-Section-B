# Phase 0.5 Windows stabilization

25 November 2026 · Project deadline 4 December 2026

Working directory `C:\Projects\Forth_Bridge`  
Interpreter `C:\Projects\Forth_Bridge\.venv\Scripts\python.exe`

## Changes

- The existing six GUI load controls feed the core load-case builder and workflow. Case descriptions reflect the supplied inputs. The existing no-argument values and model data were preserved. Self-weight factor applies to the gravity case. Seismic weight uses nominal structural weight plus the configured deck dead load, multiplied by the configured teaching coefficient.
- OpenGL projection reads either a Qt rectangle or the tuple supplied by pyqtgraph 0.14.0. The camera projection and clipping formulas were preserved.
- Permanent development rules were added to `AGENTS.md`.

## Windows tests

Equivalent invocation from the project root is `.\.venv\Scripts\python.exe -B -m unittest discover -s . -p "test*.py" -v`. An inline runner recorded elapsed time and separate outcome counts. The suite was left intact. The first Windows baseline had 135 passes and four errors. All four formerly erroring tests passed.

```text
test_defaults_match_the_original_fixed_values (test_bridge.TestEditableParameters.test_defaults_match_the_original_fixed_values) ... ok
test_descriptions_show_the_edited_values (test_bridge.TestEditableParameters.test_descriptions_show_the_edited_values) ... ok
test_edited_values_scale_the_applied_loads (test_bridge.TestEditableParameters.test_edited_values_scale_the_applied_loads) ... ok
test_edited_workflow_keeps_equilibrium (test_bridge.TestEditableParameters.test_edited_workflow_keeps_equilibrium) ... ok
test_invalid_parameters_are_rejected (test_bridge.TestEditableParameters.test_invalid_parameters_are_rejected) ... ok
test_wind_helpers_accept_cf_wind (test_bridge.TestEditableParameters.test_wind_helpers_accept_cf_wind) ... ok
Ran 139 tests in 108.194s
OK
Windows tests: 139 run; 139 passed; 0 failures; 0 errors; 0 skips; 0 expected failures; 0 unexpected successes; elapsed 108.633 s
```

## Solver verification

The default and edited runs used `bridge_core.run_rev3_workflow(run_analysis=True)`. Default per-case force and supplementary moment residuals matched the Phase 0 values at the recorded precision. Supplementary moments are the sum of equivalent nodal couples and position cross force about the model origin. The workflow runs 12 LRFD and 14 ASD combinations. Four separate temperature combinations in the GUI are outside that default workflow. Timings are single observations.

```text
All 25 other original entries match protected backup bytes, including geometry, exports and historical records
Interpreter: C:\Projects\Forth_Bridge\.venv\Scripts\python.exe
Execution: bridge_core.run_rev3_workflow(run_analysis=True)
Nodes, members, supports, basic cases, combinations: (861, 2008, 16, 9, 26)
Default solver time: 5.160 s
1 BRIDGE SELF-WEIGHT: force residual 1.57160684466362e-09 kN, origin moment residual [-3.632158041000366e-08, 4.190951585769653e-08, 1.084059476852417e-06] kN*m
2 BRIDGE DECK DEAD LOAD: force residual 9.458744898438454e-11 kN, origin moment residual [-2.6193447411060333e-10, -6.548361852765083e-10, 1.2386590242385864e-07] kN*m
3 RAILWAY LIVE LOAD: force residual 2.401066012680531e-10 kN, origin moment residual [-1.255102688446641e-09, 8.418282959610224e-09, 1.0058283805847168e-07] kN*m
4 BRIDGE DECK POINT LOAD: force residual 4.973799150320701e-14 kN, origin moment residual [7.425171588693047e-13, -8.79296635503124e-12, 6.480149750132114e-11] kN*m
5 BRIDGE WIND X: force residual 4.82032191939652e-11 kN, origin moment residual [-1.1420979717513546e-09, 1.232729118783027e-08, 1.7105776350945234e-08] kN*m
6 BRIDGE WIND Z: force residual 1.135413185693324e-08 kN, origin moment residual [4.3511681724339724e-07, -7.441267371177673e-06, 1.3597309589385986e-07] kN*m
7 BRIDGE SEISMIC X: force residual 2.169144863728434e-10 kN, origin moment residual [-7.843482308089733e-09, 6.535265129059553e-08, 1.8201535567641258e-07] kN*m
8 BRIDGE SEISMIC Z: force residual 2.520391717553139e-08 kN, origin moment residual [1.0140938684344292e-06, -1.6269739717245102e-05, -7.003545761108398e-07] kN*m
9 BRIDGE TEMPERATURE +15: force residual 4.861249180976301e-10 kN, origin moment residual [1.501757651567459e-08, -2.5372719392180443e-07, 2.682209014892578e-07] kN*m
Max force residual: 2.520391717553139e-08 kN
Max absolute moment residual component: 1.62697397172451e-05 kN*m
Combination IDs: [(1, 'LRFD'), (2, 'LRFD'), (3, 'LRFD'), (4, 'LRFD'), (5, 'LRFD'), (6, 'LRFD'), (7, 'LRFD'), (8, 'LRFD'), (9, 'LRFD'), (10, 'LRFD'), (11, 'LRFD'), (12, 'LRFD'), (13, 'ASD'), (14, 'ASD'), (15, 'ASD'), (16, 'ASD'), (17, 'ASD'), (18, 'ASD'), (19, 'ASD'), (20, 'ASD'), (21, 'ASD'), (22, 'ASD'), (23, 'ASD'), (24, 'ASD'), (25, 'ASD'), (26, 'ASD')]
Default Python warnings: []
Edited case 2: applied axis 1 magnitude 71208 kN
Edited case 3: applied axis 1 magnitude 40054.5 kN
Edited case 4: applied axis 1 magnitude 30 kN
Edited case 5: applied axis 0 magnitude 6866.743815 kN
Edited case 6: applied axis 2 magnitude 27466.97526 kN
Edited case 7: applied axis 0 magnitude 99750.92394 kN
Edited case 8: applied axis 2 magnitude 99750.92394 kN
Edited case 1 solver force residual: 7.8580342233181e-10 kN
Edited case 2 solver force residual: 3.201421350240707e-10 kN
Edited case 3 solver force residual: 2.837623469531536e-10 kN
Edited case 4 solver force residual: 1.456612608308205e-13 kN
Edited case 5 solver force residual: 2.870592652470805e-11 kN
Edited case 6 solver force residual: 1.328589860349894e-08 kN
Edited case 7 solver force residual: 6.402842700481415e-10 kN
Edited case 8 solver force residual: 5.160109139978886e-08 kN
Edited case 9 solver force residual: 4.861249180976301e-10 kN
Generated project files: []
```

## Automated GUI verification

With temporary Qt settings, a Windows QApplication constructed the existing SolverApp, processed events, selected and drew the Loads and Model tabs, switched the model to OpenGL, compared both viewport formats, and sampled the framebuffer. The probe also changed deck dead load and wind coefficient through the GUI controls and ran the existing analysis action. Manual interactive checks remain pending. The standalone calculation PDF uses the default teaching cases. Codex folder registration remains separate from the verified command working directory.

```text
Platform, Qt, visible: windows 6.10.2 True
Tabs: ['Loads', 'Validation', 'Combinations', 'Results', 'Model']
Renderer options: ['Matplotlib', 'OpenGL']
Loads QtAgg axes: 1
Model Matplotlib axes: 2
Tuple and QRect projection matrices match
OpenGL paint: 1466x754 framebuffer, 34 sampled colors, 1 bridge render items
GL version, GPU, error: b'4.6.0 - Build 32.0.101.6733' b'Intel(R) UHD Graphics' 0
GUI edited analysis: Results for: BRIDGE SELF-WEIGHT deck dead kN/m: 8.0
Python warnings: []
Qt messages: []
Dialogs: []
Unhandled callbacks: []
Elapsed seconds: 36.504
```

## Reproducibility and preservation

Python 3.14.7, Qt runtime 6.10.2. `pip check` reported `No broken requirements found`. The pin in requirements.txt and global packages were left intact. This is the observed virtual environment from `pip freeze`.

```text
colorama==0.4.6
contourpy==1.4.0
cycler==0.12.1
fonttools==4.68.0
kiwisolver==1.5.1
matplotlib==3.11.2
numpy==2.5.5
packaging==26.4
pillow==13.0.0
PyOpenGL==3.1.10
pyparsing==3.3.3
PyQt6==6.10.2
PyQt6-Qt6==6.10.2
PyQt6_sip==13.13.1
pyqtgraph==0.14.0
python-dateutil==4.0.0
scipy==1.18.1
tzdata==2026.6
```

The 25 original entries apart from the two edited source files and the append-only changelog matched the protected ZIP byte-for-byte. The six historical exports and Phase 0 verification records were preserved. Protected ZIP SHA-256 `6411C4639006573EEEC67A3FC20D4D9E8E5A60C287D25A1005387F18AA4B7363`.
