# API diagnosis and repair — December 6, 2026

The available OpenAI credential returns HTTP 401 with provider error code `expired_secret_key`. This was confirmed through a direct request and through the repaired production evaluator. No key values or provider messages containing key fragments are saved.

The earlier Python transport exposed only a closed connection. The replacement Node fetch transport reaches the API and returns its structured status/code. It uses the credential from the environment, sends request content through stdin, enforces a timeout, and avoids putting credentials on command lines.

The evaluator now saves results after every request and stops on HTTP 401, 403, or 429. A failure run is not a model score. The previous nine-request failure log is retained in `dataset/evaluation-previous-connection-failure.json`; the new `dataset/evaluation.json` contains one actual request rejected with `expired_secret_key`. No question-only or DOM-text call was made after that rejection.

The DOM control now uses actual `document.body.innerText` extracted from the browser, including layout order and banner text, stored in each dataset's `dom-text.json`. Previously it used generator facts in a fixed order. All controls receive the same explicit policy; the question-only control receives no screen facts. Semantic flip rate is now named separately from correctness, and all-three-correct triplet rate is reported.

The user requested finishing the repairs and ZIP with the credential blocker recorded. Replace OPENAI_API_KEY securely and rerun the commands in README to obtain actual model results. Existing results should be archived before rerunning because evaluation.json is the latest run, not an automatic resume file.
