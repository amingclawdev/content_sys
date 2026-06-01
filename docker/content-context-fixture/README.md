# Content Context Docker Fixture

This fixture gives `content-sys` a public user simulation lane. It runs in a fresh container, materializes `content-sys` and `aming-claw` inside that container, runs deterministic project tests, and records public-safe route evidence.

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

To test with a local `aming-claw` checkout while still keeping governance inside the container, set `AMING_CLAW_SOURCE` to that checkout. The fixture copies it into the container instead of using the host process.

The fixture does not call models, does not use provider runtimes, and does not depend on local private memory. Write bootstrap is left behind the public route context gate unless a later operator-approved scenario adds bounded evidence for that path.
