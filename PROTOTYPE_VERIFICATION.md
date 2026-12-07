# Operations prototype verification

Checked on 2026-12-07 with Python 3.12.16, Node 24.22.3, Playwright 1.62.1 and headless Chromium 158 on Linux.

## Passed

- `python3 run_all.py --render`: deterministic regeneration, 144 core screenshots and detailed layout audits, 18 GUI screenshots and modal-pointer checks, 25/25 core mutations, browser rendering mutations, 5/5 GUI/browser mutations, 36 Python tests, and public exports.
- `node verify-workspace.cjs`: actual desktop and mobile browser interaction, no page JavaScript errors. Covers blocked execution, cloud and finance execution, approval/security changes, gate revocation, completed state, refresh persistence, record creation and HTML escaping, search, status filters, JSON download, activity history, reset cancellation and confirmation, invalid API payloads, cross-origin rejection, session isolation, and loading the 54-triplet evidence explorer.
- Desktop reviewed at 1440×1050; mobile checked at 390×844 with no document-level horizontal overflow. The records table scrolls horizontally on narrow screens.
- `git diff --check` and JavaScript syntax checks pass.

## Manual start

Run `python judge_console.py` on Windows or `python3 judge_console.py` on Linux/macOS, keep the terminal open, and open http://127.0.0.1:8765/.

Review Identity service, enable its pending security check, deploy and confirm. Refresh: completion and activity remain. Create a record to test both pending gates; visit Finance payouts to exercise the matching flow. The Evidence explorer retains the existing benchmark viewer and offline verification controls.

## Boundaries

Local SQLite-backed synthetic workflows. No real payouts/deployments, production authentication, live model requests, or organizer integration. Historical benchmark results and screenshots are preserved. No live public deployment was made. Browser workflows use a fresh disposable session; the SQLite file is ignored by Git.
