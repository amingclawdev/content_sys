---
route_doc_id: fixture.observer_boundary.v1
privacy_level: public_summary
applies_to: [observer, independent_reviewer]
intent: [implementation, evaluation, qa_verification, backlog_filing]
---

# Observer Boundary

Observer and independent reviewer do not implement directly.

Observer captures intent, resolves route context, reviews the prompt contract,
dispatches bounded workers, verifies evidence, and owns merge or close
decisions.

Independent reviewer checks the same visible route context, prompt contract,
reason/outcome packets, evidence hashes, and risk list. The reviewer does not
mutate files and does not create hidden implementation instructions.

Implementation belongs to a bounded worker with accepted target files,
acceptance criteria, constraints, out-of-scope text, evidence requirements, and
route context hash.
