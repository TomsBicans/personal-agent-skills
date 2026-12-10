---
name: software-feature-workflow
description: Run a Git feature branch from checkout through implementation, validation, handoff, and approved merge. Use to start or resume feature work, publish an early draft, or coordinate review and user testing.
---

# Software feature workflow

Read the repository guidance for branch naming, setup, checks, builds, and merge policy. Run the stages the user requested. A request to start a local feature alone authorizes local work. Draft publication, marking ready, and merging follow the user's authorization for those stages.

## Start or resume

- Inspect Git status, remotes, and worktrees. Start from the fetched tip of the requested base, or the target repository's default branch when none is specified. Resolve the upstream repository explicitly for forks. Reuse an existing checkout of the intended feature branch, or use a separate worktree when switching the current checkout could disturb unrelated changes. Preserve staged, unstaged, and untracked work.
- For an existing PR, confirm its base, head repository, branch, remote commit SHA, checks, and unresolved feedback. Fast-forward a clean checkout when appropriate. Preserve local commits and reconcile divergence before publishing. Report the checkout path and revision when they affect the next step.

## Publish and implement

- When an early draft is requested, publish it before implementation. Reuse an open PR for the same head repository, branch, and base. If the branch has no commits beyond the base and the host needs one, use an empty commit only if repository policy permits. With Git, `git commit --only --allow-empty -m "Start <feature>"` with no path arguments excludes staged changes. Verify its tree matches its parent's. Record implementation and checks as pending in the draft.
- Implement against the agreed outcome. Before each authorized push, inspect staged changes, outgoing commits, and the complete PR diff for unrelated work. Prefer a normal push. Publish updates to the existing PR and preserve draft status until a readiness change is requested. For GitHub title, body, and publication mechanics, use the [GitHub pull request skill](../github-pull-request/SKILL.md).

## Verify and hand off

- Use repository commands for the tests that cover the change and any required build or packaging. For a pushed handoff, verify the revision being reviewed and tested. If the worktree contains edits that could affect the result, use a clean checkout of that revision. Track build artifacts and local checks against the commit they cover.
- Give the user the PR URL and head SHA, test and build results, material gaps, and artifact paths when applicable. When user acceptance testing or playtesting is needed, provide steps and expected behavior. On GitHub, use the [PR review skill](../github-pull-request-review/SKILL.md) when a review is requested. Recheck the PR head before claiming that evidence applies to it.

## Mark ready or merge

- Change readiness when authorized. Before merging, resolve the approved SHA, confirm it still matches the PR head, and check readiness, required CI and approvals, mergeability, and any required user acceptance. If a corrective push changes the head, obtain approval for the new revision. Wait for in-flight checks if the user requested end-to-end completion and the checks are still progressing.
- Merge only with authorization and follow the repository's merge strategy or queue. Use a host operation that guards the expected head where available, such as `gh pr merge <pr> --match-head-commit <sha>`. Verify whether the PR merged or entered the queue. After a publication or merge error, check the remote state before retrying.
