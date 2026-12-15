---
name: software-task-management
description: Turn a brain dump into a reviewable repository task, reconcile overlapping ideas, inspect the backlog, approve scope, checkpoint or pause work, and finalize accepted tasks in the feature PR before merge. Use software-feature-workflow for implementation.
---

# Software task management

Read repository guidance and existing task conventions. Keep one Markdown record per task in the target project's `docs/tasks/` unless it already specifies another location. Create the directory on the first write. A backlog or status query is read-only. Capture and refinement authorize task edits only.

## Capture and refine

1. Identify the user's intended outcome and constraints. Check related tasks by behavior and terminology, including completed work. Inspect relevant project docs, implementation and tests just far enough to distinguish existing behavior from requested changes.
2. Refine an existing draft or backlog item when it covers the same outcome. Preserve prior decisions and tell the user what changed. For approved or active work, keep material additions in a linked draft unless the user approves the scope change. Preserve completed history and link follow-ups. Split unrelated outcomes when they can be accepted independently.
3. Save a useful first pass even when questions remain. Distinguish requirements from proposed defaults. Ask only about choices that materially affect the outcome, cost, risk or verification. Give a recommendation when possible. Return the ID, path, status, proposed behavior and decisions needed for review.

Use the next unused number across current and archived records, keeping the ID and path stable. Adapt this minimal format to local conventions.

```markdown
---
id: TASK-001
status: draft
dependencies: []
---

# Short outcome

## Outcome
Describe who benefits, what changes and what must stay the same.

## Acceptance
- [ ] Given a concrete starting condition, an action produces an observable result.
```

Replace example text. Add scope exclusions, relevant paths, decisions, open questions or milestones only where useful. Include a practical way to verify the result, such as a test command or reproducible playtest with expected behavior. Flag subjective acceptance for the user. Avoid inventing performance targets or design decisions. Keep small tasks short.

## Lifecycle

Apply the requested transitions and report the resulting state. A single instruction can cover multiple stages.

| State | When to use it |
| --- | --- |
| `draft` | Captured idea awaiting refinement or user review. |
| `backlog` | Defined work deferred for prioritization, dependencies or approval. |
| `ready` | User approved the scope, material questions are resolved, dependencies are satisfied and acceptance is verifiable. Approval alone leaves implementation for later. |
| `in-progress` | Implementation started or resumed through [software-feature-workflow](../software-feature-workflow/SKILL.md). An explicit request to implement a clear task can also approve it. |
| `paused` | Work intentionally suspended with a checkpoint. |
| `blocked` | Work cannot proceed. Record the blocker, what would resolve it and the next step. Resume when resolved and requested. |
| `review` | Implementation handed off with evidence and outstanding acceptance checks. Return to `in-progress` for requested revisions. |
| `done` | The recorded implementation passed required verification and acceptance. Report integration separately from Git or the PR. |
| `cancelled` | User abandoned the work. Preserve the reason and any partial work. |

For status reports, group tasks by state with IDs, titles, blockers and next actions. Check known feature worktrees for newer checkpoints. Flag conflicting records or missing evidence. A recorded state cannot prove a session is still running.

## Handoff and checkpoints

On start or resume, pass the task ID, record and requested actions to the feature workflow. For task updates, use the working copy associated with the feature. Before resuming, compare the checkpoint against the actual branch, edits, tests and PR. Preserve newer user changes.

At meaningful milestones, pause, blockage or review, update a compact checkpoint in the record. Include the branch or worktree, revision and uncommitted changes, completed work, important decisions, checks and gaps, and the next concrete action. Mark acceptance items only with evidence. Keep enough context for a fresh session to continue. A pause request in another session cannot itself halt a running worker.

## Finalize in the feature branch

Treat “finalize TASK-…” as a request to finish the documentation in the same PR or merge request before merge. Use the feature workflow for Git operations. Respect explicit limits such as “prepare only.”

1. Identify the accepted implementation commit. Verify applicable local tests, CI results and required human acceptance against that revision. Check for intervening changes. If evidence is missing, checks failed or the implementation changed, keep the task in `review` and resolve or report the gap. A request to finalize alone does not establish that a playtest passed.
2. Record `done`, the outcome, tested SHA, actual results and PR or MR link if available. Update relevant permanent docs. Leave merge status to the host so the record stays accurate after integration.
3. Make one documentation-only commit on the feature branch. Include only the task and related documentation. Push to the same branch when authorized. Report the new head, publication state and outstanding merge checks. Never infer permission to publish, change readiness or merge from finalization.

On repeat requests, reuse an accurate completion record. After merge, verify integration and report it without another commit. If a legacy task still needs a documentation update, flag it for an explicit follow-up. Never push directly to the base branch as part of finalization.
