# STRUX rebrand completion record

2026-11-30. Working branch `hmm`, local ref
`a4ee55cffbfb444877b0d7bfb9fb2fbd971033a3`. Verification used the active OneDrive
checkout and its isolated Python environment. The checkout under `C:\Projects`
did not contain the same STRUX source. Git CLI was unavailable. The branch
and ref were read directly, and readable tracked files were compared with
the Git index. Two existing poster files could not be read by that scan.

| Requested area | Observed result |
| --- | --- |
| Identity | STRUX is the Qt application and window name. The stacked lockup displays **3D STRUCTURAL ANALYSIS** on the splash, Welcome, and About views. Academic credits remain in About. |
| Project workflow | Open and Save As use `STRUX Project (*.strx)`. New starts with the name `Untitled`, and the draft editor adds the suffix on first save. The bundled reference's File > Save command creates a portable copy. Existing legacy folders can still open and save in their original format. Recent Files opens saved STRUX paths. |
| File schema and persistence | Version 1 is UTF-8 JSON and contains all eight requested fields. Extra fields carry the complete model tables and settings. Regression checks cover custom loads and combinations, assessment metadata, stale equilibrium invalidation, competing saves, destination collisions, and unsupported versions. |
| Assets | The rounded Kombu badge is supplied as ICO, ICNS, and PNG. The standalone truss mark is supplied as PNG and as a multi-size ICO for Windows project files. The PNG can serve as a favicon. A per-user Windows registration script supplies the file type and open command. |
| Theme | Qt palettes, widget styles, and model views use Café Noir `#4C3D19`, Kombu Green `#354024`, Moss Green `#889063`, Tan `#CFBB99`, and Bone `#E5D7C4`. Native screenshots confirmed readable labels, the Kombu header with the horizontal logo, and the stacked presentation. |
| Engineering and historical data | All six bundled model CSVs matched their indexed contents. The previous partial ZIP matched its published SHA-256 `1a70622317dbe7a2b9fb81f6c980ee7b838c6fc6ae8c26cf5fd983c901614aa0`. Verification wrote new project and UI evidence into disposable locations. |

## Checks

- `.venv\Scripts\python.exe -B -m unittest discover -s . -p 'test*.py' -v`,
  with Qt offscreen and OpenBLAS set to one thread. The final-source run
  reported all 284 tests passing in 237.046 seconds. Process teardown
  returned Windows access violation `0xC0000005` after unittest printed
  `OK`. The [earlier acceptance record](2026-11-30_GROUP_4B_1_USER_ACCEPTANCE.md)
  documents the same offscreen shutdown symptom. A focused six-test rerun
  of file round trips and conflicts, arrow contrast, and academic identity
  passed with exit code 0. The cumulative log is
  `.test-tmp/strux-final-verified.log`.
- `.venv\Scripts\python.exe -B solver_benchmarks.py` passed all 548 independent
  response checks.
- `.venv\Scripts\python.exe -B .test-tmp\strux-parity.py` compared separate
  solver processes using the legacy database and the reopened `.strx` copy.
  Both runs used 861 nodes, 2,008 members, nine cases, and 26 executed
  combinations. Model inputs, case load vectors, results, member end forces,
  and combination responses and equilibrium produced the same SHA-256
  `d0784e53ae659131b33b66e6ba297544f11e52fbe6c9f858f48a8c3c2b804df5`.
- `.venv\Scripts\python.exe -B .test-tmp\strux-ui-check.py` and the same command
  with `strx` ran under the native Windows Qt backend and exited normally.
  They checked startup, the header, splash, Welcome and About, Save As from
  the reference, reopen through the project launch argument, ordinary Save,
  the Open filter, and Recent Files. The file chooser return values and
  the handoff from the chooser were supplied by the probe. Captures are in
  `.test-tmp/strux-ui-native`.
- The offscreen editor probe created `Untitled.strx` from the actual New and
  Save commands using supplied chooser responses. A separate app process ran
  analysis and saved a `pass` equilibrium summary with a maximum force residual
  of `2.6160805771233966e-08 kN` and a maximum moment residual of
  `1.7577909841484395e-05 kN·m`.
- The badge, lockups, standalone mark, and project icon decoded in their
  supplied formats. The PNG badge has a transparent corner and its interior
  sample matched the Kombu token exactly.
- The Bone canvas exposed two directional arrow colors below the existing
  4.5:1 contrast gate. Darkened the positive Y and Z colors to 4.91:1 and
  5.27:1, respectively. The focused contrast test then passed.
- `.venv\Scripts\python.exe -B -m pip check` reported no broken requirements
  and warned about an existing invalid `~yqt6-qt6` distribution entry.
  PowerShell parsed the registration script without errors.

## Remaining verification

Windows Explorer registration and double-click from Explorer were not exercised.
The project is a desktop Qt application. macOS and browser icon activation
were not exercised, and no existing web frontend was available to wire to
the favicon. The full offscreen test process still has a teardown fault.
The controlled native Windows UI sessions exited normally. No new release
archive was built.

## Windows icon follow-up

2026-11-30, branch `hmm`, local ref
`a4ee55cffbfb444877b0d7bfb9fb2fbd971033a3`.

- Ran `build_strux_windows.ps1` for a clean build of the Windows GUI launcher.
  The launcher embeds the icon and starts the Qt app using the existing
  isolated Python runtime. Its Windows product name is STRUX.
- The Win32 resource probe matched all seven embedded icon images byte for
  byte with `assets/strux-icon.ico`. Verified sizes were 16, 24, 32, 48, 64,
  128, and 256 pixels. The PNG sample matched Kombu `#354024`, and the ICNS
  decoded successfully.
- Created the current user's desktop `STRUX.lnk`. Read back its target,
  embedded icon location, and AppUserModelID `STRUX.Academic.ForthBridge`.
  The STRUX file type points to the rebuilt launcher and the matching ICO.
  Registration sent Explorer an association refresh notification.
- The native window probe found the STRUX Kombu pixels in both the small and
  large icons returned by Windows `WM_GETICON`. The probe closed the launched
  window and observed the launcher exit. Direct visual inspection of an
  existing taskbar pin and Explorer double-click were outside the probe.
- The academic identity and Phase 7 command suites passed all 11 tests.

## Stage 2 Windows delivery recheck

On 2026-12-01, the current `STRUX.exe` reported product name STRUX.
The Windows resource probe matched all seven embedded image payloads
byte-for-byte with the supplied ICO. The current user shortcut targets this
workspace launcher and icon index 0. The registered `.strx` command points
to the same executable and the registered document icon points to the
bundled ICO. These were read-only checks.

`python -B -m unittest test_academic_identity test_phase_3_editor
test_phase_7_commands test_phase_12_5_group4b1 -q` passed all 28 tests.
`python -B verification/phase8_default_probe.py explicit` passed the
native Python entry point at Windows DPR 1.5 and exited cleanly.
The current launcher window probe remained inconclusive. The host
refused the CIM process query and the Win32 process-enumeration retry
did not capture a window or clean shutdown in its allowed interval.
No new launcher, shortcut, registration, or release archive was
published. Earlier successful native window-icon evidence remains above.

The current checkout is on `hmm` at `d84e9b5`; the latest A1 files and
completion records have working-tree changes. The historical release
builder reads Git HEAD, so another run would omit those latest changes.
A future clean-extraction test must use a release payload containing
the updated poster, section preview and custom designer modules.

### Stage 2 verification archive

Created `.test-tmp/strux-stage2-v5fja7l9/STRUX_Stage2_verification.zip`
from the tracked working files. It includes the updated A1 poster and
section modules. The historical archive and local previous-poster backup
were preserved separately. SHA-256
`cda86a2dd6a6838841d7452ae6149d863070c04126e1711c9bef5814ea589277`.
Archive integrity, all 1,124 extracted payload hashes, and 131 local links
including five offline Help routes passed. From a clean path containing
spaces, the native Python startup probe passed at DPR 1.5 and the
independent benchmark command reported 548 checks and zero failures.
The extracted reference-library and publication suites passed all 10 tests.
The installed isolated Python runtime was reused. This archive is partial
pending Windows launcher and clean-install verification.

### Three-step Windows delivery follow-up

1. Installed all declared dependencies into a fresh, short-path Python
   3.14 environment from cached wheels after the package index was
   unavailable. `pip check` passed. NumPy 2.5.5, SciPy 1.18.1,
   Matplotlib 3.11.2, PyQt6 6.10.2 and Qt API version 6.10.0 imported.
   Installing directly into the deep extraction's virtual environment
   failed on a Qt DLL path. The short-path installation succeeded.
2. Ran the extracted Windows executable with an isolated Qt probe. It
   opened a visible STRUX window with an icon and exited with code 0 at
   DPR 1.5. The probe accounts for Qt's unsaved-document title placeholder.
   Repeated successfully with the fresh dependency directory supplied
   for the extracted executable's verification process.
3. Ran the extracted `.strx` round-trip and equilibrium invalidation test
   in the fresh environment. It passed, as did the direct native entry
   point at DPR 1.5. Explorer double-click was outside this run.

### Follow-up delivery batch

The revised `run_app.bat` now reaches the existing machine-local runtime
when in-project virtual environment creation fails. A Windows cmd replay
in a disposable folder simulated a bootstrap failure and verified that the
fallback runtime received the installation command and the original,
space-containing project argument. The extracted launcher then opened a
separate two-node, one-member `.strx` fixture with a manual load in its
detached analysis window. The initial fixture had no loads and was routed
to the draft editor, as expected. The replay invoked the executable with a
quoted file path and did not exercise Windows Explorer itself.

`python -B -m unittest test_academic_identity test_phase_3_editor
test_phase_12_5_group4b1 test_reference_library -q` passed all 24 tests.
The preceding verification ZIP predates the setup-script change.

### Five-step delivery batch

1. Created `.test-tmp/strux-five-ctrh57lj/STRUX_Stage2_verification.zip`
   from tracked working files, including the updated `run_app.bat`.
   SHA-256 `3b53498a77c2bee96106f7272c09e443d4f363d0b7e9519457468203130bc108`.
2. Verified 1,124 extracted payload hashes and 131 internal links, including
   five offline Help routes, in a new extraction with spaces in its path.
3. Ran the extracted batch file. The deep environment creation failed at
   `ensurepip`, the script moved to the scoped fallback environment, and
   STRUX opened and closed at DPR 1.5. The fallback environment used the
   prior clean offline installation through a temporary site path.
4. Invoked the Windows shell Open verb for a loaded test `.strx` file.
   Windows used the registered workspace launcher and the detached
   application confirmed the exact test file and its two-node, one-member
   inventory. This was a programmatic shell invocation.
5. Ran `python -B -m unittest discover -v` with offscreen Qt and one
   OpenBLAS/OMP thread. In 349.366 seconds, 290 of 291 tests passed.
   `test_pdf_and_csv_reject_protected_paths_and_hardlink_aliases`
   errored at `Path.hardlink_to()` with Windows access denied.
   Moving temporary files into the writable workspace reproduced the
   denial. The hardlink assertion remains open and the test was preserved.
   The discovery output is in `.test-tmp/strux-five-regression.log`.

The extracted executable's seven embedded icon images also matched the
bundled ICO byte for byte. No bridge inputs or historical exports changed.
