# VeriGate-UI full benchmark

GUI extension update: dense 12-row tables, visible row selection and blocking modals are implemented and independently tested in both domains. 54/54 GUI response slots are recorded separately in GUI_BENCHMARK.md. The original 432-response results below remain unchanged; the two protocols are not pooled.


Model: `gemini-3.5-flash-lite`. Recorded 432/432 case-control slots across 144 grouped examples (48 triplets); 432 have provider responses. 110 unique image/question inputs: 34 examples repeat inputs in other triplets. Public export deduplicates them. See raw full-evaluation.json for response IDs, usage and failures.

| Dataset | Control | Correct / attempts | Parsed | Format failures | Infrastructure failures |
|---|---|---:|---:|---:|---:|
| dataset | image | 31/36 | 36 | 0 | 0 |
| dataset | question_only | 4/36 | 8 | 28 | 0 |
| dataset | dom_text | 21/36 | 36 | 0 | 0 |
| dataset-cloud-completed | image | 21/36 | 36 | 0 | 0 |
| dataset-cloud-completed | question_only | 7/36 | 10 | 26 | 0 |
| dataset-cloud-completed | dom_text | 21/36 | 36 | 0 | 0 |
| dataset-finance-eligible | image | 25/36 | 36 | 0 | 0 |
| dataset-finance-eligible | question_only | 4/36 | 6 | 30 | 0 |
| dataset-finance-eligible | dom_text | 21/36 | 36 | 0 | 0 |
| dataset-finance-completed | image | 21/36 | 36 | 0 | 0 |
| dataset-finance-completed | question_only | 5/36 | 9 | 27 | 0 |
| dataset-finance-completed | dom_text | 21/36 | 36 | 0 | 0 |

## Protocol and interpretation

Temperature 0, maxOutputTokens 256; identical policy/question text across controls, raw inline PNG only for image, browser innerText only for DOM-text. Strict YES/NO parsing is frozen: explanatory refusals remain format failures. No post hoc extraction of trailing answers. Infrastructure retries replace failed slots only; successful and format-failed responses are retained. The first transport-failure attempt is archived, not counted as a second model observation. No paid billing settings were changed; provider responses do not prove billing tier or charges.

The first sweep recorded 311 transport failures before HTTP responses. Those attempts are preserved in full-evaluation-first-attempt.json and excluded from primary response accuracy; fresh bounded batches retried failed slots only. The runner now stops on transport errors rather than wasting subsequent requests. Reported primary token total: 210333. Actual monetary cost is unavailable, not fabricated. Latency was added for later requests only; see the explicit observation count in benchmark-summary.json.

Per-dataset parsed and all-attempt accuracy, counterfactual pair accuracy, sensitivity, nuisance consistency, false completion/invalid action denominators, and triplet bootstrap intervals are in benchmark-summary.json. Shared-input cluster bootstrap additionally joins triplets that reuse an image/question, addressing dependence from repeated cases. Exact McNemar p-values are descriptive because shared inputs and the synthetic sample limit inferential claims. Differences between image and DOM text do not isolate visual reasoning causally: layout and tokenization differ.

Rules are separate declarative JSON trees and are checked against actual browser-extracted visible values. Fifteen handwritten scenarios are exercised in both domains. Layout audit covers 144 screenshots; manual review covers 12. Mutation audit injects 25 faults through production validators and browser checks. This is a six-factor synthetic benchmark; it remains separate from the new dense GUI extension and does not cover the proposal’s complete seven-factor space. No RL training, autonomous action, actual OCR, or cheating claim is made. Coverage is 58/58 or 49/49 only within single-flip-capable candidate states; against all 59 feasible interactions, it is 58/59 for eligibility and 49/59 for completion. Excluded cases cannot satisfy the one-change answer-flip triplet rule; uncovered pairs are listed explicitly in generation reports.

The finance banner was corrected before successful finance calls. Cloud inputs were frozen. 110 unique public tasks with opaque IDs are in exports/public; private grouping and answers remain outside that folder.

The prompt uses only when/requires; the reference treats these as closed-world complete definitions. See PROMPT_REVIEW.md: conservative NO answers may reflect extra assumed conditions, so they are disagreements with this reference rather than proven perception errors. A clearer future prompt is provided separately and is not mixed into primary results.

## Failure review

Observed categories: {'format': 111, 'false_negative': 116, 'invalid_action_acceptance': 3}. All wrong parsed image/DOM responses are exported to hard-negatives.jsonl with visible facts and image references; format and infrastructure errors are in error-review.json. No wrong model answer was relabeled to improve scores.

## Remaining blockers and scope limits

- The participant dashboard fields and 5 MB PDF limit were inspected. The official guide separates Track 1 Harbor requirements from Track 2 visual deliverables; no additional Track 2 schema or model allowlist is stated. See submission/FINAL_FORM_DRAFTS.md.
- OpenAI comparison remains blocked by the expired key. Only the authorized Gemini model is evaluated.
- Fresh local setup, Linux Docker verification and an independent GitHub-hosted Ubuntu Docker check have passed; see submission/DOCKER_VERIFICATION.md. Cross-OS pixel equivalence is not claimed, and frozen evaluated PNGs remain unchanged.
- No submission has been made. See SOURCE_MAPPING.md and BLOCKERS.md for the reviewed research and explicit scope decisions.

Recompute this report without API calls: `python report_full.py`. Resume missing/transport-failed cases: `python run_full.py --max-requests 54`. Set GEMINI_API_KEY securely first.
