| Local offline verification | Current working tree: 34 tests; 144 core screenshot audits; 18 GUI screenshot audits; 25 core mutations and 5 GUI/browser mutations caught. Actual log and machine-readable run record are in `evidence/demo-execution.txt` and `evidence/demo-offline-check.json`. |
| Docker verification | Prior container run: 27 tests and 162 screenshot audits, as recorded in `evidence/docker-verification.txt`. Docker is not installed/available in this current environment, so the new judge-console changes have not received a fresh container run. Do not describe the prior run as covering those changes. |
| Hosted CI | Historical GitHub Actions run for implementation commit `fc97e7f169d680f54c8a73dbc1da4ac661a18e2e`; does not cover current uncommitted files. |
| PDF deck | 11 slides; 574,772 bytes; below 5 MB. |
| Walkthrough video | `VeriGate-UI-Demo.mp4`: narrated, 1:49.87, 1600×900 H.264/AAC. Current local artifact; not published to GitHub. See `VIDEO.md`. |
| Reviewer interface | Local-only judge console with case browser, saved responses, explicit reference reveal and offline replay; 7 new route/security/UI tests included in the 34-test current suite. |
| Model calls during this preparation | None. Existing benchmark records 486 Gemini responses; no new evaluation was performed while preparing the demo. |

## Still pending

1. Review the new local judge interface, MP4 and deck.
2. Run Docker verification after Docker is available; optionally rerun hosted CI against the current revision.
3. With explicit user approval, publish the current reviewed files/video to the existing public repository and update the final form drafts with the verified public video URL.
4. Confirm account/team eligibility and dashboard declarations; obtain explicit approval before any submission. No form fields have been sent and no submission receipt exists.

OpenAI second-provider replication is unavailable because its key expired. Gemini quota/cost for future calls was not independently verified. Existing model findings remain bounded to the saved synthetic benchmark; no OCR, RL training or model-driven computer-use result is claimed.
