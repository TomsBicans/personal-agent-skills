---
name: github-pull-request
description: Draft GitHub pull request titles and descriptions, or open and update GitHub PRs when authorized. Use for preparing or publishing a PR for an existing branch.
---

# GitHub pull request

1. Resolve the GitHub host, target repository, base, and head owner and branch. Use the requested base or the repository's default. Check whether a matching open PR already exists, including the head repository for forks. Read the full branch diff against the intended base, including outgoing commits when publishing. For a PR update, read the current body and preserve material context and edits.
2. Apply the repository's PR template and title conventions. In their absence, use a short imperative title and describe the reason for the change, what users or maintainers will see, and how the change was verified. Record test and build commands or CI outcomes with their actual scope and any material gaps. Include known issue links and relevant screenshots or artifacts when available. Describe unfinished work and pending checks clearly in an early draft.
3. Preparing PR copy is a local task. When asked to open or update a PR, publish only the intended changes. A request to open a PR permits pushing the intended branch when needed. Preserve the existing readiness and metadata unless the requested edit changes them. Use a GitHub connector where available. With `gh pr create` or `gh pr edit`, pass the exact multiline body using `--body-file`. Supply explicit base and head for creation and `--draft` when requested.
4. Verify the resulting URL, base, head, and requested edits on GitHub. If a push or create request returns an ambiguous error, inspect the remote branch and look up the matching PR before retrying. Report the result and verification gaps.
