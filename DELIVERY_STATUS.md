# Delivery status

## Completed for the revised static benchmark

- 144 grouped cloud/finance screenshots, 48 matched triplets, 110 unique image/question inputs.
- 432/432 real Gemini responses covering image, question-only and actual DOM-text controls across all four datasets.
- Aggregate correct answers: image 98/144, DOM-text 84/144, question-only 20/144. Question-only has 111 format failures; these are not silently repaired.
- Zero unresolved infrastructure failures after bounded retries. The initial 311 transport failures remain archived.
- 20 passing tests; 25/25 mutation faults caught; 144 detailed screenshot audits; 12-screenshot manual review plus finance correction reinspection.
- Strict typed state, declarative independent oracle, actual browser-fact comparison, public/private schemas and opaque deduplicated export.
- Fresh local installation, locked Node dependency, offline verification CLI, static viewer, observed hard negatives, source mapping and reproducible reports.
- Original Gemini source report recovered from connected Drive and reviewed alongside the earlier critical review and actual December 3 winners report.

## Still externally blocked

1. Participant dashboard-specific submission schema, allowed model/API restrictions, upload limits and registration status need authenticated participant access.
2. OpenAI comparison requires replacing its expired key. This does not block the completed Gemini run.
3. Another physical machine / cross-OS test is unavailable; only a clean local Windows setup was verified.

## Scope and evidence limits

The implementation is the revised six-factor single-record static benchmark, not every proposed feature in the research report. Finance uses the same abstract policy and does not implement monetary thresholds, MFA or real AML compliance. Dense tables, visual-only selection, modals, actual OCR and interactive/RL agents are not included. PROMPT_REVIEW.md discloses the closed-world reference assumption and wording caveat. Coverage against the entire feasible state universe is 58/59 or 49/59, not a blanket 100%. Shared-input correlation is accounted for and 144 examples are not claimed to be 144 unique tasks. No model correctness, production readiness or winning claim is made.

No registration or submission has been performed. The package is ready for review and further use under these stated limits.
