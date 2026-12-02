# Controlled Windows verification

The actual PyQt editor and solver windows used temporary copied projects. The five editor tabs were selected and refreshed after validated table edits. The open command's detached-process destination was checked with a mock. Three actual separate Windows solver/renderer runs then exercised A→B→A, using the same runtime path as reopening a saved project. In each run both renderer buffers, active geometry, restored loads, result tables, stale-data protection, and failed-run invalidation were checked. The edited project report and PDF were generated in a temporary directory. The report's load total matches a new independent process solve for that project's settings.

```text
New empty project, save/reopen, dirty Cancel/Discard, and failed-save protection passed.
All five tables, selection/filter, assignments, save/Save As and failed open checked.
A/B/A fresh Windows renderer and result probes:
{"directory":"Temporary project A","coordinate":[0,50,-9.5],"member":0.08,"support":[1,1,1,0,0,0],"load":5,"cases":9,"members":2008,"renderer_colors":11,"response":"9c2c5dfef7f19bda7084a978d1dedc60fd6fd252a3308b80fe97412da428f4c0"}
{"directory":"Temporary project B","coordinate":[0,50,-9.25],"member":1,"support":[1,1,1,1,0,0],"load":8,"cases":9,"members":2008,"renderer_colors":11,"response":"07ab6dbd2067996a7585411db141757ed0cf6ea9a8d987d793b73fb2b2d9a127"}
{"directory":"Temporary project A","coordinate":[0,50,-9.5],"member":0.08,"support":[1,1,1,0,0,0],"load":5,"cases":9,"members":2008,"renderer_colors":11,"response":"9c2c5dfef7f19bda7084a978d1dedc60fd6fd252a3308b80fe97412da428f4c0"}
Edited project report uses the saved 8 kN/m settings and exact independent fresh solve loads.
```

Manual checks remain separate. Open a copied bridge project, use the actual add/edit forms and bulk confirmation, inspect node/member selection and coordinates, try Cancel and Save in the dirty prompts, reopen the saved copy, render with both views, export results and check the report destination. General model-only drafts do not have a bridge load profile.
