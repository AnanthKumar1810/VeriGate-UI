# Phase log — 6 December 2026

## Gemini live evaluation follow-up

Final pilot: 36 requests / 12 cases / 4 matched triplets; image 11/12 correct, DOM-text 10/12, question-only 12 parse failures, zero infrastructure errors in the replacement-model runs. All 13 regression tests passed. Completion screenshot 000-semantic was manually inspected and its reference confirmed. BENCHMARK.md and the input manifest are derived from saved records. The finance datasets remain offline only. No claim of full-dataset evaluation or measured billing is made.

Added a separate Gemini adapter using inline PNG data, a key header read from the environment, bounded output, and explicit model/provider CLI flags. The key was present in the Windows user environment but not inherited by the existing application; it was loaded without displaying or saving it. Model discovery succeeded. The initial legacy model was unavailable to new users (404); its partial error run is archived. The replacement `gemini-3.5-flash-lite` generated real image and control responses. The live pilot uses the first two balanced groups from cloud eligibility and completion with pacing, quotas respected through stop-on-error, and no billing changes. Finance was not sent. Raw results are saved after every request. BENCHMARK.md is recomputed from these actual records by report_gemini.py. Parse failures remain failures rather than being repaired by extracting a convenient answer from prose. See test-results.txt for adapter and pipeline regressions.

## API repair follow-up

The replacement Node fetch transport reached the API and exposed HTTP 401 `expired_secret_key`; direct API diagnosis confirmed the same cause. The repaired evaluator records one rejected request and stops rather than repeating an invalid credential. The earlier nine-request failure log is archived. Actual browser DOM text was exported for all 144 screenshots and wired into the text control. All controls now receive the same explicit policy. Semantic answer flips and triplet correctness have separate names. New regression tests cover authentication stop/checkpoint behavior, control payloads, and consistently wrong answer flips. See `test-results.txt` for the executed results and `API_FIX.md` for diagnosis. The user chose to finish packaging with this blocker recorded; successful model evaluations remain pending replacement credentials.

## Phase 0 — requirements and environment

Official public page: https://hack2skill.com/event/innodata . It states Visual Task Factory requires synthetic images/questions, verified answers and multimodal evaluation; judging weights 25/25/20/15/15; eligibility age 18+ in India, solo or up to four; registration and submission deadline 6 Dec 2026, 11:59 PM IST. The earlier review's claim that solo participation is prohibited was wrong. Participant-only schemas, exact file limits, permitted APIs, and registration status were unavailable. The 54-page Gemini DOCX was referenced in the older ChatGPT conversation but its file bytes were not exposed here; the preceding critical review was read. The December 3 winners strategy report was read locally from `Hackathon_Report_Expanded_Draft.docx`.

## Phase 1 — state model and coverage

`State` has explicit approval, security, environment, execution, record, and banner fields. Eligible, executed and completed are independent predicates. Only feasible states enter candidate selection. Balanced bases are greedily selected for pairwise coverage, recalculated after acceptance. Handwritten adversarial fixtures and tests passed.

## Phase 2 — screenshots

Playwright rendered 144 PNGs from offline HTML. Browser audit checked 1280×900 viewport, no clipping, no hidden nodes, and all expected visible text. One cloud screenshot was manually viewed. Visual sufficiency for every screenshot remains a manual review item.

## Phase 3 — independent oracle

The visible-fact oracle has no generator policy import. Public tasks omit answers and state; private answers include reference facts. Tests compare handwritten cases with both implementations.

## Phase 4 — counterfactuals and mutations

Every accepted semantic twin has exactly one decisive state change and the opposite answer; nuisance twin retains all facts and the answer. Base labels are 6 yes / 6 no in each dataset. Tests inject label, twin, visible-fact, HTML leakage, and policy faults. Pairwise coverage: 58/58 for eligibility and 49/49 for completion in each domain's accepted-base candidate universe.

## Phase 5 — model evaluation

Nine calls were attempted on one cloud triplet: three image, three question-only, three DOM-text. Initial attempt failed due local socket restrictions. A network-enabled retry failed because the remote connection closed before a response. `dataset/evaluation.json` preserves the failure records. No valid model response, accuracy or confidence interval is claimed. The adapter supports group-level metrics and triplet bootstrap once responses exist. No OCR control is claimed.

## Phase 6 — finance

Finance eligibility and completion were generated and browser-audited only after the cloud offline path passed. No interactive agent was added.

## Phases 7–8 — packaging and submission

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
