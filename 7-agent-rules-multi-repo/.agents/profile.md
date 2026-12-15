# Multi-repository work

For a task confined to one checkout, use its local instructions, working tree and checks.
Follow the ordinary workflow. Do not enumerate unrelated services or delegate by default.

When a path crosses independently versioned repositories, identify the affected checkouts
using the [map](knowledge/repositories.md) or actual manifests. The workspace root may have
no Git history. Establish each repository's own instructions, revision, relevant staged,
unstaged and untracked changes, base for review and documented test command.
Do not update branches or fetch dependencies just to align the checkouts.

Use [cross-service-analysis](../skills/cross-service-analysis/SKILL.md) for a trace or impact
question. For a symptom start with diagnosis. For implementation identify one owner per
shared contract, generated client, fixture and lockfile. Check the version actually consumed
before changing an adjacent library. Sequence dependent migrations and recheck each affected diff.
Use [verify-integration](../skills/verify-integration/SKILL.md) for the joined path. Identify real
and simulated participants, unsupported combinations and gaps. Preserve the revision set and
outstanding operations by repository on handoff. Report inaccessible services without inferring
their state from a local checkout.
