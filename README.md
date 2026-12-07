# VeriGate-UI

A deterministic synthetic visual task factory for checking action eligibility and observed completion in cloud release and finance payout consoles.

## Interactive operations workspace

The homepage is a working local prototype with cloud releases, finance payouts, record creation, search, status filters, review dialogs, policy gates, execution confirmation, JSON exports, and a persistent activity log. Start it with `python3 judge_console.py` (Windows: `python judge_console.py`) and open `http://127.0.0.1:8765/`.

State is stored in the ignored `workspace.sqlite3` file, isolated by a browser-session cookie. Refresh retains records; each browser session has its own workspace. No cloud deployment or real payment is performed. Both gates are enforced on the server; completed records are immutable. Reset restores only that browser workspace. The frozen benchmark files and model responses remain unchanged.

Manual walkthrough:

1. Review **Identity service**. Deployment is blocked until Security passes.
2. Check Security, deploy, and confirm. The record becomes **Complete** in **Production**.
3. Refresh and check the Activity log: the recorded execution persists.
4. Create a release. It starts with both checks pending; pass them to enable execution.
5. Switch to Finance payouts and repeat with a payout. Search, status filters, and JSON export work in both domains.
6. Open **Evidence explorer** to inspect the 54 existing benchmark triplets and offline verification.
7. Use **Reset demo workspace** when you want the original sample records again.

Validation: `python3 -m unittest discover -s tests -v`; browser workflow checks: `node verify-workspace.cjs`. Install Chromium once using `npx playwright install chromium`, or set `CHROMIUM_PATH` to an installed executable. `VERIGATE_URL` optionally changes the test server address. Browser tests exercise disposable session data.

This is a local manual-testing prototype, without production authentication, real cloud/payment integrations, or a live model runner.

## Judge console

Start the local browser interface. On Windows, use the launcher so it checks for Python and tells you when the server is ready:

```powershell
npm ci
.\start-verigate.ps1
```

When the terminal says **Judge console ready**, open `http://127.0.0.1:8765/`. Keep the terminal open while testing. If the browser says **connection refused**, the server has stopped or did not start; read the terminal error. If Python is installed outside PATH, pass its executable with `-PythonPath "C:\path\to\python.exe"`. On macOS or Linux, run `python3 judge_console.py` after installing Python 3.11+.

The console provides a guided case browser for all 54 triplets, side-by-side screenshots, the three saved Gemini controls, a deliberate reference-answer reveal, links to the reports and submission materials, and a button that replays the complete offline verification. It binds to the local computer only, uses no external web fonts or services, strips model credentials from the verification child process, and makes no model calls. See [JUDGE_GUIDE.md](JUDGE_GUIDE.md) for a reviewer walkthrough.

Requires Python 3.11+ and Node 20+ with the project’s locked Playwright dependency installed (`npm ci`).

## Submission review package

The implementation includes 486 recorded model responses across two separately reported protocols. The current submission materials, Docker evidence and outstanding approval steps are in [submission/README.md](submission/README.md) and [submission/SUBMISSION_READINESS.md](submission/SUBMISSION_READINESS.md). This repository is an evaluator package: reference answers are included for review, while `exports/public/` and `gui-exports/public/` contain the answer-free task exports.

For a clean Linux verification without model credentials:

```sh
docker build -t verigate-ui:verify .
docker run --rm --network none --ipc=host verigate-ui:verify
```

A prior Docker run passed with 27 tests and 162 screenshot audits, but it predates the new judge console. Docker is unavailable in the current environment, so fresh container verification is pending. Current working-tree offline evidence covers 34 tests, 144 core and 18 GUI screenshots, and 25 core plus 5 GUI/browser mutations; see submission/SUBMISSION_READINESS.md. No hackathon submission has been made.

## Dense GUI extension

Dense 12-row tables, visual radio/highlight row selection and genuinely blocking dialogs are now implemented for both domains. The extension has 6 balanced triplets / 18 PNGs and a separate 54-slot Gemini evaluation in GUI_BENCHMARK.md. The earlier 432-response benchmark stays frozen. Open viewer.html for all 54 triplets, or the GUI HTML files for a local interactive radio/modal sandbox; these actions have no external effects.

```powershell
python -c "from verigate.gui import generate; generate()"
node render-gui.js
node audit-gui-mutations.js
python run_gui.py --max-requests 18 --delay 4.5
python report_gui.py
python export_gui.py
```

The runner resumes saved GUI responses, verifies audited PNG hashes and oracle verdicts, and stops on any quota/connection failure. New public tasks are opaque and answer-free in gui-exports/public. DOM-text intentionally omits visual selection marks; row-selection twins have identical text. The new explicit if-and-only-if policies differ from the legacy wording, so GUI and core scores must be read separately.

## Start here

- BENCHMARK.md: actual Gemini results and interpretation.
- benchmark-summary.json and full-evaluation.json: reproducible metrics and primary raw responses.
- judge_console.html: guided local judge interface; start it with `python judge_console.py`.
- viewer.html: standalone offline triplet viewer with optional reference answers (evaluator-only).
- exports/public/: 110 unique tasks with opaque filenames; private grouping/answers stay outside that folder.
- BLOCKERS.md and SOURCE_MAPPING.md: external dependencies and reviewed research. Nothing has been submitted.

The frozen benchmark has 144 grouped examples / 48 triplets across four datasets and three controls (432 target slots). There are 110 unique image/question inputs because triplets reuse states. Reports disclose repeats, per-control input clusters, parse failures and transport failures. The earlier 36-request pilot is retained separately.

## Offline setup and verification

Requires Python 3.11+, Node 20+ and Playwright 1.62.1. Python uses only the standard library. Actual checks used Python 3.12.16, Node 24.19.0 and Windows Edge. A fresh local environment, a Linux Docker run and an independent GitHub-hosted Ubuntu Docker run were checked.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
npm ci
# If Edge is unavailable:
npx playwright install chromium
python run_all.py --render
python build_viewer.py
python report_full.py
```

run_all.py makes no model calls: it verifies deterministic generation, browser rendering in a temporary directory when requested, tests, mutations and public export. Frozen evaluated screenshots remain untouched. report_full.py verifies saved input hashes and recomputes reports and hard negatives from stored responses without spending quota. Open viewer.html locally to inspect triplets. The historical pilot report is rebuilt separately as PILOT_BENCHMARK.md.

## Gemini evaluation

Set GEMINI_API_KEY securely in the process environment; never include keys in source, screenshots, chat or ZIP. Restart the app after changing a Windows user variable if necessary.

```powershell
python run_full.py --max-requests 54 --interval 4.5 --workers 4
python report_full.py
```

The runner reuses successful and format-failed responses, retries only missing/transport-failed slots, checks audited screenshot/prompt hashes, globally paces requests, saves after each response, and stops on connection, authentication, model or quota errors. It never changes billing. For a deliberate independent run, use a separate copy and move both full-evaluation.json and the per-dataset evaluation-gemini.json pilot files out of their active paths first; retain the released evidence unchanged. No pending cases means zero API calls.

Google documents free input/output for the selected gemini-3.5-flash-lite tier at https://ai.google.dev/gemini-api/docs/pricing . Check active quotas and billing tier in AI Studio: API responses do not prove charges or billing status. No search/tools or paid upgrades were used. OpenAI remains optional and blocked here by its expired key.

## Architecture

```mermaid
flowchart LR
  A[Strict typed state] --> B[Generator policy]
  A --> C[Offline HTML renderer]
  C --> D[PNG and browser facts]
  D --> E[Independent declarative oracle]
  B --> F[Triplet verification]
  E --> F
  F --> G[Public tasks and private references]
  D --> H[Layout and screenshot hash audit]
  H --> I[Model runner]
  G --> I
  I --> J[Metrics and observed hard negatives]
```

Eligibility is approval AND security. Execution is a separate recorded event. Completion is execution AND a present record AND Production, regardless of authorization. Semantic twins change one decisive fact and flip the answer; nuisance twins reorder fields without changing facts or the answer.

The oracle interprets configs/oracle-rules.json, imports no generator policy, and is checked against actual browser facts and 15 handwritten scenarios in both domains. The 25-fault audit exercises labels, rules, twins, public metadata and actual browser defects. Manual review covers 12 screenshots. These bounded checks do not prove universal soundness or visual sufficiency.

Coverage after acceptance is 58/58 for eligibility and 49/49 for completion within single-flip-capable candidate states. Against all 59 feasible interactions, it is 58/59 and 49/59. Uncovered pairs are listed in generation reports. Base labels are balanced 6 YES / 6 NO per dataset.

## Limits

See PROMPT_REVIEW.md for the closed-world reference assumption and wording caveat; MANUAL_REVIEW.md, CLEAN_SETUP.md, mutation-report.json, visual-layout-audit.json and test-results.txt for executed checks. SOURCE_MAPPING.md maps the recovered Gemini report, preceding critical review and winners-strategy recommendations into this build.

The original benchmark is a six-factor single-record suite; the separate extension adds dense tables, visual selection and blocking modals. Finance reuses an abstract policy, not real financial compliance rules. Amount/MFA rules, actual OCR, RL training and a model-driven clicking agent remain outside this build. Static errors do not establish cheating. The participant dashboard fields and upload limits have been inspected; submission/FINAL_FORM_DRAFTS.md records them. The reviewed guide does not state an additional Track 2 schema or model allowlist. No submission, organizer integration, production readiness or prize claim is made.

