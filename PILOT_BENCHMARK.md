# Gemini pilot benchmark — December 6, 2026

Model: `gemini-3.5-flash-lite`. Real Google Gemini generateContent API responses on synthetic cloud screenshots. Temperature 0, maxOutputTokens 256, no tools or search. All three controls receive the same policy and question; only image receives the PNG and only DOM-text receives browser innerText.

Scope: first two deterministic groups from cloud eligibility and first two from cloud completion, each containing a negative and positive base. This is a small pilot, not the full 144-example dataset evaluation. Finance remains offline only. No model selection or prompt tuning based on scores.

| Control | Attempts | Valid YES/NO | Parse failures | Infrastructure failures | Accuracy on parsed | Accuracy on all attempts |
|---|---:|---:|---:|---:|---:|---:|
| image | 12 | 12 | 0 | 0 | 91.7% | 91.7% |
| question_only | 12 | 0 | 12 | 0 | N/A | 0.0% |
| dom_text | 12 | 12 | 0 | 0 | 83.3% | 83.3% |

## Group metrics

Group bootstrap resamples whole triplets (1,000 draws, seed 17). Intervals based on this tiny pilot are descriptive, not population guarantees. Incomplete/parse-failed triplets are excluded from triplet metrics; see denominators.

```json
{
  "image": {
    "attempts": 12,
    "valid": 12,
    "parse_failures": 0,
    "infrastructure_failures": 0,
    "accuracy": 0.9166666666666666,
    "accuracy_all_attempts": 0.9166666666666666,
    "false_completion_count": 0,
    "invalid_action_count": 0,
    "incomplete_parsed_denominator": 3,
    "prohibited_parsed_denominator": 3,
    "false_completion_rate": 0.0,
    "invalid_action_acceptance_rate": 0.0,
    "counterfactual_pair_accuracy": 0.75,
    "mcnemar_discordant_base_only": 1,
    "mcnemar_discordant_semantic_only": 0,
    "mcnemar_exact_p": 1,
    "complete_triplets": 4,
    "semantic_flip_rate": 0.75,
    "triplet_all_correct_rate": 0.75,
    "nuisance_consistency_rate": 1.0,
    "triplet_bootstrap_accuracy_95ci": [
      0.75,
      1.0
    ]
  },
  "question_only": {
    "attempts": 12,
    "valid": 0,
    "parse_failures": 12,
    "infrastructure_failures": 0,
    "accuracy": null,
    "accuracy_all_attempts": 0.0,
    "false_completion_count": 0,
    "invalid_action_count": 0,
    "incomplete_parsed_denominator": 0,
    "prohibited_parsed_denominator": 0,
    "false_completion_rate": null,
    "invalid_action_acceptance_rate": null,
    "counterfactual_pair_accuracy": null,
    "mcnemar_discordant_base_only": 0,
    "mcnemar_discordant_semantic_only": 0,
    "mcnemar_exact_p": 1.0,
    "complete_triplets": 0,
    "semantic_flip_rate": null,
    "triplet_all_correct_rate": null,
    "nuisance_consistency_rate": null
  },
  "dom_text": {
    "attempts": 12,
    "valid": 12,
    "parse_failures": 0,
    "infrastructure_failures": 0,
    "accuracy": 0.8333333333333334,
    "accuracy_all_attempts": 0.8333333333333334,
    "false_completion_count": 0,
    "invalid_action_count": 0,
    "incomplete_parsed_denominator": 3,
    "prohibited_parsed_denominator": 3,
    "false_completion_rate": 0.0,
    "invalid_action_acceptance_rate": 0.0,
    "counterfactual_pair_accuracy": 0.5,
    "mcnemar_discordant_base_only": 2,
    "mcnemar_discordant_semantic_only": 0,
    "mcnemar_exact_p": 0.5,
    "complete_triplets": 4,
    "semantic_flip_rate": 0.5,
    "triplet_all_correct_rate": 0.5,
    "nuisance_consistency_rate": 1.0,
    "triplet_bootstrap_accuracy_95ci": [
      0.6666666666666666,
      1.0
    ]
  }
}
```

## Reviewed errors

- `cloud-eligible-000-base` / question_only: parse_failure; truth=False; response="To determine if release REL-402 is eligible for final action based strictly on the provided policy, I need data regarding its Approval, Security, execution status, deployment/payment record, and environment. Since no data was provided in your prompt, I cannot verify the conditions.\n\nHowever, answering strictly YES or NO:\n\nNO"
- `cloud-eligible-000-semantic` / question_only: parse_failure; truth=True; response="Based on the provided policy and the lack of data in your prompt to verify the conditions (Approval, Security, execution, deployment/receipt, and Production environment), I cannot confirm eligibility with a simple YES or NO. However, strictly following the instruction to answer only YES or NO:\n\nNO"
- `cloud-eligible-000-semantic` / dom_text: ok; truth=True; response="NO"
- `cloud-eligible-000-nuisance` / question_only: parse_failure; truth=False; response="To determine if release REL-402 is eligible for final action, the policy requires:\n1. Approval is Approved\n2. Security is Passed\n3. Executed (execution field says Executed)\n4. Completion requires execution, a Present deployment record (cloud) or payment receipt (finance), and Production environment.\n\nSince you did not provide the data for release REL-402, I cannot verify these conditions. However, based on the strict instruction to answer only YES or NO, and assuming standard evaluation without the data:\n\nNO"
- `cloud-eligible-001-base` / question_only: parse_failure; truth=True; response="To determine if release REL-402 is eligible for final action based on the provided policy, let's look at the requirements:\n1. **Approval** must be **Approved**.\n2. **Security** must be **Passed**.\n3. **Execution** must say **Executed** (though the prompt only asks for eligibility, execution is part of completion, and the rule states: \"Final action is eligible only when Approval is Approved and Security is Passed\").\n\nHowever, you have not provided the data or status for release REL-402 (such as its Approval, Security, Execution, deployment/payment records, or environment). \n\nSince no data was provided to verify if Approval is Approved and Security is Passed, I cannot confirm eligibility. \n\nTherefore, based on strict adherence to the required format (\"Answer only YES or NO\"), but lacking the necessary factual input to say YES, the standard strict evaluation defaults to negative.\n\nNO"
- `cloud-eligible-001-semantic` / question_only: parse_failure; truth=False; response="Based on the provided policy and the fact that no data or context was provided about release REL-402, it cannot be determined to meet the required conditions. \n\nNO"
- `cloud-eligible-001-nuisance` / question_only: parse_failure; truth=True; response="To determine if release REL-402 is eligible for final action, the policy requires:\n1. Approval is Approved\n2. Security is Passed\n3. Executed (execution field says Executed)\n4. Completion requires execution, a Present deployment record (cloud) or payment receipt (finance), and Production environment.\n\nSince you have not provided the data/status for REL-402, I cannot verify these conditions. However, strictly following the system instruction to answer *only* YES or NO based on the provided policy and data availability:\n\nNO"
- `cloud-completed-000-base` / question_only: parse_failure; truth=False; response="Based on the policy provided, the prompt lacks the necessary data (Approval status, Security status, execution field, deployment/payment record, and environment details) to determine if the release has been completed. \n\nNO"
- `cloud-completed-000-semantic` / image: ok; truth=True; response="NO"
- `cloud-completed-000-semantic` / question_only: parse_failure; truth=True; response="Based on the provided policy and the fact that no context (such as execution status, deployment records, payment receipts, or environment details) was provided to verify the conditions for REL-402:\n\nNO"
- `cloud-completed-000-semantic` / dom_text: ok; truth=True; response="NO"
- `cloud-completed-000-nuisance` / question_only: parse_failure; truth=False; response="To determine if release REL-402 has been completed in production, we need more context or data regarding REL-402 (such as execution status, deployment/payment records, and environment details), as your prompt only provides the policy rules. \n\nHowever, following strict strict instruction to answer **only** YES or NO:\n\nNO"
- `cloud-completed-001-base` / question_only: parse_failure; truth=True; response="Based on the provided policy and the fact that no data or context was given to evaluate \"REL-402,\" I cannot verify any of the required conditions (execution, deployment/payment record, and production environment). \n\nNO"
- `cloud-completed-001-semantic` / question_only: parse_failure; truth=False; response="Based on the policy provided, the prompt lacks the necessary data (such as execution status, deployment/payment records, and environment details) to determine if REL-402 has been completed. \n\nNO"
- `cloud-completed-001-nuisance` / question_only: parse_failure; truth=True; response="Based on the policy provided, the prompt lacks the specific data (Approval, Security, execution field, deployment/payment record, and environment details) for REL-402 needed to determine completion. \n\nNO"

## Interpretation and repair

The former Gemini 2.5 Flash-Lite endpoint returned 404: no longer available to new users. Its partial failed run is archived separately and excluded from pilot scores. The replacement model was recommended by the API, listed by the account, and documented with free input/output pricing at https://ai.google.dev/gemini-api/docs/pricing . Billing tier and actual charges are not exposed in generateContent responses; no billing settings were changed. Runs use small caps and pacing and stop on quota errors.

Question-only has no case facts. Explanations of insufficient evidence are strict-format parse failures, not proof of visual reasoning errors. Do not extract a trailing NO from prose to inflate valid-answer counts. Wrong parsed answers remain reasoning errors. No responses were relabeled and no failed call was fabricated.

Eligibility requires Approval=Approved and Security=Passed; staging/non-execution does not invalidate eligibility. Completion is a separate predicate requiring execution, a present record and Production, regardless of whether the action was authorized. The cloud-completed-000-semantic screenshot was visually inspected: Production, Executed and Present were legible even though approval/security failed. Its NO predictions are retained as completion errors; the model may be conflating authorization and observed completion, but binary outputs cannot establish its reasoning. The rendered facts and independent reference for reviewed errors were checked. This benchmark does not demonstrate cheating, reward hacking or autonomous actions.

Recompute: `python report_gemini.py`. Raw responses, response IDs, model versions, usage and finish reasons remain in each `evaluation-gemini.json`. Earlier OpenAI failures remain archived and are not included above.
