---
name: github-pull-request-review
description: Review an existing GitHub pull request or a new revision for actionable defects, regressions, and material validation gaps. Use when asked for a PR review or re-review.
---

# GitHub pull request review

1. Resolve the repository and PR from the URL or number, or from the current branch if implied. Record the actual base and head SHA. Read the change description, the complete diff, relevant review threads, and check results. If the API or UI truncates the diff, inspect it locally against the PR's actual comparison base. State any remaining coverage gap.
2. Check the affected behavior in the surrounding code, callers, and tests at the PR head. Use a clean checkout of that revision for any local execution affected by checkout state. Look for concrete regressions introduced by the change, including compatibility, error recovery, and performance where the changed path makes those relevant. Run focused repository checks when they can resolve a material uncertainty. Attribute CI results to CI and report which checks you ran.
3. Return findings first by severity. For each, cite the affected path and line, explain the triggering condition and consequence, and suggest a focused correction. If there are no actionable findings, say so and give any material coverage or validation gaps. On re-review, check the latest head and existing threads, and surface unresolved findings only when they still apply.
4. A review request authorizes reporting findings in chat. Post review comments, approval, or a request for changes on GitHub when explicitly authorized. Verify the current head still matches the reviewed revision before posting and use GitHub's review mechanism.
