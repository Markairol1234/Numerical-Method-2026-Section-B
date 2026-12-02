# Local setup verification

Date: 2026-11-25 (Asia/Manila)

Codex listed one registered local project, Forth Bridge App, at `C:\Users\lowelle\OneDrive\文档\ChatGPT\Forth Bridge App`. The default shell opened in that directory. Verification commands explicitly used `C:\Projects\Forth_Bridge`. Select that folder in Codex to align the registered directory and future default commands.

## Git inspection

Checked PATH, standard machine and per-user Git for Windows paths, and the GitHub Desktop launcher and Git bundles in the standard per-user install directory. The worktree and both ancestors lack a .git marker.

```text
Git on PATH: False
GitHub Desktop executable: False
No Git executable found in checked locations
Git marker at . : False
Git marker at .. : False
Git marker at ..\.. : False
```

## Baseline preservation and status

The approved .venv keeps the requirements pin and includes the two optional packages used by the OpenGL renderer. The original model, source and historical records were preserved. The core workflow solved 9 cases and 26 combinations without writing exports. See the individual reports for the test suite and renderer compatibility errors. Windows baseline results are recorded, with four test errors and an OpenGL paint error still open.
