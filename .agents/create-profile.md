# Create a portable profile

1. Define when to choose the profile. Give a representative task and describe how the agent should
   handle it differently from the closest existing profile. Use General as the base for a new
   specialization unless another portable profile already provides the intended workflow.
2. Create `profiles-store/<slug>/profile.toml`, `profile.md` and `route.md` from the closest
   [recipe](../profiles-store/README.md). Pick an unused positive number, then select the ordered
   skills, roles, workflow, settings, documentation and evaluation blocks explicitly. For combinations
   follow the [composition guide](../2-agent-rules-general/dev_doc/composition.md).
3. Put reusable policies in [rules-store](../rules-store/README.md), human-facing material in
   [docs-store](../docs-store/README.md) and checks in [evals-store](../evals-store/README.md).
   Include navigation to every guide. Keep historical results with the profile that produced them.
   Follow the [role](update-roles.md) and [skill](update-skills.md) update procedures.
4. Add the new profile to the [profile catalog](../README.md). Run `make ai-build` and inspect
   `make ai-diff` before `make ai-sync`. The latter creates the numbered directory, adapters,
   membership columns and manifest. Inspect `make ai-gen-diff` before updating the inventory.
5. Exercise a representative task and a similar task that should stay on the base workflow.
   [Verify the change](../AGENTS.md#verify-the-change) in an isolated copy with the following
   layout and log the actual results.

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
│   ├── sources.md
│   ├── sources.example.toml        # Inactive example only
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
    ├── sources.md
    ├── workflow.md
    ├── composition.md
    ├── terms.md
    └── evals.md
```

Add specialized instructions under `.agents/` and developer guides or examples under `dev_doc/`
when the profile needs them.
