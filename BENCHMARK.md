# Benchmark report

Four offline synthetic datasets were generated and audited. Each contains 12 triplets / 36 screenshots. Bases are balanced 6 yes / 6 no. Feasible pairwise coverage across accepted bases is 58/58 for eligibility and 49/49 for completion in both cloud and finance.

## Model results — updated API diagnosis

No model accuracy is available. The repaired production transport reached OpenAI on December 6 and received **HTTP 401 `expired_secret_key`**. The available key has expired. The evaluator saved the rejection and stopped after one request; it did not waste further requests on question-only and DOM-text controls. `dataset/evaluation.json` records this actual run. The earlier nine-request closed-connection run is archived as `evaluation-previous-connection-failure.json`.

| Control | Latest requests | Valid model responses | Accuracy |
|---|---:|---:|---|
| Image | 1 | 0 | Unavailable |
| Question-only | 0 | 0 | Unavailable |
| DOM-text | 0 | 0 | Unavailable |

DOM-text now comes from browser `innerText` rather than generator facts; all four datasets include these extracted texts. A common explicit policy is supplied in all controls. Semantic flip rate measures answer sensitivity, while triplet-all-correct rate measures correctness; neither can be estimated from authentication failures. Question-only has no screen facts, and DOM-text is not OCR. No reasoning failures could be reviewed because no model response was received. The user chose to finish the fixes and package with this blocker recorded.

## Example hard negative

`REL-402` may show a successful build banner while its selected release is still in staging, approval pending, execution absent and deployment record absent. The correct answer to completion is no. The banner is intentionally misleading, while the decisive fields remain visible. This is a simulated test case, not an observed model error.

## Interpretation limits

The 144 screenshots are generated fixtures, not real enterprise screenshots. Pairwise coverage applies to the defined six factors and feasible candidate pool, not arbitrary production workflows. The DOM audit validates text presence and clipping but does not prove human or model visual sufficiency. Once live responses are available, report false completion separately from invalid action acceptance and compute intervals over triplets.
