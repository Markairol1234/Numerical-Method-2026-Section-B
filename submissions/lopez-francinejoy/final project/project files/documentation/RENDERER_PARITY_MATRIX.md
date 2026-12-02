# Phase 8 renderer parity matrix

Baseline source audit at 81c64b2. Status describes evidence, with runtime checks tracked separately.

| Feature | Matplotlib baseline | OpenGL baseline | Required behavior and starting status |
| --- | --- | --- | --- |
| Geometry and wireframe | Structural connectivity in display coordinates | Same member centerlines in color batches | Preserve coordinate mapping. Verify equivalent bounds. |
| Shading, steel appearance and pullback | Area-based schematic tubes and pullback | Line-only rendering | Implement shaded geometry with explicit schematic limitations. |
| Colors, transparency and legends | Model settings, axial coloring and annotations | RGB colors with fixed alpha | Honor shared display settings and quantify legend parity. |
| Nodes, supports, member and node labels | Markers, symbols and annotations | Node text and supplied labels | Add markers and symbols. Check label density. |
| Releases, offsets, visual context | Existing model and context rendering | No equivalent in GL widget | Display only applicable model data. Verify each path. |
| Grid, axes and readable ticks | Matplotlib grid and projected ticks | No grid or axes | Wire settings into GL. Verify sparse readable labels and Matplotlib crowding. |
| Rotate, pan and wheel zoom | Qt callbacks with Matplotlib camera | pyqtgraph default left drag. Middle drag rotates. | Match interaction directions and bind middle mouse to pan. |
| Zoom Extents and Zoom Box | Fit based on projected geometry | Diagonal fit. Zoom Box assumes QRect. | Respect actual aspect and projection. Verify both commands. |
| Standard views and projection | Model and Loads presets. Model projection setting. | Perspective only. Preset changes refit. | Honor project axes and shared projection setting. |
| Camera preservation | Separate viewport state | set_model fits and resets camera on redraw | Preserve camera through redraws, resize, settings and navigation. |
| Picking and selection | Qt/Mpl hit cache and selection routes | No OpenGL picking | Resolve stable node/member IDs from logical Qt coordinates and synchronize selection. |
| Original and manual loads, combinations, thermal | Loads workspace and model arrow adapter | Model line-only arrows | Render the same authoritative scenario payloads, distinct glyph types and signed labels. |
| Force diagrams, reactions, deformation | Recovered local force diagrams and displacement. Reaction overlays. | Recovered deformation and line-only force diagrams | Verify six components, jumps, supported reactions and authoritative deformation. |
| Fixed overlays, settings transactions | Qt labels and existing Preview/Apply/Cancel/Set Default | Model-only alternative renderer | Keep fixed screen-space overlays. Apply shared settings and check transactions. |
| Export and fallback | Scenario PNG and batch output | Model alternate path with synchronous fallback | Verify protected destination and stale-result handling, context failure and renderer switches. |
| Native DPI, performance and lifecycle | Prior Qt DPI and recovery evidence | Prior context and paint evidence | Verify projected nodes and members at four scales, performance and project isolation. |

## Observed checkpoint

| Area | Implementation and evidence | Remaining |
| --- | --- | --- |
| Shared settings and fallback | Both tabs switch together, with separate camera state. Legacy PyVista resolves to Matplotlib. Native OpenGL context plus controlled fallback and constructor fault tests. | Default activation remains gated. |
| Geometry, shading and decoration | Same 861 nodes and 2,008 member centerlines. Qt OpenGL wireframe and neutral steel-tone schematic tube meshes. Section and material modes, opacity, support markers, context and reference axes use current model settings. | Broader color/opacity visual matrix and catalog legend parity. Section fabrication dimensions are unavailable. No unsupported rigid offsets or releases are drawn. |
| Navigation and picking | Orthographic and perspective. Middle pan, rotate, aspect-aware fit, Zoom Box, double-click, local-pixel picking and selection passed at four device-pixel ratios. | Cross-renderer camera transfer and overview parity. |
| Loads | Both Loads paths consume the same glyph calculations, including bands and manual moments. All nine basic cases, manual load fixture, representative combination and PNG export exercised. | Model applied-load overlay uses the existing separate adapter. Selected-record highlighting and all requested scale and label options need cross-view verification. |
| Results | Six diagrams provide signed line and strip geometry. Reaction component selector and recovered deflection use existing computed results. Stale rejection and preview/cancel checked. | Nonzero support-moment integration needs a native fixture. Full envelope/assessment and result settings parity remain open. |
| Lifecycle and performance | Detached A/B/A replay and original model preservation passed. Native and Matplotlib timings recorded. | Complete remaining display and performance gates before changing the default. |

### Sections 58–67 closeout

| Area | Evidence and limits |
| --- | --- |
| Shared applied geometry, legends and inspector highlight | Native C1–C9 parity, actual table highlight and clear on scenario change, exact signed point station and scale regression. A chosen combination row highlights its source contribution. A merged combination uses the existing aggregate palette. |
| Support action visualization | Independent six-DOF disposable fixture with exact signed action comparison, labels, glyph location and stale clearing. |
| Overview, camera and axis labels | Native overlay and camera round trips on the tested desktop. Transfer is approximate across backend camera models. Matplotlib zoom-out and scroll bounds still limit some transfers. High zoom may place projected axis labels off-screen. |
| Sustained rendering and export | Matched interaction replay, no scene reconstruction in camera updates, live OpenGL Loads export. Annotated batch export remains Matplotlib. |
| Defaults, explicit preference and fallback | Actual application entry-point launch under isolated settings and native context, explicit Matplotlib, PyVista migration and injected fallback. |
| Human review | Pending on the user's launcher, graphics driver and monitor. See the acceptance record. |

Phase 8.5 verified that the application clears result-derived scenes and selected Properties on failure. The Phase 8 display, projection, picking, default and fallback implementations are unchanged.
