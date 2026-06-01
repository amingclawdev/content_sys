# Content Context Docker Fixture

This fixture gives `content-sys` a public user simulation lane. The host only builds and runs Docker; the container materializes `content-sys` under `/workspace/content-sys`, materializes Aming Claw under `/opt/aming-claw`, starts fresh in-container governance with `/tmp` state, bootstraps only the external `content-sys` checkout, runs deterministic project tests, and records public-safe route evidence.

Default local development mode copies the current worktree into the container so new fixture changes can be tested before they are committed. Public replay mode can clone `main` from the public repositories.

## Local Development

```sh
bash docker/content-context-fixture/run.sh
```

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
