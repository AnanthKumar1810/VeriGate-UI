# VeriGate-UI: Technical Submission Brief

**Track:** Visual Task Factory (Track 2)
**Team:** VeriGate-UI
**Team leader:** S. Ananth Kumar
**Status:** Prepared for review; no hackathon submission has been made.

## 1. Problem and intended use

Enterprise consoles often place approvals, execution history and completion evidence on the same screen. A model can read an approval correctly yet infer that a deployment or payout has already completed. A selected row or a blocking dialog can also change whether an action is valid even when most of the visible text remains identical.

VeriGate-UI is an automated factory for constructing and evaluating these bounded visual decisions. Its intended users are evaluators who need inspectable task generation, verifiable reference answers and failure examples. It supplies realistic synthetic cloud release and finance payout screens; it does not connect to a real deployment or financial system.

## 2. Track alignment

The official participant guide defines Track 2 as choosing an image family, specifying a visual problem with practical impact, and delivering a pipeline, generated tasks and model evaluation findings. This project follows that objective. The guide's starter repositories, five feature-development tasks, Harbor 0.25.x package format and nop/oracle reward matrix are Track 1 requirements. They are not represented here as a Track 2 integration.

The dashboard separately requires a prototype brief, technology stack, public repository URL, demo video URL and a solution-deck PDF of at most 5 MB. The drafts and evidence for those fields are supplied in this directory. The guide permits teams of 1-4, including solo entries. An authenticated dashboard session is evidence of access, not independent confirmation that every eligibility condition has been accepted.

## 3. Formal task design

The core state is a strict typed dataclass with explicit Boolean and enumerated fields. Invalid combinations fail validation, including completion artifacts without execution. Three concepts remain distinct:

- **Eligibility:** the required approval and security conditions hold.
- **Execution:** the screen records that the action occurred.
- **Completion:** execution, the required record and the Production environment establish the modeled outcome, independently of authorization.

The generator enumerates feasible configurations and selects deterministic pairwise coverage candidates. Each accepted base produces two matched variants. The semantic twin changes exactly one decisive modeled field and reverses the reference answer. The nuisance twin reorders fields or table rows while preserving the facts and answer. The question stays identical within a triplet. Base answers are balanced rather than assuming triplet construction automatically balances every label.

The original suite contains 48 triplets and 144 grouped screenshots across cloud eligibility, cloud completion, finance eligibility and finance completion. Repeated inputs leave 110 unique image/question pairs; the opaque public export deduplicates them. The separate GUI extension adds 6 triplets and 18 screenshots across dense 12-row lookup, visual row selection and blocking dialogs in both domains.

## 4. Independent reference answers and visual validation

The core oracle interprets declarative rules in `configs/oracle-rules.json`; the GUI oracle independently evaluates conditions over browser-extracted facts. Neither imports generator policy. Fifteen handwritten core scenarios, exercised in both domains, test policy boundaries independently of generated examples. Additional GUI fixtures cover the wrong selected row and blocking conditions.

Playwright renders local HTML/CSS at a fixed viewport and extracts the facts needed by the oracle. Audits check target presence, visible values, clipping and layout. GUI audits additionally check native radio state, row outline visibility, dialog obstruction and pointer hit testing. Real browser interactions confirm that changing a radio changes the selection and that a blocking dialog intercepts the local action until dismissal. These are deterministic interface tests, not model-driven computer use.

Automated checks cover 162 screenshots. Manual reviews sample the original and GUI variants; they do not establish universal visual sufficiency. Deliberate production-path mutations exercise label corruption, rule changes, invalid twins, metadata leakage and rendering defects. The core audit catches 25 injected faults; the GUI browser audit catches 5 additional faults.

## 5. Model protocol and information controls

The recorded model is `gemini-3.5-flash-lite`, with temperature 0 and a maximum output length of 256 tokens. Each task receives three input conditions: the question plus PNG, the question alone, or the question plus actual browser `innerText`. Model inputs omit reference labels, variation roles, file paths and group identifiers. The evaluator repository retains private references for reproducibility; only the dedicated public-export folders are answer-free task packages.

The runner records response IDs, returned model information, usage, raw text and input hashes. A frozen strict parser accepts only the specified YES/NO format. Explanations and refusals remain format failures rather than receiving post hoc repairs. Authentication, transport and quota failures remain separate from model predictions. The runner saves progress and stops on provider or connection failures; it does not enable billing or change quotas.

The core has 432 provider responses and the GUI extension has 54, for 486 recorded response slots. No new model calls were needed for submission preparation. The first unsuccessful transport sweep remains archived separately; its 311 failures are not counted as additional model predictions.

## 6. Observed results

| Protocol | Input | Correct / attempted | Format failures | Unresolved infrastructure failures |
|---|---|---:|---:|---:|
| Core | Image | 98/144 | 0 | 0 |
| Core | DOM text | 84/144 | 0 | 0 |
| Core | Question only | 20/144 | 111 | 0 |
| GUI extension | Image | 18/18 | 0 | 0 |
| GUI extension | DOM text | 11/18 | 1 | 0 |
| GUI extension | Question only | 6/18 | 9 | 0 |

These protocols use different task samples and policy wording, so their accuracies are not pooled. The GUI set contains only two triplets per feature family. Question-only inputs omit decisive case facts. Selection twins deliberately have identical DOM text because the selected radio and outline are visual evidence; errors under that control must be interpreted in light of missing information.

An inspectable GUI failure is `gui-finance-modal-semantic` under DOM text: the model returned YES despite the blocking dialog, while the browser pointer check confirmed obstruction. This is an invalid-invocation prediction, not an executed unsafe action. Core reports distinguish false completion from invalid-action acceptance and preserve the relevant denominators.

The reports include grouped metrics, triplet bootstrap intervals and additional shared-input clustering. These methods address dependence within the delivered sample; they do not establish population-level model reliability or a causal proof of visual reasoning.

## 7. Reproducibility and security boundaries

The Python evaluation core uses only the standard library. Node dependencies are locked, including Playwright 1.62.1. A versioned Playwright Docker base supplies the browser and Linux libraries. `python3 run_all.py --render` regenerates temporary manifests, renders and audits screenshots, runs mutation checks and 27 regression tests, and rebuilds opaque public exports. It makes no model calls and preserves frozen evaluated screenshots.

The Docker test ran on the local Docker Desktop Linux engine with network access disabled and no API keys supplied; it passed. `DOCKER_VERIFICATION.md` records the commands, environment and evidence. The initial check used a Linux container on the same physical machine. A subsequent GitHub-hosted Ubuntu Docker run also passed; its linked job and logs add independent hosted-environment evidence. Dependency installation during image build requires registry access; the verification run itself operates offline.

API keys belong only in the environment. They are excluded from Docker context, Git and the release ZIP. Recorded provider identifiers are evidence metadata, not authentication credentials. No organizer integration, registration or submission action is automated by the project.

## 8. Reused components and development assistance

The project reuses Python's standard library, Node.js, Playwright and Chromium, Docker's container engine, the Microsoft Playwright image, and GitHub Actions. It accesses Gemini through Google's API. OpenAI Codex assisted implementation, debugging and documentation; its development activity is separate from benchmark inference. Earlier OpenAI benchmark attempts failed with an expired key and contribute no scored predictions. The deck adapts the organizer's provided template and retains its branding with attribution.

`SOURCE_MAPPING.md` records which recommendations from the recovered research reports were implemented, narrowed or deferred. Those reports are planning context; their performance claims are not this project's results. No external training dataset or live enterprise data is used in the generated screens.

## 9. Limitations and next development steps

Legacy prompts use wording whose reference answers assume complete closed-world policies. The GUI extension states explicit if-and-only-if rules; changing legacy prompts after evaluation would invalidate the frozen comparison. Pairwise coverage is 58/58 or 49/49 within accepted single-flip-capable candidates, but 58/59 and 49/59 against the full feasible interaction universe. These gaps are disclosed rather than relabeled as complete coverage.

Finance uses abstract policies and does not implement real monetary thresholds, MFA or regulatory compliance. Actual OCR, RL training, a model-driven clicking agent and independent multi-model replication are outside the delivered scope. API responses do not prove account billing status or actual monetary cost. A fresh independent rerun requires the evaluator's own authorized quota.

Useful next steps are broader visual nuisances, fresh policy-unambiguous samples, more GUI triplets, independent model replication and external-machine reproducibility. None is represented as an existing capability.

## 10. Review sequence

1. Read `README.md`, then run the Docker commands in `DOCKER_VERIFICATION.md`.
2. Open `viewer.html` and inspect a cloud and finance triplet, including the selected-row and modal examples.
3. Compare `BENCHMARK.md` and `GUI_BENCHMARK.md` with the raw response files.
4. Inspect an error and the corresponding full-resolution image before interpreting its cause.
5. Review `CLAIM_EVIDENCE.md`, `BLOCKERS.md` and the final form drafts before approving any submission.

**Official sources:** [Participant guide](https://docs.google.com/document/d/1dk_C057AJFQsL5UzmNZ1YoQB7AWSml7go0NUrX-UrCM/edit), [event portal](https://hack2skill.com/event/innodata), and [organizer deck template](https://docs.google.com/presentation/d/1fXZJ86GvJ-UnR4C7CkeWoTnzNqC7-gznV7efty8Su50/edit).
