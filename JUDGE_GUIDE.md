# Judge guide

## Fast review

1. Install the locked browser dependency once: `npm ci`.
2. On Windows, start the local console with `.\start-verigate.ps1`; on macOS or Linux, use `python3 judge_console.py`. Python 3.11+ is required.
3. Wait for **Judge console ready**, keep the terminal open, then open `http://127.0.0.1:8765/` in a browser. A connection-refused page means the server is not running; check the terminal message.
4. Select **Evidence explorer** from the operations workspace, then browse a cloud or finance triplet. Compare the base, semantic-change, and nuisance screens; the question stays fixed across all three.
5. Inspect the saved image, DOM-text, and question-only Gemini responses beneath each screen. Use **Reveal reference** only after forming your own expected answer.
6. In the dense GUI extension, open a row-selection or modal case’s **interactive screen**. Select another row or dismiss the dialog to see the browser interaction.
7. Select **Run full offline verification** to replay generation, rendering, screenshots, browser interactions, mutations, tests, and public exports.

No model key is needed. The recorded Gemini results are historical responses already included in the release. The offline verification runner removes Gemini and OpenAI credentials from its child process, runs no model calls, and may refresh the generated public exports. It does not alter saved model responses.

## What the panels mean

- **Core benchmark:** 144 screenshots, 48 triplets, and 432 saved model responses across three input controls.
- **Dense GUI extension:** 18 screenshots, 6 triplets, and 54 saved responses. This small sample is a capability demonstration, not a broad reliability estimate.
- **Accuracy, all attempts:** format failures count as incorrect. Infrastructure failures remain separately reported.
- **Accuracy, parsed only:** correctness among responses the strict YES/NO parser could score. Read it beside the all-attempt rate.
- **Reference reveal:** values come from private evaluator fixtures and appear only when a reviewer asks the local console to show them. The package includes these references for verification; this is a review convenience, not a secrecy boundary.

## Run the same checks without the interface

```powershell
python run_all.py --render
```

Or use Docker, as described in [the verification record](submission/DOCKER_VERIFICATION.md). Docker build downloads the pinned browser image; the verification run itself is offline.

## Scope and limitations

The screens are synthetic simulations. The interactive cloud and finance pages do not connect to a real deployment system, bank, or payout service. Finance uses an abstract benchmark policy, not legal or institutional financial controls. Saved model answers are static predictions, not autonomous agent actions. DOM text is browser `innerText`; actual OCR is not implemented. The repository includes evaluator references, while the task exports under `exports/public/` and `gui-exports/public/` remain answer-free.

For full metrics, exact response failures, bootstrap method, error examples, and claim boundaries, see [BENCHMARK.md](BENCHMARK.md), [GUI_BENCHMARK.md](GUI_BENCHMARK.md), and [submission/TECHNICAL_BRIEF.md](submission/TECHNICAL_BRIEF.md).
