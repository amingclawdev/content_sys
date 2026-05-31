# Content Production System Shot List

| Shot | Source | Capture Method | Required Proof |
|---|---|---|---|
| Request capture | Current thread or demo fixture | Static frame or browser capture | Public-safe task text only. |
| Expert routing | Public-safe route output | Terminal capture or dashboard card | Selected expert ids and route hash visible. |
| Backlog contract | Aming Claw backlog detail | Dashboard or MCP output capture | Target files, acceptance criteria, and cross-project provenance visible. |
| Demo brief | `content-system/demo-brief.md` | Editor or rendered markdown | Goal, audience, claim, duration, and done definition visible. |
| Storyboard | `content-system/storyboard.md` | Editor or rendered markdown | Scene table maps each beat to evidence. |
| Render pipeline | `content-system/render-pipeline.md` | Editor or rendered markdown | Capture, narration, captions, assembly, QA, and artifact paths visible. |
| Verification | Unit test output | Terminal capture | Focused contract test passes. |
| Close gate | Timeline evidence | MCP/dashboard capture | Implementation, verification, and close-ready events recorded. |

## Capture Rules

- Do not show private raw decision memory.
- Prefer stable source artifacts over transient terminal scrollback.
- Keep each shot tied to one viewer takeaway.
- If a shot requires live dashboard state, also capture the backing backlog id
  or route hash so the proof is reproducible.
