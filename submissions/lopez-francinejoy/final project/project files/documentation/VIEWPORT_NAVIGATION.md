# Viewport navigation and A1 poster

## Model and Loads controls

| Action | OpenGL | Matplotlib fallback |
|---|---|---|
| Rotate | Left-button drag in Rotate mode | Left-button drag in Rotate mode |
| Pan | Shift + left drag, middle/right drag, or left drag in Pan mode | Shift + left drag, middle/right drag, or left drag in Pan mode |
| Zoom | Vertical wheel or vertical touchpad scroll delivered as angle or pixel deltas | Vertical wheel or vertical touchpad scroll delivered as angle or pixel deltas |
| Fit | View > Zoom Extents or double-click empty viewport space | View > Zoom Extents or double-click empty viewport space |
| Inspect a member | Double-click the member in Model | Double-click the member in Model |

Use **Q** and **W** to choose Rotate and Pan with viewport focus. Start over
the canvas, away from the tool overlays. Use the same gestures in Loads
and Model. Matplotlib pans within the available scrollbar range. Zoom in
first if a fitted view has no scroll range. Results contains a separate member diagram and numerical tables.
Matplotlib also listens for Qt pinch gestures when delivered by the device.
Physical pinch and multi-finger gestures depend on the trackpad driver.

A touchpad drag should emulate a held primary mouse button. On your device,
try a click-and-hold while moving a finger. In Rotate mode, confirm that
orientation changes. Repeat with Shift held or in Pan mode and confirm that
the model translates without turning. Release, move without holding a
button, and confirm the camera stays still. Scroll vertically to zoom.
Repeat in both renderers before and after running analysis, then verify
member inspection and normal shutdown.

## Draft frame drawing

Choose **Draw Line on Model** in the Model workspace or the Drawing ribbon,
then drag from one existing joint
to another. A ring marks the snapped joint, and a dashed line previews the
new edge. Select the material and section, then choose **Add to Draft**.
Press **Esc** to review and save in Model Editor. Draft lines appear over
the viewport while drawing mode is active. Open the saved project to use
the new members in analysis.

Use **Insert Shape** from either location to choose a rectangle or triangle.
The Drawing ribbon also offers direct **Insert Line**, **Insert Rectangle**,
and **Insert Triangle** commands.
Enter comma-separated X, Y, Z coordinates in the current length unit using
the editor's longitudinal, transverse, and vertical axes respectively.
Choose a material and section from the project. For a rectangle, select
XY, XZ or YZ and give the two opposite corners. Each edge becomes a frame
member. Matching vertices reuse existing nodes.

The commands add geometry to the Model Editor draft. Check the preview and
use **Save As** for a new STRUX project. Model validation checks the draft
before it can be opened for analysis.

## Architectural render

Open **View > Architectural Render** to see the active model as a shaded
3D scene in its own window. Choose **Rotate** or **Pan**, then drag.
Use the zoom buttons or the mouse wheel to inspect details. **Fit All**
frames the entire bridge at the current angle, and **Reset Camera**
restores the starting angle and framing.
The sky, water, stonework, and visual member thickness are illustrative.

## Member Detail

Use **Overview** for geometry and local axes and **Properties** for the
assigned material and section. Once results are available, **Response**
shows diagrams and loads, and **Stations**, **Extrema**, and **Envelope**
provide the numerical tables for the selected scope.

## Appearance

Open **Light / Dark** on the top bar and choose **Light Mode** or **Dark Mode**.
STRUX applies the selection immediately and remembers it on restart.
Engineering viewport colors remain configurable in Model View Settings.

Use **Results > Result Tables** for the four result spreadsheets.
**File > Save As** creates another copy. The top toolbar keeps **Save Project**.

## Drawing a new structure

Choose **File > New Project** to open a blank draft on the **2D XY Plan**
grid. Use **Add Properties** to add a section, then drag a line or rectangle.
The drawing dialog offers existing project materials and 13 provisional
RISA material presets from Material.zip. STRUX adds the selected preset to
the project when it adds the new members. Nearby
joints on the drawing plane take precedence over grid snapping. Use **Offset**
to draw on a parallel plane, or switch to either elevation. Use **Fit** to
frame the joints on the current plane.

Switch to **3D Model** to orbit the same draft. Use **Draw by Coordinates**
for joints and members with exact XYZ coordinates. Use the Supports table and
manual load tools to set up an analysis. Save the .strx file, then choose
**Project > Open in analysis window** when the model is ready.

## Prepared poster

Open **Commands > Publication > A1 Academic Poster** and choose **Open A1
Poster (PDF)**, **Open A1 Poster (PNG)**, or **Save Poster As…**. Save As lets
you choose PDF or PNG and copies the prepared artifact. Use a fresh
filename and folder for defense copies. A replacement outside protected
application files requires confirmation.

The prepared poster describes the bundled reference model. It is available
offline before analysis and while other projects are open. It keeps its
reference data, revision, and academic attribution.

[Final submission index](../FINAL_SUBMISSION_INDEX.md)
