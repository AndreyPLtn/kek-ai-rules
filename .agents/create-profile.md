# Create a portable profile

1. Define when to choose the profile. Give a representative task and describe how the agent should
   handle it differently from the closest existing profile. Use General as the base for a new
   specialization unless another portable profile already provides the intended workflow.
2. Create `stores/recipes/<slug>/profile.toml`, `profile.md` and `route.md` from the closest
   [recipe](../stores/recipes/README.md). Pick an unused positive number, then select the ordered
   skills, roles, workflow, settings, documentation and evaluation blocks explicitly. For combinations
   follow the [composition guide](../profiles/2-agent-rules-general/docs/composition.md).
3. Put reusable policies in [stores/rules](../stores/rules/README.md), human-facing material in
   [stores/docs](../stores/docs/README.md) and checks in [stores/evals](../stores/evals/README.md).
   Include navigation to every guide. Keep historical results with the profile that produced them.
   Follow the [role](update-roles.md) and [skill](update-skills.md) update procedures.
4. Link the new passport from the [root catalog](../README.md#выбор-профиля). Describe when to use
   the profile. Leave skill and role counts to the generated passport and inventory.
   [Build and sync](../tools/README.md#обновить-профили-в-коллекции) the numbered directory,
   adapters and membership columns. Check the recipe links in the regenerated inventory.
5. Exercise a representative task and a similar task that should stay on the base workflow.
   [Verify the change](../AGENTS.md#verify-the-change) in an isolated copy with the following
   layout and log the actual results.

## Profile directory layout

Use the role and skill names selected for the new profile wherever `<role>` and `<skill>` appear.
Arrows show relative symlink targets.

```text
N-agent-rules-<classification>/
├── AGENTS.md                       # Entry point for the receiving project
├── README.md                       # Profile overview and quick start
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
└── docs/
    ├── README.md                   # Map of the profile's documentation
    ├── setup.md
    ├── sources.md
    ├── workflow.md
    ├── composition.md
    ├── terms.md
    └── evals.md
```

Add specialized instructions under `.agents/`. Link standalone guides from `docs/README.md`.
When a topic needs several pages, link a short `docs/<domain>/README.md` from that index and
put the details in sibling pages. See the [Lab example](../profiles/3-agent-rules-orchestration-lab/docs/orchestration/README.md).
