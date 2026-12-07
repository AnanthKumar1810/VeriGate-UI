# Walkthrough video

**Duration:** 2:47.51. **Format:** narrated MP4, H.264/AAC, 1600×900. **Source:** real browser recording of the local judge console with eight voiceover chapters and captions.

The recording opens with a PAY-407 payout decision: the row is approved and security-passed, but a blocking policy dialog still prevents the action. It walks through the independent visible-fact oracle, matched base/semantic/nuisance screenshots, then demonstrates changing the selected row and testing the live modal behavior in the local sandbox. It compares saved Gemini image, DOM-text and question-only responses against the revealed reference, shows the benchmark results and runs offline verification. It makes zero model API calls and does not interact with real cloud or finance services.

## Evidence and reproduction

`evidence/demo-execution.txt` is the offline verification log captured during the recording. The recorded check exited 0 in 78 seconds: 34 tests passed, 144 core screenshots and 18 GUI screenshots were audited, 25 core mutations and 5 GUI/browser mutations were caught. `evidence/demo-offline-check.json` preserves machine-readable timing and status. `evidence/video-playback-mp4.json` describes the delivered MP4. The video was sampled across its timeline and fully decoded before packaging.

Rebuild on Windows with Python 3.11+, Node 20+, installed project dependencies, Playwright ffmpeg, and a local ffmpeg executable:

```powershell
npm ci
npx playwright install ffmpeg
.\submission\build-demo.ps1 -Ffmpeg C:\path\to\ffmpeg.exe
```

The recorder starts a loopback-only server, runs offline verification with model credentials removed from the child environment, and records the browser. The build then adds generated narration and encodes the MP4. It does not call a model API. Review playback after rebuilding.

The delivered MP4 is the current narrated version. Public repository publication updates the video link; no hackathon submission has been made.


