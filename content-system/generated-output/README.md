# Generated Output Policy

This directory is the planned destination for reproducible demo media outputs.
Only this README is source-controlled by default.

## Expected Layout

```text
content-system/generated-output/
  input/
    metadata.json
    audio.wav
    scenes.csv
    transcript.json
    frames/
  captures/
    public/
    proof/
  audio/
    public-narration.wav
    proof-narration.wav
  captions/
    public.vtt
    proof.vtt
  render/
    demo-public.mp4
    demo-proof.mp4
    render-manifest.json
```

## Tracking Rule

Generated binary files are excluded from source control unless an operator
explicitly approves committing a small fixture. The render manifest should
record commands, source artifact hashes, tool versions, privacy review, and
backlog ids.

## Current Status

No generated media is required for the scenario-contract step. The render E2E
row is satisfied only after MP4, captions, narration, transcript, and manifest
outputs are produced or an explicit narrower close contract replaces them.
