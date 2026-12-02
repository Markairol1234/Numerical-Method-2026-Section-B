# Phase 8 renderer implementation

The existing GLBridgeView now serves both the Model and Loads viewport stacks. It uses the current bridge data and the shared ViewSettings/ResultsViewSettings structures. Qt's shared OpenGL context group keeps the pyqtgraph shader cache valid across viewport lifetimes. Initialization, context and item-paint faults fall back to the existing Matplotlib views, with the reason shown in the status bar.

CSV/model coordinates remain in global X longitudinal, Y vertical and Z transverse. Display arrays put the vertical coordinate last for both renderers. OpenGL wireframe uses batched centerlines. Shaded mode builds area-derived schematic tube meshes with enlarged visual radii so outline sections remain legible at bridge scale. The section records lack fabrication dimensions. Colors are descriptive of assigned model metadata, or based on the current axial force where selected. Semi-transparent meshes use standard OpenGL alpha blending and can show overlap-order artifacts.

The two OpenGL canvases own separate orientation, target and zoom. Fit uses the rotated bounding corners and the live viewport dimensions. CPU projection uses the same view and projection matrices as painting and returns Qt logical pixels. The picker checks screen distance and depth against stable IDs and routes selections through the existing Properties and Explorer selection handler. In a dense view, zooming helps disambiguate closely overlapping geometry. Labels are projected into a mouse-transparent Qt overlay with a collision check; informational titles and legends use the existing fixed Qt widgets.

Loads collects arrows, bands and labels from the same glyph calculations used to build the Matplotlib figure. Thermal color and units preserve the separate thermal-strain interpretation. PNG export uses the existing annotated Matplotlib figure. Model reaction filters apply to the selected authoritative result and remain disabled when results are stale. The diagram lines and strips share recovered stations, sign colors and one-sided values. Recovered deformation uses existing translated member stations.

The source changes are in bridge_app.py and bridge_render.py. Regression and native replay code are in test_phase_8_renderer.py, verification/phase8_renderer_probe.py and the renderer opt-in to verification/phase7_project_probe.py. See the parity matrix and acceptance record for verified scope and remaining work.

### Closeout implementation

Model and Loads consume the same visual glyph generator and factored combination view. The shared normalization scales within each load type and caps drawn vector length. The applied-load inspector retains the full source record and exact point station through table filtering. Magenta highlights indicate the selected contribution to a combination, while the standard glyphs describe its displayed aggregate. Selection has scenario scope and stale inputs suppress it. Single OpenGL Loads PNG export captures the active viewport through a protected destination check. Batch output keeps the annotated Matplotlib path.

Backend switching transfers view angles, approximate Fit-relative zoom and normalized pan for the active workspace. Existing inactive viewport state is retained. Matplotlib scroll offsets settle after the canvas draw. OpenGL's full bridge overview projects the model at the current orientation and shows the approximate current view bounds. The OpenGL camera changes reuse scene objects and buffers.

OpenGL is selected on supported interactive platforms with fresh preferences. An explicit Matplotlib choice or obsolete PyVista preference keeps Matplotlib. On offscreen/minimal platforms the fresh default is Matplotlib. Rendering failures restore Matplotlib and preserve the project and scenario.
