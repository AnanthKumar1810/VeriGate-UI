# 90-second judge demo

1. Open `dataset/cloud-eligible-000-base.png` and its semantic twin. Read the identical question in `public.jsonl`; point to the one decisive approval or security change and opposite private answer.
2. Open the nuisance twin. Show that the arrangement changes while all visible facts and the answer stay fixed.
3. Run `python -m unittest discover -s tests -v` and show the mutation tests rejecting wrong labels, twins, leaked answers and policy faults.
4. Open `generation-report.json` to show accepted-base coverage and 6/6 label balance.
5. Open BENCHMARK.md and the cloud evaluation-gemini.json files. The real Gemini pilot made 36 requests: image 11/12 correct, DOM-text 10/12, question-only 12 strict-format failures. Show cloud-completed-000-semantic as an observed wrong NO despite Production/Executed/Present. State that this is a small pilot; finance remains offline only.

The generated screens are synthetic fixtures; the Gemini responses are actual API outputs. Historical OpenAI authentication failures are stored separately.
