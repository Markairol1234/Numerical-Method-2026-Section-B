# Forth Bridge development rules

## Scope

Maintain the existing academic Forth Bridge structural analysis application. Make the smallest change that resolves a confirmed problem. Inspect the implementation and latest verification records before editing. Preserve working behavior, public names, valid interfaces, file formats, and workflows. Avoid rewrites, unrelated refactoring, and changes that only make tests pass.

## Engineering baseline

Preserve geometry, node coordinates, member connectivity, member IDs, restraints, and engineering properties. Obtain approval and independently verify any proposed engineering correction before changing inputs. Record the provenance of changes. Keep assumptions explicit and use observed results in verification records. This model is for academic use.

## Windows environment

Work from `C:\Projects\Forth_Bridge_Project` with `.venv\Scripts\python.exe`. Keep the PyQt6 6.10.2 pin in `requirements.txt`. Use the isolated environment for dependency work and leave global packages untouched. Follow Windows security and access controls. Matplotlib remains the supported fallback when an optional renderer is unavailable.

## Verification and preservation

Keep the original archives, protected backup, historical exports, and historical verification records intact. Before a workflow that regenerates outputs, preserve any existing outputs. Run the existing tests and appropriate solver or GUI checks after changes. Record commands, observed results, comparison data, unresolved defects, and the extent of manual verification in `verification`. Append a factual summary to `CHANGELOG.md`. Obtain approval before advancing to another phase.


## Project records

Use PROJECT_REQUIREMENTS.md for project scope, MASTER_AGENDA.md and TASK_TRACKER.md for phase status, VERIFICATION.md for evidence requirements, and RENDERER_REQUIREMENTS.md for renderer checks. Keep CHANGELOG.md current.


The local development branch for the unified checkout is phase-0.5-integration.

## Interruption recovery

Keep DEVELOPMENT_PROGRESS.md current after material milestones. Record branch, verified revision, finished changes and checks, unresolved work, and the next concrete action. On resuming, inspect the actual Git state and existing edits before continuing. Label incomplete release artifacts as partial.

Keep generated bridge cases separate from project-specific manual assignments. Preserve the default combination definitions and the academic engineering disclosures.
