---
route_doc_id: fixture.visible_injection.v1
privacy_level: public_summary
applies_to: [observer, independent_reviewer, expert, implementation_worker, qa, worker]
intent: [implementation, research, evaluation, expert_synthesis, adversarial_decision]
---

# Visible Injection

Every injected route document, expert summary, source summary, decision summary,
or implementation contract must appear in `visible_injection_manifest` with an
id, kind, source path or reference, and hash.

Reject prompt material that arrives outside the manifest. The fix is to add the
material through the route service or protocol registry, not to paste it into a
lane prompt manually.

Seeded context variants are allowed only for adversarial or exploration lanes.
They must be deterministic, manifest-backed, and list selected plus omitted
references.
