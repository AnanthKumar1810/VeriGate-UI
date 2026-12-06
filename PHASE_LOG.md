# Phase log â€” 6 December 2026

## Dense GUI extension follow-up

Final regression suite: 27 tests passed, including resume without new calls, changed-input rejection, and identical question-only prompt hashes within triplets. Five new browser mutations were caught. Original 432 records and new 54 records each have provider response IDs; no unresolved infrastructure failures remain. Reports verify evaluated input hashes before recomputing scores.

Added immutable Row/GUIState models, dense 12-row cloud/finance tables, visible radio/highlight selection, and blocking review dialogs with real pointer interception. New independent GUI oracle uses declarative condition lists over browser facts and imports no generator code. Six balanced matched triplets generated 18 PNGs. Semantic twins change exactly one approval, selected ID, or modal field; nuisance variants reverse row order. Explicit if-and-only-if policies are rendered on screen and sent identically across controls.

All 54 new Gemini slots returned with no infrastructure/quota errors: image 18/18 correct, DOM-text 11/18 (1 format failure), question-only 6/18 (9 format failures). The original 432-response run remains frozen. New image/prompt hashes and raw responses are in gui-dataset/evaluation.json; observed failures are retained in errors.json. API calls were paced in three bounded 18-call batches, never changing billing. The combined two-set total is 486 response slots, not a pooled statistical score.

Browser tests cover actual selection changes and blocked/unblocked modal clicks; 5/5 new rendering mutations are caught. Manual inspection is in GUI_REVIEW.md. New unit/reference/control tests extend the regression suite. viewer.html now includes all 54 triplets. New opaque public export is in gui-exports/public, with private answers outside public/. Commands: generate via verigate.gui.generate(); node render-gui.js; node audit-gui-mutations.js; python run_gui.py --max-requests 18 --delay 4.5 (three batches); python report_gui.py; python report_full.py; python build_viewer.py; python export_gui.py. Nothing was submitted.

## Final completion pass (supersedes historical checkpoint notes below)

Final recorded result: 432/432 provider responses, zero unresolved infrastructure failures. Image: 98/144 correct; DOM-text: 84/144; question-only: 20/144 across all attempts, with 33 parsed and 111 strict-format failures. All wrong parsed image/DOM answers were false negatives; no false completion or invalid action acceptance was observed in those two controls (denominators in summary). The three invalid-action YES answers occurred in question-only. BENCHMARK.md, benchmark-summary.json and error-review.json are derived from the final records. All 20 tests and the 25-mutant audit passed. Source and ZIP packaging are the final remaining local steps; submission remains explicitly disabled.

The original Gemini source report was retrieved through connected Drive and read; SOURCE_MAPPING.md records the applied recommendations and rejected scope/claim inflation. Added strict state validation, a separate declarative JSON oracle, 15 handwritten scenarios tested in both domains, import isolation, and checks against actual browser facts. The detailed browser audit passed all 144 PNGs, including exact screenshot-to-renderer hashes. The 25 production/browser mutations were caught. The public exporter now removes group/variant labels and deduplicates 144 grouped examples into 110 opaque tasks; private truth stays outside public/. Tests now include resume behavior, public export and exact paired-statistic denominators.

A full 432-slot Gemini run was started by reusing the 36 saved pilot responses. The first long sweep suffered 311 transport failures before HTTP responses. These are archived in full-evaluation-first-attempt.json. A fresh connection succeeded, so remaining cases were retried in bounded, paced batches of 54 with circuit-breaker stops on connection/quota errors. The latest full-evaluation.json is authoritative; the full report is rebuilt by report_full.py, not manually invented. Successful and format-failed responses were retained. No billing settings were changed. Finance's inherited cloud banner was corrected and its screenshots regenerated before successful finance requests; cloud inputs remained frozen.

Fresh local installation: a separate directory and new Python venv, npm ci from the lockfile, tests, layout audit, mutations and run_all.py passed (CLEAN_SETUP.md). This is the same Windows laptop, not a second machine. The local viewer's group switch, image loading and reference toggle were browser-tested. The 12-image manual review and reinspection of the corrected finance triplet are logged in MANUAL_REVIEW.md.

Commands executed in this pass:

```text
python -u run_full.py --interval 4.5 --workers 3 --max-requests 396
python -u run_full.py --interval 4.5 --workers 2 --max-requests 54
python -u run_full.py --interval 4.5 --workers 4 --max-requests 54  (bounded continuation batches)
node audit-visuals.js                 144 passed
node audit-mutations.js               5/5 browser faults caught
python audit_mutations.py             25/25 combined faults caught
python -m unittest discover -s tests -v   20 passed
python export_public.py               110 unique public tasks / 144 private grouped examples
npm ci --ignore-scripts --no-audit --no-fund  clean local install passed
python run_all.py                     offline verification passed in fresh environment
python build_viewer.py
node verify-viewer.js                 passed
python refresh_coverage.py            all-feasible gaps explicitly recorded
python report_full.py                 derives actual scores, errors and hard negatives
```

External blockers remain in BLOCKERS.md: participant-specific dashboard rules, an OpenAI key for that optional comparison, and a second physical machine/cross-OS test. Prompt wording and repeated-input limitations are disclosed in PROMPT_REVIEW.md. Optional dense GUI, actual OCR and agent/RL features are outside this revised static build. No submission has been made.

## Gemini live evaluation follow-up

Final pilot: 36 requests / 12 cases / 4 matched triplets; image 11/12 correct, DOM-text 10/12, question-only 12 parse failures, zero infrastructure errors in the replacement-model runs. All 13 regression tests passed. Completion screenshot 000-semantic was manually inspected and its reference confirmed. BENCHMARK.md and the input manifest are derived from saved records. The finance datasets remain offline only. No claim of full-dataset evaluation or measured billing is made.

Added a separate Gemini adapter using inline PNG data, a key header read from the environment, bounded output, and explicit model/provider CLI flags. The key was present in the Windows user environment but not inherited by the existing application; it was loaded without displaying or saving it. Model discovery succeeded. The initial legacy model was unavailable to new users (404); its partial error run is archived. The replacement `gemini-3.5-flash-lite` generated real image and control responses. The live pilot uses the first two balanced groups from cloud eligibility and completion with pacing, quotas respected through stop-on-error, and no billing changes. Finance was not sent. Raw results are saved after every request. BENCHMARK.md is recomputed from these actual records by report_gemini.py. Parse failures remain failures rather than being repaired by extracting a convenient answer from prose. See test-results.txt for adapter and pipeline regressions.

## API repair follow-up

The replacement Node fetch transport reached the API and exposed HTTP 401 `expired_secret_key`; direct API diagnosis confirmed the same cause. The repaired evaluator records one rejected request and stops rather than repeating an invalid credential. The earlier nine-request failure log is archived. Actual browser DOM text was exported for all 144 screenshots and wired into the text control. All controls now receive the same explicit policy. Semantic answer flips and triplet correctness have separate names. New regression tests cover authentication stop/checkpoint behavior, control payloads, and consistently wrong answer flips. See `test-results.txt` for the executed results and `API_FIX.md` for diagnosis. The user chose to finish packaging with this blocker recorded; successful model evaluations remain pending replacement credentials.

## Phase 0 â€” requirements and environment

Official public page: https://hack2skill.com/event/innodata . It states Visual Task Factory requires synthetic images/questions, verified answers and multimodal evaluation; judging weights 25/25/20/15/15; eligibility age 18+ in India, solo or up to four; registration and submission deadline 6 Dec 2026, 11:59 PM IST. The earlier review's claim that solo participation is prohibited was wrong. Participant-only schemas, exact file limits, permitted APIs, and registration status were unavailable. The 54-page Gemini DOCX was referenced in the older ChatGPT conversation but its file bytes were not exposed here; the preceding critical review was read. The December 3 winners strategy report was read locally from `Hackathon_Report_Expanded_Draft.docx`.

## Phase 1 â€” state model and coverage

`State` has explicit approval, security, environment, execution, record, and banner fields. Eligible, executed and completed are independent predicates. Only feasible states enter candidate selection. Balanced bases are greedily selected for pairwise coverage, recalculated after acceptance. Handwritten adversarial fixtures and tests passed.

## Phase 2 â€” screenshots

Playwright rendered 144 PNGs from offline HTML. Browser audit checked 1280Ã—900 viewport, no clipping, no hidden nodes, and all expected visible text. One cloud screenshot was manually viewed. Visual sufficiency for every screenshot remains a manual review item.

## Phase 3 â€” independent oracle

The visible-fact oracle has no generator policy import. Public tasks omit answers and state; private answers include reference facts. Tests compare handwritten cases with both implementations.

## Phase 4 â€” counterfactuals and mutations

Every accepted semantic twin has exactly one decisive state change and the opposite answer; nuisance twin retains all facts and the answer. Base labels are 6 yes / 6 no in each dataset. Tests inject label, twin, visible-fact, HTML leakage, and policy faults. Pairwise coverage: 58/58 for eligibility and 49/49 for completion in each domain's accepted-base candidate universe.

## Phase 5 â€” model evaluation

Nine calls were attempted on one cloud triplet: three image, three question-only, three DOM-text. Initial attempt failed due local socket restrictions. A network-enabled retry failed because the remote connection closed before a response. `dataset/evaluation.json` preserves the failure records. No valid model response, accuracy or confidence interval is claimed. The adapter supports group-level metrics and triplet bootstrap once responses exist. No OCR control is claimed.

## Phase 6 â€” finance

Finance eligibility and completion were generated and browser-audited only after the cloud offline path passed. No interactive agent was added.

## Phases 7â€“8 â€” packaging and submission

The repo, dataset PNGs, tests, architecture, benchmark report, demo script, and checklist are in this artifact. The project has not been submitted. A clean external setup remains to be tried on another machine, including browser installation and a valid model API call.

## Actual commands and results

```text
python -m unittest discover -s tests -v         8 tests passed, including from extracted ZIP
python -m verigate generate --out dataset --domain cloud --question eligible --count 12    36 examples; 58/58 pairwise
python -m verigate generate --out dataset-cloud-completed --domain cloud --question completed --count 12    36; 49/49
python -m verigate generate --out dataset-finance-eligible --domain finance --question eligible --count 12    36; 58/58
python -m verigate generate --out dataset-finance-completed --domain finance --question completed --count 12    36; 49/49
node render-screenshots.js <each dataset>        36 audited PNGs each
python -m verigate evaluate --dataset dataset --model gpt-4.1-mini --limit 3    9 infrastructure failures; 0 valid
```

## Winners report recommendations applied

The December 3 rewritten research report describes a pattern, not a guarantee of winning: a narrow task with a deterministic check, negative tests for the verifier, offline replay, traceable evidence, and a short live demo. This build maps those to the independent oracle, mutation tests, bundled generated dataset, phase log and `DEMO.md`. We did not treat report scores or other teams' claimed metrics as our results.

## Next actions

1. Confirm participant dashboard schema and upload limits after registration.
2. Complete a successful live model evaluation and review errors by triplet.
3. Manually inspect a representative sample of every visual variant, then upload only the required public artifacts through the participant dashboard.


## Submission preparation - 6 December 2026

The authenticated dashboard and linked official guide were inspected. The guide places Harbor, starter repositories and coding-task validation under Track 1, while this project follows Track 2. The dashboard requires two 1,024-character text fields, a public repository URL, a demo video URL and a PDF deck up to 5 MB. No fields were entered or submitted. The user approved the VeriGate-UI team name.

A versioned Playwright Docker image built successfully. The full offline pipeline ran through the Docker Engine API with network disabled, no API keys, and 1 GiB shared memory: 162 rendered/audited screenshots, core and GUI mutation checks, 27 passing tests, 110 unique core exports and 18 GUI exports; exit status 0. Actual logs and equivalent reviewer commands are in submission/. The organizer's deck template was copied and populated, then exported and visually reviewed; clipping found in the first draft was corrected. A detailed technical brief and character-checked form drafts were added. Outdated dashboard-access and pending-evaluation statements were corrected in current status documents; earlier phase entries remain historical records. Public publication and final artifact evidence are recorded separately in submission/SUBMISSION_READINESS.md. No new model calls or hackathon submission were made.


### Public release and recorded demo

Published the reviewed source and submission materials to AnanthKumar1810/VeriGate-UI. GitHub-hosted Ubuntu Docker job 47666567297 passed for implementation commit fc97e7f169d680f54c8a73dbc1da4ac661a18e2e. Recorded a real 147.64-second, 1600x1000 captioned walkthrough with actual offline process output and local browser interactions; no model calls. Playback and sampled frames were checked. The form drafts now include the public video URL. Publication scan found zero common credential signatures across current files and 460 historical Git blobs. Final publication, ZIP and extracted-archive checks are recorded in the release manifest. Participant confirmation, user approval and the actual hackathon submission remain pending.


### Final report and video packaging

The report generators now preserve the verified dashboard/Docker status when rebuilding the benchmark documents. Both reports rebuilt with unchanged metric JSON. An H.264 MP4 copy preserves the actual uncut demo for manual upload; no new model calls were made.
