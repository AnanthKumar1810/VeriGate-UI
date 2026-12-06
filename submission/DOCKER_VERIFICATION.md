# Docker verification

## Observed result

**Passed on 6 December 2026.** The full offline pipeline rendered and audited 144 core screenshots and 18 GUI screenshots, caught the injected mutation faults, passed all 27 regression tests and exported 110 unique core tasks plus 18 GUI tasks. The container exited with status 0.

The engine was Docker Desktop 4.97.0 / Docker Engine 29.9.2, Linux amd64 through WSL2. The base image is `mcr.microsoft.com/playwright:v1.62.1-noble`. The initial tested application image ID was `sha256:8ba5a06994d9f65f7715cab0b2249e9feee616d6f7f14b7df6d0092b560f810e`. The image contains the application snapshot used for that run; later documentation-only additions do not change the tested code.

## Reviewer commands

From the repository root:

```sh
docker build -t verigate-ui:verify .
docker run --rm --network none --ipc=host verigate-ui:verify
```

The default command is `python3 run_all.py --render`. The build downloads the base image and locked Node dependencies. The verification container needs no network, credentials or provider quota. Use a separate image/container to make optional model calls; do not place keys in the Dockerfile or build arguments.

The included GitHub Actions workflow executes the same build and offline run on Ubuntu. Its current result is linked in `SUBMISSION_READINESS.md`; a workflow file alone is not evidence of a passing remote run.

## Actual execution method

The Docker CLI was unavailable on this Windows PATH, but an existing Docker engine was running. A local Node helper called the Docker Engine API over its Windows named pipe. It built the project context, created a container with `NetworkMode: none` and a 1 GiB shared-memory limit, started it, waited for completion and retrieved the logs. No host folders, privileged mode or API credentials were supplied. The container was removed after collecting evidence. The command-line examples above are equivalent reviewer instructions, not a claim that the Docker CLI executed locally.

Raw verification output is included in `evidence/docker-verification.txt`. The final release also records the public CI result when available. Frozen model-input screenshots are never replaced by Linux-rendered images: regeneration and browser audits operate in a temporary directory.

## Practical limits

This verifies a Linux container on the same physical Windows machine used for development. It does not prove another physical machine's configuration or the organizer's unpublished image. The image tag fixes the Playwright release but is not a digest lock for every operating-system package. Browser pixels can differ across operating systems; the released evaluation hashes always refer to the frozen supplied inputs. Initial dependency downloads require working registry access and disk space.


## Independent hosted check

The GitHub-hosted Ubuntu workflow also completed successfully for implementation commit `fc97e7f169d680f54c8a73dbc1da4ac661a18e2e`: https://github.com/AnanthKumar1810/VeriGate-UI/actions/runs/47666567297 . Its job log is included in evidence/github-ci.txt. This adds a separate hosted environment to the local test; it does not certify the organizer's unpublished environment. Later changes in this release concern documentation and the video artifacts; the verification workflow also runs on subsequent pushes.
