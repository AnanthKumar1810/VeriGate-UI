# 90-second judge demo

1. Open `dataset/cloud-eligible-000-base.png` and its semantic twin. Read the identical question in `public.jsonl`; point to the one decisive approval or security change and opposite private answer.
2. Open the nuisance twin. Show that the arrangement changes while all visible facts and the answer stay fixed.
3. Run `python -m unittest discover -s tests -v` and show the mutation tests rejecting wrong labels, twins, leaked answers and policy faults.
4. Open `generation-report.json` to show accepted-base coverage and 6/6 label balance.
5. State plainly that the stored model evaluation contains infrastructure failures, not a measured model accuracy. A successful live call is still needed.

This is an offline fixture demo. It does not demonstrate a model making an error unless a real recorded response is later available.
