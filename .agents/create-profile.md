# Create a portable profile

1. Define when to choose the profile. Give a representative task and describe how the agent should
   handle it differently from the closest existing profile. Use General as the base for a new
   specialization unless another portable profile already provides the intended workflow.
2. Copy the base into a new `N-agent-rules-<classification>/` directory with an unused positive
   number. Include hidden files and preserve relative symlinks as shown in the
   [profile directory layout](#profile-directory-layout). When combining specializations, follow
   the [composition guide](../2-agent-rules-general/dev_doc/composition.md) to bring the needed roles
   and procedures into one workflow.
3. Keep the shared project obligations. Define the specialization in `.agents/profile.md` and route
   matching tasks from `.agents/README.md`. In the new copy, remove roles, skills, client settings
   and examples that only serve the old specialization. Align the routes and
   [client adapters](../2-agent-rules-general/dev_doc/setup.md) with the resulting roles and skills.
   Source included roles and skills through the [role](update-roles.md) and [skill](update-skills.md)
   update procedures.
4. Update the profile name, selection criteria and actual role and skill counts in `AGENTS_README.md`.
   Add the profile to the [profile catalog](../README.md). Record its membership in the
   [role catalog](../roles-store/README.md) and [skill catalog](../skills-store/README.md).
5. In `dev_doc/evals.md`, cover the representative task and a similar task that should stay on the
   base workflow. Keep any historical results attributed to the profile and snapshot actually tested.
   [Verify the change](../AGENTS.md#verify-the-change) on a standalone copy and record the new profile's results
   in the update log.

## Profile directory layout

Use the role and skill names selected for the new profile wherever `<role>` and `<skill>` appear.
Arrows show relative symlink targets.

```text
N-agent-rules-<classification>/
├── AGENTS.md                       # Entry point for the receiving project
├── AGENTS_README.md                # Profile overview for developers
├── CLAUDE.md                       # Imports @AGENTS.md
├── Makefile                        # Command targets configured by the receiving project
├── .agents/
│   ├── README.md                   # Context router
│   ├── workflow.md                 # Shared workflow and responsibilities
│   ├── profile.md                  # Specialization and when it applies
│   ├── execution.md                # Delegation and external actions
│   ├── verification.md
│   ├── verification/               # Cleanup checks and conflicting evidence
│   ├── cohesion-coupling.md
│   ├── roles/<role>.md             # Local role instructions for this project
│   └── skills/<skill> -> ../../skills/<skill>
├── skills/<skill>/
│   ├── SKILL.md                    # Canonical procedure within this profile
│   └── references/                 # Include when the skill provides reference files
├── .claude/
│   ├── agents/<role>.md -> ../../.agents/roles/<role>.md
│   └── skills/<skill> -> ../../skills/<skill>
├── .codex/
│   ├── config.toml
│   └── agents/<role>.toml          # Directs Codex to read .agents/roles/<role>.md
└── dev_doc/
    ├── README.md                   # Map of the profile's documentation
    ├── setup.md
    ├── workflow.md
    ├── composition.md
    ├── terms.md
    └── evals.md
```

Add specialized instructions under `.agents/` and developer guides or examples under `dev_doc/`
when the profile needs them.
