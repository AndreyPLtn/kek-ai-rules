# Collection maintenance only. Each portable profile owns its own Makefile.
.DEFAULT_GOAL := help
PYTHON ?= python3
CHECK := $(PYTHON) -B .agents/tools/collection/check.py
NEUTRALITY := $(PYTHON) -IB tools/neutrality/neutrality.py
EVAL := $(PYTHON) -B .agents/tools/collection/evaluate.py
CHECK_TARGETS := ai-check-roles ai-check-skills ai-check-links ai-check-portability \
                 ai-doctor ai-diff ai-sync ai-audit ai-gen-list ai-gen-check ai-gen-diff ai-gen

.PHONY: help ai-check ai-check-neutrality ai-check-stores ai-inventory ai-test ai-eval-plan \
        ai-eval-check ai-routing ai-assemble ai-build $(CHECK_TARGETS)
help:
	@printf '%s\n' 'Проверка среды и коллекции — ai-doctor, ai-check, ai-test' \
	    'Отдельные проверки — ai-check-roles, ai-check-skills, ai-check-links, ai-check-portability' \
	    'Нейтральность материалов — ai-check-neutrality' \
	    'Карта проекта — ai-sources, ai-sources-check, ai-sources-doctor, ai-sources-probe, ai-sources-test' \
	    'Состав и расхождения — ai-inventory [JSON=1], ai-diff, ai-audit' \
	    'Сборка из каталогов — ai-assemble PROFILE=номер OUT=новый_каталог [INTEGRATIONS=gitlab,jira]' \
	    'Все профили — ai-build [OUT=новый_каталог], ai-sync (запись после сверки)' \
	    'Матрица — ai-gen-list, ai-gen-diff, ai-gen-check, ai-gen (запись)' \
	    'Сценарии — ai-eval-plan [PROFILE=номер] [BASE=ветка или CHANGED=путь], ai-eval-check' \
	    'Выбор навыков — ai-routing PROFILE=номер [WORK=копия_без_эталонов] [EVENTS=каталог_журналов]' \
	    'Руководства — 0-agent-rules-reference/sources/11-collection-tools.md и 17-routing-and-outcomes.md'

ai-check-neutrality:
	@$(NEUTRALITY)

ai-check-stores:
	@$(NEUTRALITY) --stores

ai-sync ai-assemble ai-build: ai-check-stores

ai-build:
	@$(PYTHON) -B .agents/tools/collection/assemble.py --all $(if $(filter command line,$(origin OUT)),--out "$$OUT")

ai-assemble:
	@$(PYTHON) -B .agents/tools/collection/assemble.py --profile "$$PROFILE" --out "$$OUT" --integrations "$$INTEGRATIONS"

ai-check: ai-check-neutrality
	$(CHECK) check
	$(EVAL) oracle

$(CHECK_TARGETS):
	$(CHECK) $(@:ai-%=%)

ai-inventory:
	@$(CHECK) inventory $(if $(filter 1,$(JSON)),--json)

export BASE CHANGED
ai-eval-plan:
	@$(EVAL) plan $(if $(filter command line,$(origin PROFILE)),--profile "$$PROFILE")

ai-routing:
	@$(PYTHON) -B .agents/tools/collection/routing.py --profile "$$PROFILE" \
	    $(if $(filter command line,$(origin EVENTS)),--events "$$EVENTS") \
	    $(if $(filter command line,$(origin WORK)),--work "$$WORK")

ai-eval-check:
	@$(EVAL) oracle

ai-test: ai-sources-test
	$(PYTHON) -IB integrations-store/test_review.py
	$(PYTHON) -B -m unittest discover -s .agents/tools/tests
	$(PYTHON) -B -m unittest discover -s tools/gitlab-review/tests
	$(PYTHON) -B -m unittest discover -s tools/neutrality

SOURCE_TOOLS := skills-store/configure-sources/scripts
# Optional source registry. Only probe may invoke an explicitly selected reader.
.PHONY: ai-sources ai-sources-check ai-sources-doctor ai-sources-probe ai-sources-test

ai-sources:
	@$(PYTHON) -IB $(SOURCE_TOOLS)/sources.py list

ai-sources-check ai-sources-doctor:
	@$(PYTHON) -IB $(SOURCE_TOOLS)/sources.py $(@:ai-sources-%=%)

ai-sources-probe:
	@$(PYTHON) -IB $(SOURCE_TOOLS)/sources.py probe $(if $(filter command line,$(origin SOURCE_READER)),--reader "$$SOURCE_READER")

ai-sources-test:
	$(PYTHON) -IB $(SOURCE_TOOLS)/test_sources.py
