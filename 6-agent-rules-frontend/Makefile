.DEFAULT_GOAL := help

DEV_CMD :=
CHECK_CMD :=
TEST_CMD :=
BUILD_CMD :=
RULES_PYTHON ?= python3

.PHONY: help dev check test build validate-rules test-rules

help:
	@printf '%s\n' 'dev             Run DEV_CMD' 'check           Run CHECK_CMD' 'test            Run TEST_CMD' 'build           Run BUILD_CMD' 'validate-rules  Check this instruction bundle (Python 3.11+)' 'test-rules      Test bundle validation in temporary copies (Python 3.11+)' '' 'Set application command variables to documented project commands.' 'Unconfigured application targets fail; help does not run project commands.'

dev:
	$(if $(strip $(DEV_CMD)),$(DEV_CMD),$(error Set DEV_CMD to the project development command in Makefile or on the command line))

check:
	$(if $(strip $(CHECK_CMD)),$(CHECK_CMD),$(error Set CHECK_CMD to the project check command in Makefile or on the command line))

test:
	$(if $(strip $(TEST_CMD)),$(TEST_CMD),$(error Set TEST_CMD to the project test command in Makefile or on the command line))

build:
	$(if $(strip $(BUILD_CMD)),$(BUILD_CMD),$(error Set BUILD_CMD to the project build command in Makefile or on the command line))

validate-rules:
	$(RULES_PYTHON) -B scripts/check_rules.py

test-rules:
	$(RULES_PYTHON) -B scripts/test_check_rules.py
