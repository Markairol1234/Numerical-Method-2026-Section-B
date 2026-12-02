# Renderer requirements

Preserve Matplotlib as the supported fallback and keep its Loads and Model behavior. The optional OpenGL model renderer uses PyOpenGL and pyqtgraph. Maintain tuple viewport compatibility and preserve QRect callers, camera settings and clipping. Keep PyQt6 pinned to 6.10.2. Follow Windows security and access controls.

## Manual Windows GUI checklist

1. From C:\Projects\Forth_Bridge_Project, run .\.venv\Scripts\python.exe bridge_app.py. Confirm the window opens without a warning dialog.
2. On Loads, select a basic load case. Confirm the plot and description match the selection. Edit deck dead load, run analysis and confirm its updated value is reflected. Restore the default afterward.
3. On Model, select Matplotlib. Check that the bridge is visible and responds to rotate, zoom, pan, fit and resize.
4. Switch Model to OpenGL. Repeat those controls and check for blank frames, clipping, error dialogs and unexpected fallback. Switch back to Matplotlib and confirm it still draws.
5. Close cleanly. Record the Windows/GPU setup, date, renderer choices and pass or fail observations in verification/.


## Deferred C1-C9 visualization

Phase 8 requirements for common load data, legends, scale modes, symbols, thermal views, selected-record isolation and camera parity are in documentation/LOAD_OBSERVATIONS.md. They remain pending. Phase 3 keeps Matplotlib as default and loads both renderers from the current saved project.

Phase 4 verifies signed and positioned solver-driven display data. Manual GUI verification and detailed renderer glyph, legend and interaction parity remain open for Phase 8.

Phase 8 must implement OpenGL node and member mouse picking, with logical-to-framebuffer coordinate handling at 100%, 125%, 150% and 200% scaling, selection highlighting, properties/results synchronization and Matplotlib interaction parity. GLBridgeView handles pan, rotation and zoom; the existing mouse-pick callback belongs to the Matplotlib canvas. Phase 4.5 controlled Matplotlib picking passed at all four ratios.

## Phase 8 retained requirements

Verify OpenGL and Matplotlib functional parity and make OpenGL the intended default for Model and Loads after verification. Keep Matplotlib as an alternative and fallback. Remove PyVista from Model View Settings in Phase 8. Cover functional grids and global axes, readable axis labels, wireframe and shaded steel-tone members, assigned colors and transparency, node markers and support symbols, actual section geometry where supported, orthographic and perspective projections, rotation, pan and zoom, accurate node and member picking with high-DPI verification, camera preservation, load graphics, force diagrams, deformed shapes, switching and fallback.

Phase 8 retains shading, colors, grids, axes, labels, load, force, reaction and deflection visuals, navigation, high-DPI selection and camera parity. Verify OpenGL before making it the Model and Loads default, retain Matplotlib fallback and remove PyVista from renderer selection.

The Phase 7 draft preview keeps CSV X longitudinal, Y transverse and Z vertical. Geometry aspect and caption were corrected. Camera fit, projected tick separation and complete renderer parity remain Phase 8 work.

### Master corrective reference renderer scope

The [master reference](documentation/phase_instructions/MASTER_CORRECTIVE_REQUIREMENTS.md) preserves detailed viewport and editor requirements in §§14–28 and their verification in §§34–37. Phase 7 compact layout and CSV preview convention evidence are retained. Phase 8 still owns proportional fit in both workspaces, camera stability, title/axis/legend clearance, functional parity for both renderers, readable C1–C9 and custom-load overlays, signed force diagrams, reaction components, deformation overlays and high-DPI selection. Preserve settings transactions, numerical data and stale-result handling. Switch the default only after Windows parity and fallback verification, retain Matplotlib, and remove PyVista from the selector under Phase 8 authorization.

Phase 7 shortcut and spreadsheet closeout leaves renderer code and Section 27 layout unchanged. Preserve camera, annotation clearance, load and force overlays and parity work for Phase 8, followed by broader integration in Phase 8.5.

Section 29 keeps interactive informational captions outside the resizable Matplotlib canvas. Carry fixed captions, responsive compact typography and legend placement into Phase 8. Constrained viewport geometry and axis clearance remain open.

## Phase 8 implementation checkpoint

Both Model and Loads can use the same OpenGL and Matplotlib selector. OpenGL is selectable and Matplotlib remains the default until the gates in verification/PHASE_8_FINAL_ACCEPTANCE.md pass. Use that record for the tested display ratios and the remaining user-operated steps.

### Phase 8 Sections 58–67

Fresh interactive preferences select OpenGL where available. Explicit Matplotlib preferences and legacy PyVista migration remain supported. Both workspaces share applied-load scale, camera transfer retains each workspace's stored view, and OpenGL exports a live Loads image. See verification/PHASE_8_FINAL_ACCEPTANCE.md for controlled and human-operated verification.
