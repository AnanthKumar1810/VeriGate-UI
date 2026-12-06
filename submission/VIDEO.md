# Walkthrough video

**Duration:** 1:49.87. **Format:** narrated MP4, H.264/AAC, 1600×900. **Source:** real browser recording of the local judge console with seven voiceover chapters and captions.

The recording demonstrates the problem, triplet factory, image/question/DOM controls, a selected dense-table row, a blocking finance dialog, the saved benchmark results, a visible model/reference mismatch, offline replay, and the reviewer handoff. The narration uses the saved evaluation counts (144 core examples per control; 18 GUI image cases across six triplets) and accurately describes the selected finance-modal error. It makes zero model API calls and does not interact with real cloud or finance services.

## Evidence and reproduction

`evidence/demo-execution.txt` is the offline verification log captured during the recording. The recorded check exited 0 in 93 seconds: 34 tests passed, 144 core screenshots and 18 GUI screenshots were audited, 25 core mutations and 5 GUI/browser mutations were caught. `evidence/demo-offline-check.json` preserves machine-readable timing and status. `evidence/video-playback-mp4.json` describes the delivered MP4. The video was sampled across its timeline and fully decoded before packaging.

Rebuild on Windows with Python 3.11+, Node 20+, installed project dependencies, Playwright ffmpeg, and a local ffmpeg executable:

```powershell
npm ci
npx playwright install ffmpeg
.\submission\build-demo.ps1 -Ffmpeg C:\path\to\ffmpeg.exe
```

The recorder starts a loopback-only server, runs offline verification with model credentials removed from the child environment, and records the browser. The build then adds generated narration and encodes the MP4. It does not call a model API. Review playback after rebuilding.

The earlier silent 2:27 recording is superseded. The delivered narrated MP4 is a local artifact in this package and is not yet present at the public repository URL. Publishing it and updating any external submission form are still pending user approval; no hackathon submission has been made.
