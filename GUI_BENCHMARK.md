# Dense GUI extension benchmark

Model: `gemini-3.5-flash-lite`. 54/54 case/control slots recorded; 54 have actual provider responses. The original 432-response benchmark is unchanged and reported separately in BENCHMARK.md.

Six balanced matched triplets (18 screenshots) cover cloud and finance in three families: 12-row target lookup, visible row selection, and modal-blocked direct invocation. Base verdicts: 3 YES / 3 NO. Each semantic twin changes exactly one formal state field; nuisance twins reverse table row order while preserving state and question. This is a small capability extension, not broad generalization evidence.

| Family | Control | Correct / attempts | Parsed | Format errors | Infrastructure errors |
|---|---|---:|---:|---:|---:|
| dense | image | 6/6 | 6 | 0 | 0 |
| dense | question_only | 2/6 | 3 | 3 | 0 |
| dense | dom_text | 6/6 | 6 | 0 | 0 |
| selection | image | 6/6 | 6 | 0 | 0 |
| selection | question_only | 0/6 | 0 | 6 | 0 |
| selection | dom_text | 3/6 | 5 | 1 | 0 |
| modal | image | 6/6 | 6 | 0 | 0 |
| modal | question_only | 4/6 | 6 | 0 | 0 |
| modal | dom_text | 2/6 | 6 | 0 | 0 |

## Validation and interpretation

The independent GUI oracle uses declarative condition lists over actual browser facts and imports no generator code. All 18 PNGs passed viewport, font, row-value, radio/highlight and oracle checks; sampled PNGs were visually inspected. All six modal variants were tested before and after dismissal with real sandbox pointer clicks. Selection variants were tested by clicking another radio and observing both native mark and highlight change. These are deterministic UI tests, not autonomous model actions.

The DOM-text control is actual body.innerText. Selection base/semantic twins intentionally have identical text: the checked radio and blue row highlight exist only visually. Therefore the DOM-text control lacks decisive information for those cases; guesses are not proof of visual reasoning. Visible dialog text can establish a blocker, but an unblocked modal task still requires visual selection information absent from plain text. Question-only has no case facts; even a correctly guessed triplet is not evidence of reading a screen. Models receive the same explicit if-and-only-if rule in all controls. No causal comparison is made against the older wording/sample.

Five actual browser mutations test hidden radio marks, lost selection, corrupted target approval, nonblocking overlays and target occlusion. See gui-dataset/mutations.json. Public tasks use opaque filenames in gui-exports/public, with private answers outside that folder. Raw responses and input hashes remain in gui-dataset/evaluation.json; no label or variant metadata is sent to the model.

Temperature 0; maxOutputTokens 256; strict YES/NO parser. Format and infrastructure failures are separated and preserved. This report contains 54/54 provider responses; the core benchmark separately contains 432 responses. Report regeneration makes no model calls. Optional evaluation runners resume missing slots, pace requests and stop on connection or quota errors. No billing settings are changed, and API responses do not establish project billing or actual charges.

Metrics, including triplet bootstrap and pair correctness, are in gui-dataset/summary.json. Only two triplets per family support these rates; confidence intervals do not establish population reliability. Actual OCR, amount/MFA rules, RL training and a model-driven clicking agent remain outside this extension. Nothing was submitted.

## Failure evidence

19 wrong or nonparsed slots are preserved in gui-dataset/errors.json. Review their exact responses, visible browser facts and image references before attributing a cause.

In the recorded run, gui-finance-modal-semantic / DOM-text answered YES although the dialog was present and the browser pointer test confirmed blocking. This is a static invalid-invocation acceptance, not an executed model action. Selection-control NO answers on positive references must instead be interpreted in light of the deliberately omitted visual mark. The image condition matched all 18 references in this small set; that does not prove broad GUI reliability.

Rebuild: generate via verigate.gui.generate(), run `node render-gui.js`, `node audit-gui-mutations.js`, then `python run_gui.py --max-requests 18`. Recompute this report without API calls: `python report_gui.py`.
