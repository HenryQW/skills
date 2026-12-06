---
name: issue-blueprint
description: Turn a rough multi-issue plan into a user-approved spec and dependency-aware GitHub issue graph. Use when asked to plan a multi-issue feature or create child issues plus a tracker and one final_check. Do not use for a standalone spec or glossary edit.
---

# Issue Blueprint

Turn a rough multi-issue plan into an approved GitHub issue graph without implementing it.

## Memory

Direct invocation owns `$agent-memory`; nested invocation defers it to the
caller. Capture only accepted durable product, domain, or architecture
decisions.

## Workflow

1. Route before planning:
   - one known actionable issue -> `$issue-workbench #<issue>`;
   - clear multi-issue feature -> continue;
   - standalone spec or glossary edit -> stop;
   - missing repository, spec location, or product behavior -> discover authoritative facts, then ask only for unresolved product decisions.
2. Read the relevant project evidence. Use any Repo Surveyor report as input to your own plan.
3. Draft the provisional spec and issue plan. Update terms that change and record decisions that are hard to reverse. Cite the reason for each excluded finding. Use `references/issue-plan.json` and render with `scripts/render_issue_plan.py`. The caller owns the planning commit after finalization. Keep branch state and target validation untouched while the plan is provisional.
4. Run blocker rounds with exactly one read-only adversarial reviewer per round. Pass exact artifact and repository paths. The first round must trace every acceptance criterion to concrete evidence and enforce the issue-plan slicing rules. Resolve discoverable facts from authoritative sources; report inaccessible sources as access blockers and ask the user only for material product decisions. Record answers, update the bundle, and re-render before reviewing only changed or unresolved material.
5. After `PASS`, show the exact spec path, target repository, issue titles, dependency waves, labels, and non-goals. Publish only after explicit approval of that exact graph; earlier plan approval is not publication approval.
6. If approval is withheld or the graph changes, keep the bundle provisional and return to review. Otherwise publish and finalize as below.

## Reviewer contract

The reviewer remains read-only, does not question the user, and returns `PASS` or at most five material blockers ordered by dependency impact and severity:

```text
severity | kind | evidence | issue | recommended resolution
```

Only ambiguity, incorrectness, unsafe behavior, untestability, poor slicing, avoidable interference, or improper sequencing are blockers. Recorded user decisions remain authoritative absent cited contradictory evidence. Missing concrete evidence for an acceptance criterion is an untestability blocker.

## Publish and finalize

Check requested labels, then run:

```bash
python3 <skill_dir>/scripts/publish_issue_plan.py plan.json --repo OWNER/REPO --label enhancement --label ready-for-agent --verify
```

`--verify` self-tests, renders, publishes children then tracker, writes
`.context/issues/numbers.json`, and prints only the absolute working directory
and `Use $shipyard #<parent>` handoff. Do not duplicate successful verification
with `gh issue view`.

The publisher checkpoints each issue and binds its state to the approved plan and repository. On partial failure, fix the cause and rerun the same command with `--resume`; never republish from a changed plan or repository.

Approval withheld or publication incomplete leaves the spec provisional. After complete publication, set an existing spec lifecycle marker to exactly `Approved and published`; do not invent one. Retry failed local finalization without republishing. Only then may the caller create the single planning commit.

## Graph rules

- Prefer the fewest independently verifiable children. Check that same-wave work can run in parallel without interference.
- Each child tests its own output and its declared predecessors. Return defects found during final verification to the child that owns the failed criterion.

## Output discipline

Pass paths instead of pasted artifacts, keep progress phase-level, and never summarize unchanged documents. The main agent owns evidence, blocker disposition, user decisions, and edits.
