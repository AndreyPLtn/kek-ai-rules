<!-- make ai-gen -->
# Состав переносимых профилей

Проверка из корня коллекции — `make ai-gen-check`. Полный состав адаптеров и ресурсов доступен через `make -s ai-inventory JSON=1`.

| Паспорт | Навыки | Роли | Адаптеры Codex | Рецепт | Специализация | Условие подключения |
| --- | ---: | ---: | ---: | --- | --- | --- |
| [1 — core](../profiles/1-agent-rules-core/AGENTS_README.md) | 3 | 3 | 3 | [TOML](../stores/recipes/core/profile.toml) | [profile.md](../stores/recipes/core/profile.md) | [route.md](../stores/recipes/core/route.md) |
| [2 — general](../profiles/2-agent-rules-general/AGENTS_README.md) | 9 | 3 | 3 | [TOML](../stores/recipes/general/profile.toml) | [profile.md](../stores/recipes/general/profile.md) | [route.md](../stores/recipes/general/route.md) |
| [3 — orchestration-lab](../profiles/3-agent-rules-orchestration-lab/AGENTS_README.md) | 10 | 4 | 4 | [TOML](../stores/recipes/orchestration-lab/profile.toml) | [profile.md](../stores/recipes/orchestration-lab/profile.md) | [route.md](../stores/recipes/orchestration-lab/route.md) |
| [4 — requirements](../profiles/4-agent-rules-requirements/AGENTS_README.md) | 10 | 4 | 4 | [TOML](../stores/recipes/requirements/profile.toml) | [profile.md](../stores/recipes/requirements/profile.md) | [route.md](../stores/recipes/requirements/route.md) |
| [5 — fullstack-team](../profiles/5-agent-rules-fullstack-team/AGENTS_README.md) | 10 | 7 | 7 | [TOML](../stores/recipes/fullstack-team/profile.toml) | [profile.md](../stores/recipes/fullstack-team/profile.md) | [route.md](../stores/recipes/fullstack-team/route.md) |
| [6 — frontend](../profiles/6-agent-rules-frontend/AGENTS_README.md) | 15 | 4 | 4 | [TOML](../stores/recipes/frontend/profile.toml) | [profile.md](../stores/recipes/frontend/profile.md) | [route.md](../stores/recipes/frontend/route.md) |
| [7 — multi-repo](../profiles/7-agent-rules-multi-repo/AGENTS_README.md) | 11 | 3 | 3 | [TOML](../stores/recipes/multi-repo/profile.toml) | [profile.md](../stores/recipes/multi-repo/profile.md) | [route.md](../stores/recipes/multi-repo/route.md) |

## Навыки

| Источник | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| [address-review](../stores/skills/address-review/README.md) | — | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [analyze-requirements](../stores/skills/analyze-requirements/README.md) | — | — | — | ✓ | — | — | — |
| [capture-lessons](../stores/skills/capture-lessons/README.md) | — | — | ✓ | — | — | — | — |
| [configure-sources](../stores/skills/configure-sources/README.md) | — | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [cross-service-analysis](../stores/skills/cross-service-analysis/README.md) | — | — | — | — | — | — | ✓ |
| [design-system](../stores/skills/design-system/README.md) | — | — | — | — | — | ✓ | — |
| [diagnose-bug](../stores/skills/diagnose-bug/README.md) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [frontend-performance](../stores/skills/frontend-performance/README.md) | — | — | — | — | — | ✓ | — |
| [maintain-docs](../stores/skills/maintain-docs/README.md) | — | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [react-composition](../stores/skills/react-composition/README.md) | — | — | — | — | — | ✓ | — |
| [research-code](../stores/skills/research-code/README.md) | — | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [reuse-first](../stores/skills/reuse-first/README.md) | — | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [review-change](../stores/skills/review-change/README.md) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [security-review](../stores/skills/security-review/README.md) | — | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [task-handoff](../stores/skills/task-handoff/README.md) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [ui-design](../stores/skills/ui-design/README.md) | — | — | — | — | — | ✓ | — |
| [ux-review](../stores/skills/ux-review/README.md) | — | — | — | — | — | ✓ | — |
| [verify-integration](../stores/skills/verify-integration/README.md) | — | — | — | — | ✓ | — | ✓ |
| [verify-ui](../stores/skills/verify-ui/README.md) | — | — | — | — | — | ✓ | — |

## Роли

| Источник | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| [architect](../stores/roles/architect/README.md) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [developer](../stores/roles/developer/README.md) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [developer-backend](../stores/roles/developer-backend/README.md) | — | — | — | — | ✓ | — | — |
| [developer-frontend](../stores/roles/developer-frontend/README.md) | — | — | — | — | ✓ | — | — |
| [reviewer](../stores/roles/reviewer/README.md) | — | — | ✓ | — | — | — | — |
| [system-analyst](../stores/roles/system-analyst/README.md) | — | — | — | ✓ | — | — | — |
| [tester](../stores/roles/tester/README.md) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [tester-backend](../stores/roles/tester-backend/README.md) | — | — | — | — | ✓ | — | — |
| [tester-frontend](../stores/roles/tester-frontend/README.md) | — | — | — | — | ✓ | — | — |
| [ui-designer](../stores/roles/ui-designer/README.md) | — | — | — | — | — | ✓ | — |

## Файлы навыков

- `address-review` — [references/feedback-triage.md](../stores/skills/address-review/references/feedback-triage.md)
- `analyze-requirements` — [references/issue-analysis.md](../stores/skills/analyze-requirements/references/issue-analysis.md), [references/specification-history.md](../stores/skills/analyze-requirements/references/specification-history.md)
- `configure-sources` — [references/configuration.md](../stores/skills/configure-sources/references/configuration.md), [references/discovery.md](../stores/skills/configure-sources/references/discovery.md), [references/validation-cases.md](../stores/skills/configure-sources/references/validation-cases.md), [references/validation-rules.md](../stores/skills/configure-sources/references/validation-rules.md), [references/verification.md](../stores/skills/configure-sources/references/verification.md)
- `design-system` — [references/color-and-contrast.md](../stores/skills/design-system/references/color-and-contrast.md), [references/data-visualization.md](../stores/skills/design-system/references/data-visualization.md), [references/existing-ui-analysis.md](../stores/skills/design-system/references/existing-ui-analysis.md)
- `diagnose-bug` — [references/agent-traces.md](../stores/skills/diagnose-bug/references/agent-traces.md)
- `frontend-performance` — [references/diagnostics.md](../stores/skills/frontend-performance/references/diagnostics.md)
- `maintain-docs` — [references/architecture-as-code.md](../stores/skills/maintain-docs/references/architecture-as-code.md), [references/cleanup.md](../stores/skills/maintain-docs/references/cleanup.md), [references/generated-docs.md](../stores/skills/maintain-docs/references/generated-docs.md)
- `research-code` — [references/cross-service-analysis.md](../stores/skills/research-code/references/cross-service-analysis.md), [references/experiment.md](../stores/skills/research-code/references/experiment.md)
- `reuse-first` — [references/dependency-selection.md](../stores/skills/reuse-first/references/dependency-selection.md)
- `review-change` — [references/finding-validation.md](../stores/skills/review-change/references/finding-validation.md), [references/git-scope.md](../stores/skills/review-change/references/git-scope.md), [references/incremental-review.md](../stores/skills/review-change/references/incremental-review.md), [references/large-changes.md](../stores/skills/review-change/references/large-changes.md), [references/reporting.md](../stores/skills/review-change/references/reporting.md), [references/review-dimensions.md](../stores/skills/review-change/references/review-dimensions.md)
- `security-review` — [references/ai-agent-security.md](../stores/skills/security-review/references/ai-agent-security.md), [references/finding-assessment.md](../stores/skills/security-review/references/finding-assessment.md), [references/fix-verification.md](../stores/skills/security-review/references/fix-verification.md), [references/threat-model.md](../stores/skills/security-review/references/threat-model.md)
- `task-handoff` — [references/checkpoint.md](../stores/skills/task-handoff/references/checkpoint.md)
- `ui-design` — [references/comparative-research.md](../stores/skills/ui-design/references/comparative-research.md), [references/live-reference.md](../stores/skills/ui-design/references/live-reference.md), [references/motion-and-interactions.md](../stores/skills/ui-design/references/motion-and-interactions.md), [references/responsive-and-states.md](../stores/skills/ui-design/references/responsive-and-states.md), [references/visual-hierarchy.md](../stores/skills/ui-design/references/visual-hierarchy.md)
- `verify-integration` — [references/message-contracts.md](../stores/skills/verify-integration/references/message-contracts.md)
- `verify-ui` — [references/visual-comparison.md](../stores/skills/verify-ui/references/visual-comparison.md)
