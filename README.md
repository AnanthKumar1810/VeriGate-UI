# VeriGate-UI

## Gemini live pilot

Real Gemini image, question-only and browser DOM-text responses are included for a small balanced cloud eligibility/completion pilot. See `BENCHMARK.md`, `gemini-pilot-summary.json` and each cloud dataset's `evaluation-gemini.json`. Finance is currently offline only.

Set `GEMINI_API_KEY` securely in the process environment, then run:

```powershell
python -m verigate evaluate --provider gemini --dataset dataset --model gemini-3.5-flash-lite --limit 6 --delay 7
python -m verigate evaluate --provider gemini --dataset dataset-cloud-completed --model gemini-3.5-flash-lite --limit 6 --delay 7
python report_gemini.py
```

Each command makes at most 18 requests and stops on authentication, invalid-model or quota errors. Archive the existing JSON before rerunning; there is no automatic resume. Use only a model/account whose tier you have checked in AI Studio. Requests do not change billing settings. `gemini-2.5-flash-lite` is no longer callable by this new account despite appearing in its legacy model listing.

A reproducible offline visual task factory for testing whether image answering models distinguish approval, action execution, and actual completion in synthetic enterprise consoles.

## What is included

- Four generated datasets: cloud eligibility, cloud completion, finance eligibility, finance completion. Each has 12 balanced base cases and matching semantic and nuisance twins (36 PNG screenshots per dataset; 144 total).
- Separate `public.jsonl` (question and image path) and `private.jsonl` (reference answer, state, and visible evidence). Never send the private file to an evaluated model.
- A declarative oracle in `verigate/oracle.py` that reads visible text values and does not import the generator policy.
- Pairwise coverage over feasible, accepted base configurations, not a theoretical unconstrained space.
- Browser screenshot and DOM text audit. It verifies dimensions, absence of hidden nodes, and every expected visible fact. Human review is still needed for visual ambiguity.
- A live OpenAI Responses API adapter with image, question-only, and DOM-text controls. It records parse and infrastructure failures separately. The existing run did not receive successful API responses.

## Reproduce

Requires Python 3.11+, Node.js 20+, Playwright and a locally installed Chromium or Edge browser. The Python core uses only the standard library.

```powershell
python -m unittest discover -s tests -v
python -m verigate generate --out dataset --domain cloud --question eligible --count 12
npm install
npx playwright install chromium
node render-screenshots.js dataset
```

For a live model run after setting `OPENAI_API_KEY`:

```powershell
python -m verigate evaluate --dataset dataset --model gpt-4.1-mini --limit 3
```

Omit `--limit` to evaluate all records. Actual cost and model availability depend on the account. `evaluation.json` is written alongside the dataset. The adapter does not retry failed calls automatically.

## Architecture

```mermaid
flowchart LR
  A[Typed feasible state] --> B[Deterministic policy]
  A --> C[HTML renderer]
  C --> D[Playwright PNG]
  C --> E[Visible fact extraction]
  E --> F[Independent oracle]
  B --> G[Triplet validator]
  F --> G
  D --> H[Public dataset]
  G --> I[Private answers and audit]
  H --> J[Model adapter]
  I --> K[Metrics]
  J --> K
```

The eligibility question requires both approval and security. Execution is a separate recorded action. Completion requires execution, the corresponding record or receipt, and the production environment. States can represent an invalid action already performed; eligibility and completion must therefore not be conflated. Semantic twins change one decisive field and flip the answer. Nuisance twins reorder information but preserve all facts and the answer.

## Evidence and limits

See `PHASE_LOG.md`, `BENCHMARK.md`, and `API_FIX.md`. OpenAI remains blocked by its expired credential; those historical failures are separate from the new Gemini pilot. DOM-text uses actual browser text. No actual OCR control or interactive agent is included. The screenshot audit is not a proof of visual sufficiency, and this small synthetic pilot does not establish production reliability.
