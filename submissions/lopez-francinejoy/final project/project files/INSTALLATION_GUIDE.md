# Installation and troubleshooting guide

## Windows setup

The verification workstation used Windows, Python 3.14.7 x64 and an isolated
project environment. Installed verification versions were NumPy 2.5.5, SciPy
1.18.1, Matplotlib 3.11.2, PyQt6 6.10.2, PyOpenGL 3.1.10 and pyqtgraph 0.14.0.
The requirements file pins PyQt6 at 6.10.2 and declares unpinned NumPy, SciPy
and Matplotlib. PyOpenGL and pyqtgraph are optional additions for the OpenGL
renderer. Matplotlib remains available as the fallback.

1. Extract the archive into a writable folder. Keep the six CSVs under
   `model_data` next to `bridge_app.py`, requirements, launchers and assets.
2. Open PowerShell in the extracted `Forth_Bridge_Project` directory.
3. For a new environment use the commands below. Use a Python installation
   and package source permitted by the machine's policies. Run the last
   command directly when the project environment is already prepared.

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe bridge_app.py
```

The Windows `run_app.bat` launcher changes to its own folder, creates the
environment when absent, checks or installs the declared dependencies, and
launches the app. The direct command avoids repeated package installation.
If the verified OpenGL add-ons are needed, install them into this environment.

```powershell
.\.venv\Scripts\python.exe -m pip install PyOpenGL==3.1.10 pyqtgraph==0.14.0
```

Select the renderer in **View > Model Settings**. If OpenGL is unavailable,
use Matplotlib. Both renderers need Qt to open the application. If startup
reports that Windows Application Control blocked `QtWidgets.pyd`, share the
blocked file path and the Code Integrity event with the administrator. A fresh
installation on the receiving machine reproduced this block with PyQt6 6.10.2,
although two later launcher runs succeeded in the same extraction. See the
[receiving-machine verification](verification/2026-11-30_GROUP_4B_1_USER_ACCEPTANCE.md)
for the event details and observed launch results. Use the administrator-approved
installation route and rerun `run_app.bat` from the separate extraction to
verify startup.

The existing `run_app.sh` uses `python3` and `.venv/bin/python` where available.
Phase 12 verified a fresh Windows installation from an extracted archive in
a path containing spaces. The shell launcher is provided for compatible
environments. macOS and Linux operation remain unverified.

## STRUX project files

Use **File > New Project**, **Open Project**, or **Save As** to work with
`STRUX Project (*.strx)` files. The first save of a new draft suggests
`Untitled.strx` when the default name is used. **Recent Files** lists previously
opened or saved STRUX projects. Use **File > Open Legacy Database Folder** for
the bundled `model_data` reference or a previous CSV-based project. Start a
portable working copy of the bundled reference with **Save Project** or
**Save As**. The [user manual](documentation/user_manual/Forth_Bridge_User_Manual.pdf)
covers project editing and interpretation.

A version 1 `.strx` file is UTF-8 JSON. The primary fields are `format`
(`STRUX_PROJECT`), `version`, `projectName`, `units`, `nodes`, `members`,
`loadCases`, and `equilibriumCheck`. Rows retain their CSV field names and
string values for lossless conversion. Additional fields keep table headers,
supports, sections, materials, visual context, and project settings together.
The equilibrium summary records a current analysis when saved. Analytical edits
without a current result reset it to `not_run`. Generated exports for a STRUX
project default to a sibling folder named after the project with an `_outputs`
suffix.

After Python setup, rebuild the native launcher and register the desktop
shortcut with the commands below. They use the process-scoped
`RemoteSigned` setting for these local scripts.

```powershell
powershell -NoProfile -ExecutionPolicy RemoteSigned -File .\build_strux_windows.ps1
powershell -NoProfile -ExecutionPolicy RemoteSigned -File .\register_strux_file_type.ps1 -DesktopShortcut
```

The build embeds the Windows icon in `STRUX.exe`. Keep the launcher in
the project root beside `bridge_app.py`. It uses the project's isolated
Python runtime and checks the existing machine-local fallback when needed.
Registration creates the branded desktop shortcut, sets the `.strx` icon
for the current user, and refreshes Explorer associations. The Windows,
macOS, and PNG icons are in `assets`.

## Reference model and checks

The bundled reference has 861 nodes, 2,008 members and 16 supports. Keep an
unedited copy for comparison.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
.\.venv\Scripts\python.exe solver_benchmarks.py
```

Use **Home > Validate Project** if analysis is disabled or fails. Correct
input references or unreasonable values in a working copy, then rerun.
Use **Commands > Reset Workspace Layout** if a dock is hard to locate.

## Output locations

Choose a new writable report folder. Calculation Report writes a PDF and
three companion load/application/execution CSVs together. Results CSV,
Member Detail Report, Material Take-Off and Structural Drawings have their
own export choices. A stale analysis blocks current-results publication.
The archived samples are indexed in the [academic deliverables](documentation/INDEX.md).

Phase 12 installed the declared packages and optional OpenGL dependencies in
a fresh Python 3.14.7 environment. Dependency imports and pip check passed.
See the [installation log](verification/phase12/INSTALLATION.txt) and
[final acceptance record](verification/PHASE_12_FINAL_ACCEPTANCE.md).

## Offline documentation and shortcuts

Open **Commands → Help** for the installed user manual, validation report,
technical defense guide, limitations and About. Keep the documentation
folders with the application. The application uses local file associations
when opening guides.

**Ctrl+S** saves the active project and **Ctrl+Shift+S** opens Save As.
**Ctrl+F** opens Model Explorer search. Load graphics use **Ctrl+Alt+P**
and **Ctrl+Alt+Shift+P**. Use **F1** for the complete control list.
