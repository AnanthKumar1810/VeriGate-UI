# Clean local setup verification — December 6, 2026

## Current release verification

The original clean-install record below predates the GUI extension. The current release passes 27 tests, 162 rendered screenshot audits and the mutation checks in both a local Linux Docker container and an independent GitHub-hosted Ubuntu Docker job. See submission/DOCKER_VERIFICATION.md and submission/evidence/ for the executed results. The old 18-test record remains historical evidence; it is not the current full-suite count. Linux regeneration runs in a temporary directory and never replaces the frozen evaluated PNGs. Pixel-for-pixel cross-OS equivalence is not claimed.

## Historical Windows clean-install record

Created a separate copy under work/clean-install-check, excluding .git, node_modules, __pycache__ and .env. Created a fresh Python virtual environment with the bundled Python runtime and no pip-installed Python dependencies. Installed the exact Node lockfile with `npm ci --ignore-scripts --no-audit --no-fund` (2 packages installed).

Executed these actual commands in the clean directory:

```text
.venv\Scripts\python.exe -m unittest discover -s tests -v
node audit-visuals.js
node audit-mutations.js
.venv\Scripts\python.exe run_all.py
```

Results: 18 tests passed; 144 detailed layout audits passed; 5 browser mutation faults caught; combined mutation audit 25/25; deterministic generation manifests matched; 110 unique opaque public tasks exported. No model calls were made by this clean-setup check. Unit tests use labeled mock transport responses inside temporary directories; their console messages are not live model evidence.

The clean environment reused the same installed Windows Edge browser. Another physical machine, Linux browser/font rendering and cross-OS image hashes were not tested. WSL inventory was unavailable in this execution environment. For a machine without Edge, install Chromium with `npx playwright install chromium`. The renderer, layout audit, browser mutation audit and viewer check provide a Chromium fallback; this has not been exercised on another OS.
