# Content Production Demo Capture Plan

## Inputs

- Storyboard: `content-system/storyboard.md`
- Shot list: `content-system/shot-list.md`
- Demo brief: `content-system/demo-brief.md`
- Route evidence: `route-20260531-9714f68dd7`
- Parent backlog: `CS-CONTENT-PRODUCTION-VIDEO-DEMO-20260531`
- Render E2E backlog: `CS-CONTENT-DEMO-RENDER-E2E-20260531`

## Public Cut Captures

| Scene | Source | Capture Action | Proof State |
|---|---|---|---|
| Fuzzy Request | Current task text or demo fixture | Static frame showing the user-level request only | Public-safe intent, no private raw memory. |
| Expert Route | Public-safe route summary | Terminal or dashboard capture of selected lanes | Route id and expert domains visible. |
| Backlog Contract | Aming Claw backlog detail | Dashboard or MCP summary capture | Target files and acceptance criteria visible. |
| Production Plan | Source markdown artifacts | Rendered markdown or editor capture | Brief, storyboard, shot list, and render pipeline visible. |
| Evidence Gate | Test output | Terminal capture | Focused tests pass. |
| Repeatable Output | Render pipeline summary | Markdown capture | Capture, narration, captions, assembly, and QA declared. |

## Proof Cut Captures

The proof cut may pause on governance evidence that is too dense for the public
cut:

- route context hash
- backlog ids
- target files
- acceptance criteria
- timeline event ids
- command outputs
- post-commit graph reconcile status

## CLI Capture Plan

The first media-ingest pass should produce deterministic files under
`content-system/generated-output/`:

```bash
ffprobe -v error -show_format -show_streams -of json input.mp4 \
  > content-system/generated-output/input/metadata.json

ffmpeg -i input.mp4 -vn -ac 1 -ar 16000 \
  content-system/generated-output/input/audio.wav

ffmpeg -i input.mp4 -vf fps=1 \
  content-system/generated-output/input/frames/%06d.jpg

scenedetect -i input.mp4 detect-adaptive list-scenes \
  --output content-system/generated-output/input
```

Transcription may use one local or cloud provider, but the output contract is
always `content-system/generated-output/input/transcript.json` with timestamped
segments and source audio provenance.

## Privacy Gate

- Do not capture private raw decision memory.
- Do not include unreviewed prompt text or hidden model context.
- Voice conversion is blocked unless a consent manifest and reference audio
  hash exist.
- Generated binary assets stay untracked unless explicitly approved.
