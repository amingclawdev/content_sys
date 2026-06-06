# Content Context Docker Fixture

This fixture gives `content-sys` a public user simulation lane. The host only builds and runs Docker; the container materializes `content-sys` under `/workspace/content-sys`, materializes Aming Claw under `/opt/aming-claw`, starts fresh in-container governance with `/tmp` state, bootstraps only the external `content-sys` checkout, runs deterministic project tests, and records public-safe route evidence.

Default local development mode copies the current worktree into the container so new fixture changes can be tested before they are committed. Public replay mode can clone `main` from the public repositories.

## Local Development

```sh
bash docker/content-context-fixture/run.sh
```

The default route is deterministic and no-model. It keeps `live_ai` disabled, forbids model calls, does not pass host provider credentials, and emits `provider_runtime=disabled` in the privacy boundary.

## Public Replay From Main

```sh
CONTENT_CONTEXT_SOURCE_MODE=clone \
CONTENT_SYS_REF=main \
AMING_CLAW_REF=main \
bash docker/content-context-fixture/run.sh
```

Aming Claw is always cloned or checked out inside the container. The fixture does not mount a host Aming Claw checkout, does not require an Aming Claw self graph, and does not bootstrap `/opt/aming-claw` as a governed project.

The fixture does not call models, does not use provider runtimes, does not pass host provider credentials, and does not depend on host-only state. The project bootstrap uses a public `route_waiver` scoped to `/workspace/content-sys`; summary output avoids host paths, credentials, real media URLs, and raw prompt text.

The primary artifact is `/artifacts/content-context-fixture-summary.json`. It reports `container_governance`, `governed_project`, `self_graph_required=false`, `privacy_boundary`, `tests`, `route_plan`, `bootstrap`, and `preflight` statuses.

After the summary is generated, the container emits `/artifacts/content-sys-demo-visualization.json` as a normalized display contract for frontend and demo tests. It contains stable status-card ids, ordered timeline events, container-relative artifact references, SHA-256 digests when available, the public route context hash and prompt contract id, the privacy boundary, and panel ids for rendering outside Docker. The summary is then updated with the visualization artifact path, status, and digest.

## Operator-Approved Live AI Route

The separate route `content_sys_docker_live_ai_fixture` is for live AI demo evidence. It fails closed unless all operator gates are explicit:

```sh
bash docker/content-context-fixture/run.sh \
  --allow-docker \
  --allow-live-ai \
  --provider fake-provider \
  --provider-mode dry_run
```

Normal tests use the `fake-provider` dry-run path. That path proves the route contract, receipt schema, redaction report, and lane evidence without calling a real provider. Receipts from `dry_run`, `fake_provider`, and `receipt_only` are schema proof only: they must report `provider_backed=false`, `calls_models=false`, and `evidence_mode=schema_proof`.

Operator-approved E2E can select the real provider contract mode by passing `--provider-mode live_provider` with the same required `--allow-docker`, `--allow-live-ai`, and `--provider` gates plus an explicit provider command:

```sh
bash docker/content-context-fixture/run.sh \
  --allow-docker \
  --allow-live-ai \
  --provider public-provider-label \
  --provider-mode live_provider \
  --provider-command 'public-provider-cli --model public-demo-model' \
  --provider-timeout-seconds 30
```

The command is passed only for explicit `live_provider` runs. Inside the container, the fixture generates a public Docker replay prompt for a local Codex session, sends that same prompt to the operator command on stdin, hashes the prompt, stdout, stderr, command string, and call proof, then deletes the temporary prompt/output files. A user can also paste the prompt directly into their own local Codex session; the Docker CLI/provider command is only a verification harness for the same prompt, not the primary UX. A nonzero exit or timeout fails closed. `fake-provider` is rejected with `live_provider`; use it only with `dry_run` or other schema-proof modes.

Pre-supplied prompt/output/receipt/call-proof hashes are not accepted as live-provider proof. With `live_provider`, the receipt reports `provider_backed=true`, `calls_models=true`, and `evidence_mode=actual_provider_command_execution` only after the in-container command exits successfully. The artifact policy remains unchanged: only hashes, route refs, provider/model labels, exit status, booleans, timestamps, and byte counts may be stored.

The live route may receive public configuration names such as `CONTENT_CONTEXT_PROVIDER`, `CONTENT_CONTEXT_PROVIDER_MODE`, and `CONTENT_CONTEXT_MODEL`. Auth-bearing values and provider command values are never written to summaries, receipts, logs, or route plans. Provider labels and model names are treated as public metadata; model identity is recorded as a hash in the receipt.

The Codex-session replay prompt asks only for a public-safe replay acknowledgement and summary. It explicitly forbids image generation, private context, credentials, private host paths, raw route memory, real media URLs, and raw provider output persistence while still including the public route id, provider label, provider mode, and model label.

When an outer audited harness reuses provider authentication, pass only the public label `CONTENT_CONTEXT_PROVIDER_AUTH_REUSE_MODE=AUTH_REUSED_FROM_HOST`. The fixture may record that auth-reuse mode as metadata, but credential files and values must stay outside artifacts and must never be baked into images.

Expected live artifacts:

- `/artifacts/content-sys-live-ai-provider-receipt.json`
- `/artifacts/content-sys-live-ai-lane-evidence.json`
- `/artifacts/content-sys-live-ai-redaction-report.json`
- `/artifacts/content-sys-live-ai-public-run-log.json`

The redaction policy is strict: no raw prompt text, no raw model output text, no credential values, no provider command values, no host paths, and no real media URLs. The provider receipt stores route refs, provider mode, model identity hash, command hash, prompt hash, model output hash, stderr hash, call-proof hash, receipt hash, exit status, and byte counts only. The lane evidence records Docker runtime, operator gate, provider receipt lanes, and overlap-window schema fields without storing provider payloads.
