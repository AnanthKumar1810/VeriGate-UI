# 90-second judge demo

GUI extension walkthrough: open gui-cloud-selection and gui-finance-modal in viewer.html. Show the radio/highlight semantic change, reversed-row nuisance, and modal blocking the actual local primary action until dismissal. Open GUI_BENCHMARK.md for the separate 54-response evidence: image 18/18, DOM-text 11/18 (1 format failure), question-only 6/18 (9 format failures). The small GUI set and legacy benchmark have different policies/samples; do not pool them or claim generalized reliability. Nothing has been submitted.

Use viewer.html and the latest BENCHMARK.md; older pilot figures below are historical and must not be presented as the final full run.

1. Open a cloud and finance triplet in the viewer. Show the same question, one decisive semantic fact change, and the nuisance reordering.
2. Toggle the private reference answer, then point to the visible facts that determine eligibility or completion. Explain the separate predicates.
3. Open mutation-report.json and visual-layout-audit.json: 25/25 injected faults caught and all 144 screenshots audited. Show SOURCE_MAPPING.md for the scope difference from the original research proposal.
4. Open BENCHMARK.md and full-evaluation.json. State the actual returned-slot count and per-control scores from the latest report. Show an observed wrong answer from hard-negatives.jsonl and its full-resolution screenshot. No claim of internal reasoning or cheating.
5. Run `python run_all.py` without a key to demonstrate offline verification. Explain 110 unique public tasks within 144 grouped examples, conservative statistical clustering, and the external blockers in BLOCKERS.md.

No submission has been performed. This is a recorded-evidence demonstration of a scoped synthetic task factory.

## Historical pilot walkthrough

1. Open `dataset/cloud-eligible-000-base.png` and its semantic twin. Read the identical question in `public.jsonl`; point to the one decisive approval or security change and opposite private answer.
2. Open the nuisance twin. Show that the arrangement changes while all visible facts and the answer stay fixed.
3. Run `python -m unittest discover -s tests -v` and show the mutation tests rejecting wrong labels, twins, leaked answers and policy faults.
4. Open `generation-report.json` to show accepted-base coverage and 6/6 label balance.
5. Open BENCHMARK.md and the cloud evaluation-gemini.json files. The real Gemini pilot made 36 requests: image 11/12 correct, DOM-text 10/12, question-only 12 strict-format failures. Show cloud-completed-000-semantic as an observed wrong NO despite Production/Executed/Present. State that this is a small pilot; finance remains offline only.

The generated screens are synthetic fixtures; the Gemini responses are actual API outputs. Historical OpenAI authentication failures are stored separately.
