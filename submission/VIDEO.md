# Walkthrough video

**Duration:** 147.64 seconds (approximately 2 minutes 28 seconds)
**Resolution:** 1600x1000
**Format:** WebM, captioned; no audio narration
**Public link:** https://raw.githubusercontent.com/AnanthKumar1810/VeriGate-UI/main/submission/VeriGate-UI-Demo.webm

## What the recording demonstrates

The recording opens with the task and its scope, runs the actual offline generation/rendering/validation command, and displays live process output. It then inspects a matched selected-row triplet, changes a real local radio selection, dismisses a blocking finance dialog and invokes the local action. The final sections compute displayed counts from saved provider records and show a preserved DOM-text error.

Screens are synthetic. The model responses shown are real saved responses. The walkthrough makes zero model API calls and does not operate any real cloud or financial service. The local UI action counter has no external effect.

## Evidence and reproduction

`evidence/demo-execution.txt` preserves the process output captured during recording. `evidence/video-playback.json` records playback dimensions, duration and sampled-frame validation. The final video was opened in Edge and frames were inspected for readability. Re-record after installing the normal project dependencies and Playwright's ffmpeg component:

```sh
npx playwright install ffmpeg
node submission/record-demo.cjs
```

Set `DEMO_PYTHON` to a Python executable when it is not on PATH. The script starts a local loopback server, runs offline verification with model keys removed from the child environment, records the local browser and saves the WebM. The intermediate recording directory is ignored by Git and Docker.

The public URL points to the version in the main branch. The release manifest supplies the exact release commit and file hash for immutable review. No hackathon submission has been made.
