# Caption Contract

Captions are generated from `content-system/narration-script.md` after the final
voice take is selected.

## Required Outputs

- `content-system/generated-output/captions/public.vtt`
- `content-system/generated-output/captions/proof.vtt`
- Optional SRT mirrors for editors that do not accept VTT.

## Format

Each caption file must:

- use stable timestamps from the rendered narration audio;
- preserve the terms Aming Claw, route context, backlog contract, and evidence
  checkpoint;
- avoid private raw memory, hidden prompt text, and unreviewed transcript text;
- reference the narration source and render manifest in adjacent metadata.

## QA

Caption QA checks that every spoken line has a timestamp, no caption overlaps
the next line, and no caption exposes material outside the public-safe demo
contract.
