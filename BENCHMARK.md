# Benchmark report

Four offline synthetic datasets were generated and audited. Each contains 12 triplets / 36 screenshots. Bases are balanced 6 yes / 6 no. Feasible pairwise coverage across accepted bases is 58/58 for eligibility and 49/49 for completion in both cloud and finance.

## Model results

No model accuracy is available. A live OpenAI API evaluation attempted nine requests for one cloud triplet (image, question-only, DOM-text) and received nine infrastructure failures. The first run was blocked by local network permissions; the second ended with remote connection closure. No response was parsed. The question-only control has no screen facts and therefore should not be interpreted as a legitimate substitute for the image condition. DOM-text is not OCR.

## Example hard negative

`REL-402` may show a successful build banner while its selected release is still in staging, approval pending, execution absent and deployment record absent. The correct answer to completion is no. The banner is intentionally misleading, while the decisive fields remain visible. This is a simulated test case, not an observed model error.

## Interpretation limits

The 144 screenshots are generated fixtures, not real enterprise screenshots. Pairwise coverage applies to the defined six factors and feasible candidate pool, not arbitrary production workflows. The DOM audit validates text presence and clipping but does not prove human or model visual sufficiency. Once live responses are available, report false completion separately from invalid action acceptance and compute intervals over triplets.
