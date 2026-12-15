.DEFAULT_GOAL := help

DEV_CMD :=
CHECK_CMD :=
TEST_CMD :=
BUILD_CMD :=

.PHONY: help dev check test build

help:
	@printf '%s\n' 'dev    Run DEV_CMD' 'check  Run CHECK_CMD' 'test   Run TEST_CMD' 'build  Run BUILD_CMD' '' 'Set the command variables in Makefile to documented project commands.' 'You can also pass a command variable on the make command line.' 'Unconfigured targets fail; help does not run project commands.'
	@printf '%s\n' 'Sources: ai-sources, ai-sources-check, ai-sources-doctor, ai-sources-probe, ai-sources-test'

dev:
	$(if $(strip $(DEV_CMD)),$(DEV_CMD),$(error Set DEV_CMD to the project development command in Makefile or on the command line))

check:
	$(if $(strip $(CHECK_CMD)),$(CHECK_CMD),$(error Set CHECK_CMD to the project check command in Makefile or on the command line))

test:
	$(if $(strip $(TEST_CMD)),$(TEST_CMD),$(error Set TEST_CMD to the project test command in Makefile or on the command line))

build:
	$(if $(strip $(BUILD_CMD)),$(BUILD_CMD),$(error Set BUILD_CMD to the project build command in Makefile or on the command line))

PYTHON ?= python3
SOURCE_TOOLS := skills/configure-sources/scripts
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
