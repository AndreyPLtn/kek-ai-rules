<!-- make ai-gen -->
# Состав переносимых профилей

Проверка из корня коллекции — `make ai-gen-check`. Полный состав адаптеров и ресурсов доступен через `make -s ai-inventory JSON=1`.

- [1 — core](../1-agent-rules-core/AGENTS_README.md) — навыки 3, роли 3, адаптеры Codex 3
- [2 — general](../2-agent-rules-general/AGENTS_README.md) — навыки 8, роли 3, адаптеры Codex 3
- [3 — orchestration-lab](../3-agent-rules-orchestration-lab/AGENTS_README.md) — навыки 8, роли 4, адаптеры Codex 4
- [4 — requirements](../4-agent-rules-requirements/AGENTS_README.md) — навыки 9, роли 4, адаптеры Codex 4
- [5 — fullstack-team](../5-agent-rules-fullstack-team/AGENTS_README.md) — навыки 9, роли 7, адаптеры Codex 7
- [6 — frontend](../6-agent-rules-frontend/AGENTS_README.md) — навыки 14, роли 4, адаптеры Codex 4
- [7 — multi-repo](../7-agent-rules-multi-repo/AGENTS_README.md) — навыки 10, роли 3, адаптеры Codex 3

## Навыки

| Источник | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| [address-review](../skills-store/address-review/README.md) | — | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [analyze-requirements](../skills-store/analyze-requirements/README.md) | — | — | — | ✓ | — | — | — |
| [configure-sources](../skills-store/configure-sources/README.md) | — | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [cross-service-analysis](../skills-store/cross-service-analysis/README.md) | — | — | — | — | — | — | ✓ |
| [design-system](../skills-store/design-system/README.md) | — | — | — | — | — | ✓ | — |
| [diagnose-bug](../skills-store/diagnose-bug/README.md) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [frontend-performance](../skills-store/frontend-performance/README.md) | — | — | — | — | — | ✓ | — |
| [maintain-docs](../skills-store/maintain-docs/README.md) | — | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [react-composition](../skills-store/react-composition/README.md) | — | — | — | — | — | ✓ | — |
| [research-code](../skills-store/research-code/README.md) | — | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [reuse-first](../skills-store/reuse-first/README.md) | — | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [review-change](../skills-store/review-change/README.md) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [task-handoff](../skills-store/task-handoff/README.md) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [ui-design](../skills-store/ui-design/README.md) | — | — | — | — | — | ✓ | — |
| [ux-review](../skills-store/ux-review/README.md) | — | — | — | — | — | ✓ | — |
| [verify-integration](../skills-store/verify-integration/README.md) | — | — | — | — | ✓ | — | ✓ |
| [verify-ui](../skills-store/verify-ui/README.md) | — | — | — | — | — | ✓ | — |

## Роли

| Источник | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| [architect](../roles-store/architect/README.md) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [developer](../roles-store/developer/README.md) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [developer-backend](../roles-store/developer-backend/README.md) | — | — | — | — | ✓ | — | — |
| [developer-frontend](../roles-store/developer-frontend/README.md) | — | — | — | — | ✓ | — | — |
| [reviewer](../roles-store/reviewer/README.md) | — | — | ✓ | — | — | — | — |
| [system-analyst](../roles-store/system-analyst/README.md) | — | — | — | ✓ | — | — | — |
| [tester](../roles-store/tester/README.md) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| [tester-backend](../roles-store/tester-backend/README.md) | — | — | — | — | ✓ | — | — |
| [tester-frontend](../roles-store/tester-frontend/README.md) | — | — | — | — | ✓ | — | — |
| [ui-designer](../roles-store/ui-designer/README.md) | — | — | — | — | — | ✓ | — |

## Файлы навыков

- `address-review` — [references/feedback-triage.md](../skills-store/address-review/references/feedback-triage.md)
- `analyze-requirements` — [references/issue-analysis.md](../skills-store/analyze-requirements/references/issue-analysis.md), [references/specification-history.md](../skills-store/analyze-requirements/references/specification-history.md)
- `configure-sources` — [references/configuration.md](../skills-store/configure-sources/references/configuration.md), [references/discovery.md](../skills-store/configure-sources/references/discovery.md), [references/validation-cases.md](../skills-store/configure-sources/references/validation-cases.md), [references/validation-rules.md](../skills-store/configure-sources/references/validation-rules.md), [references/verification.md](../skills-store/configure-sources/references/verification.md)
- `design-system` — [references/color-and-contrast.md](../skills-store/design-system/references/color-and-contrast.md), [references/data-visualization.md](../skills-store/design-system/references/data-visualization.md)
- `frontend-performance` — [references/diagnostics.md](../skills-store/frontend-performance/references/diagnostics.md)
- `maintain-docs` — [references/architecture-as-code.md](../skills-store/maintain-docs/references/architecture-as-code.md), [references/generated-docs.md](../skills-store/maintain-docs/references/generated-docs.md)
- `research-code` — [references/cross-service-analysis.md](../skills-store/research-code/references/cross-service-analysis.md), [references/experiment.md](../skills-store/research-code/references/experiment.md)
- `task-handoff` — [references/checkpoint.md](../skills-store/task-handoff/references/checkpoint.md)
- `ui-design` — [references/responsive-and-states.md](../skills-store/ui-design/references/responsive-and-states.md), [references/visual-hierarchy.md](../skills-store/ui-design/references/visual-hierarchy.md)
