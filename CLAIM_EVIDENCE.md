# Claim-to-evidence register

This register describes the delivered scope. Historical pilot logs remain available but do not replace current results.

| Claim | Owning evidence | Qualification |
|---|---|---|
| Track 2 accepts a chosen image family, pipeline, generated tasks and model findings | Official participant guide linked in submission/TECHNICAL_BRIEF.md | Harbor and the three starter repositories are Track 1 requirements |
| Dashboard requires brief, stack, public GitHub, video URL and PDF up to 5 MB | Authenticated dashboard inspection; submission/FINAL_FORM_DRAFTS.md | No form fields or uploads were submitted |
| Teams may contain 1-4 participants, including solo entries | Official guide | This does not certify the user's individual eligibility |
| 144 core examples form 48 triplets, with 110 unique image/question inputs | Four public/private manifests; export manifest; BENCHMARK.md | Repeated inputs are disclosed and clustered |
| GUI extension contains 18 screenshots and 6 balanced triplets | gui-dataset manifests; GUI_BENCHMARK.md | Only two triplets per feature family |
| Reference answers use a separate oracle | verigate/oracle.py; configs/oracle-rules.json; verigate/gui_oracle.py; handwritten fixtures | No generator-policy imports; shared policy assumptions remain possible |
| Semantic variants change one decisive fact and nuisance variants preserve truth | Production triplet validators, browser facts and mutation checks | Only the implemented nuisance families are covered |
| Core pair coverage is measured after acceptance | Per-dataset generation-report.json | Candidate-only 58/58 or 49/49; full feasible universe 58/59 or 49/59 |
| All 162 screenshots pass automated audits | visual-layout-audit.json; gui-dataset/audit.json; Docker log | Manual review samples, rather than exhaustively proves, visual sufficiency |
| 27 regression tests pass and mutation faults are caught | submission/evidence/docker-verification.txt; mutation-report.json; gui-dataset/mutations.json | Bounded software validation, not a guarantee of correctness for arbitrary inputs |
| 486 provider responses exist across three controls | full-evaluation.json (432); gui-dataset/evaluation.json (54) | Separate protocols; raw IDs and hashes retained |
| Image input scores 98/144 core and 18/18 GUI | BENCHMARK.md; GUI_BENCHMARK.md | Synthetic samples, legacy prompt caveat and small GUI size limit interpretation |
| Failures are preserved and categorized | hard-negatives.jsonl; error-review.json; gui-dataset/errors.json | Parse failures and infrastructure failures are not silently repaired |
| Linux container verification passes offline | Dockerfile; submission/DOCKER_VERIFICATION.md; execution log | Same physical Windows host through a Linux engine |
| Public release and final materials are ready | submission/SUBMISSION_READINESS.md; public repository and release evidence | Read that status document for any pending video, CI or eligibility checks |
| Hackathon submission completed | No supporting evidence | Nothing has been submitted; explicit user approval remains required |

## Research recommendations applied

The recovered December 3 winners-strategy report informed a narrow demonstrable scope, verifier negative tests, key-free offline replay and traceable execution evidence. SOURCE_MAPPING.md links those recommendations to concrete implementation choices. Its claims about other teams or winning likelihood are not project results.

## Reviewer checks

Run the offline Docker command, inspect a cloud and finance triplet in viewer.html, compare raw provider records with the reports, then review the deck and form drafts. No new model calls are necessary to replay the delivered evidence. A fresh model experiment requires independent quota and must preserve the released inputs and responses.
