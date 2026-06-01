# Content Production System Render Pipeline

## Pipeline Phases

1. Plan
   - Resolve route context.
   - Confirm selected expert lanes.
   - Freeze target files and acceptance criteria.
   - Create or import a video request through
     `content-system/video-request-workflow.json`.
   - Version requirement edits as brief revisions instead of replacing the
     original request.

2. Capture
   - Record dashboard or browser states with Playwright when available.
   - Capture source-controlled markdown artifacts as rendered pages or editor
     frames.
   - Store raw capture artifacts under a future generated-output directory that
     is excluded from source control unless explicitly approved.

3. Narration
   - Draft narration from `storyboard.md`.
   - Keep the public cut focused on the viewer's object, state, and next action.
   - Keep the proof cut explicit about route hashes and backlog evidence.

4. Captions
   - Generate captions from the final narration script.
   - Preserve terminology: Aming Claw, route context, backlog contract,
     evidence checkpoint
     contract, evidence checkpoint.

5. Assembly
   - Assemble shots in storyboard order.
   - Add simple title cards only when they clarify a transition.
   - Keep source claims backed by visible evidence in the same or adjacent shot.

6. QA
   - Run focused contract tests.
   - Confirm no private raw memory or untracked prompt text appears in frames,
     captions, or narration.
   - Record follow-up backlog rows for deferred live render, browser E2E, or
     distribution work.

## Expected Artifacts

- `content-system/demo-brief.md`
- `content-system/video-request-workflow.json`
- `content-system/video-request-page.html`
- `content-system/storyboard.md`
- `content-system/shot-list.md`
- `content-system/render-pipeline.md`
- `content-system/capture-plan.md`
- `content-system/narration-script.md`
- `content-system/captions/README.md`
- `content-system/test-scenarios/demo-e2e-scenarios.json`
- `content-system/test-scenarios/current-satisfaction.json`
- `content-system/test-scenarios/toolchain-status.json`
- `content-system/test-scenarios/input-video-analysis.json`
- `content-system/generated-output/README.md`
- Future generated media, transcript, caption, and render outputs under
  `content-system/generated-output/`.

## Scenario Gate

The render E2E row is checked through
`content-system/test-scenarios/demo-e2e-scenarios.json`. The current
satisfaction report must not claim final video completion until the expected
MP4 files, caption files, narration audio, transcript, and render manifest
exist or a narrower close contract is explicitly approved.

## Installed CLI Toolchain

The first local install pass records the exact executable paths, model files,
and smoke-test output in `content-system/test-scenarios/toolchain-status.json`.
The smoke test proves text-to-speech, speech-to-text, MP4 assembly, frame
extraction, ffprobe metadata reads, and scene detection can run locally. It does
not replace the final production render artifacts.

## Real Input Fixture

The first real input recording is summarized in
`content-system/test-scenarios/input-video-analysis.json`. Generated media stays
under `content-system/generated-output/` and is ignored by git; the committed
summary records source URL, hashes, duration, stream metadata, frame count,
scene count, and transcript evidence.

## E2E Decision

The first implementation row established the source-controlled production
contract and focused validation. `CS-CONTENT-DEMO-RENDER-E2E-20260531` owns the
next step: scenario-based satisfaction checks, CLI media prerequisites,
generated captures, narration, captions, assembly, and render proof.
