# New System Fixture

This fixture is the starting point for a new route-context-backed system. It
keeps the reusable operating model in files so a new project can start with
right-context routing, hot-loaded guidance, and governance evidence before it
adds product-specific code.

## What To Copy

Copy the whole `fixtures/new-system` directory into the new system and replace
the placeholders listed in `manifest.json`:

- `content-sys`: stable machine id, such as `promotion-system`.
- `Content Production System`: human readable name.
- `project-maintainer`: operator or team that owns the system boundary.
- `<repo-root>`: root path of the new project.
- `2026-05-31T05:30:28Z`: ISO date used for initial audit records.

## Baseline Systems

The fixture includes eight baseline systems:

- `system_map`: file and domain map for structure, ownership, dependencies, and
  graph reconcile hooks.
- `hot_update`: runtime watch policy for file-backed configuration, route docs,
  protocol metadata, and code reload boundaries.
- `route_context`: intent routing, visible alerts, prompt contracts, context
  budgets, and action policy.
- `protocol_registry`: file-backed protocol entries for hot-loadable behavior.
- `expert_routing`: expert selection rules, public-source fallback policy, and
  reason/outcome packet shape.
- `memory_dogfood`: feedback and lesson lifecycle without exposing private raw
  memory.
- `governance_boundary`: backlog, graph, timeline, and close-gate expectations
  for Aming Claw managed work.
- `evidence_qc`: test, review, and dispatch evidence needed before merge or
  close.

## Bootstrap Order

1. Instantiate `manifest.json` and `map/system-map.json`.
2. Register the governance boundary and create the first backlog item.
3. Enable hot-update checks and route-context resolution.
4. Register file-backed protocols.
5. Add expert profiles through routed public/source-backed synthesis.
6. Capture dogfood feedback and promote lessons only after review.
7. Require evidence gates before release or close.

## Design Rule

Do not encode long identity or role instructions in static skill text. Keep the
skill surface small and let the route service assemble visible, hashable context
for each task. A worker prompt should be reproducible from route config,
context-pack docs, manifest entries, and prompt contract hashes.
