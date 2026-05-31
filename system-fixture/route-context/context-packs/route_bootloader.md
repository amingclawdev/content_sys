---
route_doc_id: fixture.route_bootloader.v1
privacy_level: public_summary
applies_to: [observer, independent_reviewer, expert, implementation_worker, qa, worker]
intent: [implementation, research, evaluation, expert_synthesis, adversarial_decision, qa_verification]
---

# Route Bootloader

Use the route service as the source of runnable context.

1. Capture the user intent and current stage.
2. Resolve route profile, visible alerts, prompt contracts, and action policy.
3. Use only context listed in the visible injection manifest.
4. Verify allowed and blocked actions before dispatch or mutation.
5. Carry `route_context_hash` and `prompt_contract_id` through every worker,
   expert, review, and write-capable protocol call.
6. Stop if runtime freshness or route gate validation fails.
