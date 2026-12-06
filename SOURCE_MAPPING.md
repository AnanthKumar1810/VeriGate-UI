# Research and implementation mapping

The original “Document from Siddhu” was retrieved from the connected Google Drive on December 6, 2026: https://docs.google.com/document/d/1FVcY_N0FEec1JiQSCqrXfP_ndniHs3Iv/edit . Its 139,176-character extracted text was read alongside the preceding critical review and the December 3 rewritten “What Actually Wins Major AI Hackathons in Late 2026” report (Hackathon_Report_Expanded_Draft.docx). Research claims are not treated as verified implementation results or official rules.

| Recommendation | Applied evidence / decision |
|---|---|
| Separate permission, execution, completion | Three independent typed-state predicates; 15 handwritten cases in both domains |
| Feasible deterministic pairwise coverage | Six factors; 58/58 and 49/49 only within single-flip-capable candidates. Against all feasible states: 58/59 and 49/59, with gaps listed. No claim of the proposal’s 245 pairs |
| Matched semantic/nuisance triplets | One decisive fact change, unchanged questions; nuisance is field reordering |
| Independent declarative oracle | configs/oracle-rules.json; isolated evaluator; browser-extracted facts checked against private truth; import isolation test |
| Browser visibility verification | Detailed layout audit of all 144 screenshots, browser mutations, 12 manual screenshot reviews; no arbitrary pixel-difference proof |
| Five mutation classes | 25 actual production/browser injections with mutation-report.json; bounded fault coverage, not proof of soundness |
| Opaque public export | exports/public contains 110 unique image/question tasks, no answer/group/variant fields; private mapping remains outside public |
| Real image/question-only/DOM-text controls | Gemini responses recorded with strict parsing; DOM text is browser innerText, not OCR |
| Group statistics | Triplet bootstrap, shared-input cluster bootstrap, explicit denominators, descriptive McNemar; no per-image independence claim |
| Hard negatives and diagnostics | report_full.py exports observed wrong image/DOM answers separately from format/infrastructure errors |
| Winners report: evidence before claims | Raw responses, phase log, offline verification, public/private export and demo; no prize probability or invented performance |
| Winners report: verifier negative tests | Mutation audit and adversarial fixtures |
| Winners report: zero-key replay | Saved dataset, reports and run_all.py work without a model key |
| Winners report: help a reviewer verify the claim quickly | New local judge console summarizes evidence, filters 54 triplets, compares all three recorded controls, reveals references on demand, and starts the offline verifier with no model credentials |
| Winners report: a short, structured demonstration | Rebuilt narrated walkthrough uses a chapter strip and captions, shows actual cases, interactions, saved metrics, a concrete error, and the review path; it is targeted under three minutes rather than copying the reference demo's 5:20 runtime |

## Deliberately outside this revised build

Dense multi-row tables, visual selection and blocking-modal affordances are now implemented in the separately evaluated GUI extension: 18 screenshots / 54 real response slots, independent browser-fact oracle, selection text-invariance tests, and actual sandbox pointer interaction checks. Dark themes, monetary payout thresholds/MFA, actual OCR, a second paid model and an autonomous clicking agent remain outside the build. Finance is not a financial compliance product. The report’s RL rewards and cheat_detected flag were rejected by the critical review: static predictions cannot establish reward hacking. Triplet balance is achieved by balancing bases, not assumed automatically. No unverified corporate revenue, judge preference, novelty assertion or competitor metric is used as build evidence.

The public event page confirms the deadline, 1–4 team size, broad PS2 deliverables and rubric. The participant dashboard was subsequently inspected: the required brief/stack fields, public repository URL, demo-video URL and PDF deck (maximum 5 MB) are documented in submission/FINAL_FORM_DRAFTS.md. The guide explicitly separates Track 1 Harbor requirements from Track 2 visual deliverables. It does not specify an additional Track 2 data schema or model allowlist. Participant eligibility remains for the user to confirm. Nothing was submitted.
