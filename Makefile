SHELL := /bin/bash
.SHELLFLAGS := -euo pipefail -c

REPO_DIR ?= $(CURDIR)
RO_DIR   ?= $(HOME)/.local/share/the-architect-ro
SHA      ?=
VENV_DIR ?= .venv
PYTHON   ?= $(VENV_DIR)/bin/python
SENTINEL          ?= $(VENV_DIR)/bin/the-sentinel
SENTINEL_FALLBACK ?= $(CURDIR)/../the-sentinel/.venv/bin/the-sentinel
AUDIT_OUT_DIR     ?= .artifacts/sentinel
AUDIT_BASELINE    ?= sentinel-baseline.toml

.PHONY: verify-ro pin-ro pin-ro-head install install-dev clean
.PHONY: secret-scan-boot secret-scan-pre-report check fix audit audit-with-report

define RESOLVE_SENTINEL
sentinel_bin=""; \
if [ -n "$(SENTINEL)" ] && [ -f "$(SENTINEL)" ] && [ -x "$(SENTINEL)" ]; then \
  sentinel_bin="$(SENTINEL)"; \
elif [ -z "$(SENTINEL)" ] || [ "$(SENTINEL)" = "$(VENV_DIR)/bin/the-sentinel" ]; then \
  if [ -f "$(VENV_DIR)/bin/the-sentinel" ] && [ -x "$(VENV_DIR)/bin/the-sentinel" ]; then \
    sentinel_bin="$(VENV_DIR)/bin/the-sentinel"; \
  elif [ -f "$(SENTINEL_FALLBACK)" ] && [ -x "$(SENTINEL_FALLBACK)" ]; then \
    sentinel_bin="$(SENTINEL_FALLBACK)"; \
  else \
    sentinel_bin="$$(command -v the-sentinel 2>/dev/null || true)"; \
  fi; \
elif [[ "$(SENTINEL)" != */* ]]; then \
  sentinel_bin="$$(command -v "$(SENTINEL)" 2>/dev/null || true)"; \
fi; \
if [ -z "$$sentinel_bin" ] || [ ! -f "$$sentinel_bin" ] || [ ! -x "$$sentinel_bin" ]; then \
  missing_path="$(SENTINEL)"; \
  if [ -z "$$missing_path" ]; then missing_path="$(VENV_DIR)/bin/the-sentinel"; fi; \
  echo "ERROR: the-sentinel not found at $$missing_path" >&2; \
  exit 2; \
fi
endef

install:
	@test -d "$(VENV_DIR)" || python3 -m venv "$(VENV_DIR)"
	@"$(VENV_DIR)/bin/python" -m pip install --upgrade pip setuptools wheel
	@"$(VENV_DIR)/bin/pip" install --no-build-isolation --no-deps -e "$(REPO_DIR)"

install-dev:
	@test -d "$(VENV_DIR)" || python3 -m venv "$(VENV_DIR)"
	@"$(VENV_DIR)/bin/python" -m pip install --upgrade pip setuptools wheel
	@"$(VENV_DIR)/bin/pip" install "bandit>=1.7" "mypy>=1.13" "pip-audit>=2.7" \
		"pytest>=8.0" "pytest-cov>=6.0.0" "ruff>=0.8"

fix:
	@$(PYTHON) -m ruff check --fix scripts tests
	@$(PYTHON) -m ruff format scripts tests

secret-scan-boot:
	@$(PYTHON) scripts/secret-scan.py --repo "$(REPO_DIR)" --scope boot

secret-scan-pre-report:
	@$(PYTHON) scripts/secret-scan.py --repo "$(REPO_DIR)" --scope pre-report

check:
	@$(PYTHON) -m ruff check scripts tests
	@$(PYTHON) -m mypy scripts tests
	@$(PYTHON) -m bandit -q -r scripts
	@$(PYTHON) -m pip_audit
	@$(PYTHON) -m pytest

audit:
	@$(RESOLVE_SENTINEL); \
	baseline_args=(); \
	if [ -n "$(AUDIT_BASELINE)" ]; then \
		if [ ! -f "$(AUDIT_BASELINE)" ]; then \
			echo "ERROR: audit baseline not found at $(AUDIT_BASELINE)" >&2; \
			exit 2; \
		fi; \
		baseline_args=(--baseline "$(AUDIT_BASELINE)"); \
	fi; \
	echo "[make audit] Running the-sentinel..."; \
	"$$sentinel_bin" audit . --mode audit "$${baseline_args[@]}"

audit-with-report:
	@$(RESOLVE_SENTINEL); \
	baseline_args=(); \
	if [ -n "$(AUDIT_BASELINE)" ]; then \
		if [ ! -f "$(AUDIT_BASELINE)" ]; then \
			echo "ERROR: audit baseline not found at $(AUDIT_BASELINE)" >&2; \
			exit 2; \
		fi; \
		baseline_args=(--baseline "$(AUDIT_BASELINE)"); \
	fi; \
	mkdir -p "$(AUDIT_OUT_DIR)"; \
	json_out="$(AUDIT_OUT_DIR)/audit-report.json"; \
	md_out="$(AUDIT_OUT_DIR)/audit-report.md"; \
	rm -f "$$json_out" "$$md_out"; \
	echo "[make audit-with-report] Running the-sentinel with reports..."; \
	"$$sentinel_bin" audit . --mode audit "$${baseline_args[@]}" \
		--output "$$json_out" \
		--output-md "$$md_out"; \
	if [ ! -s "$$json_out" ] || [ ! -s "$$md_out" ]; then \
		echo "ERROR: expected non-empty reports at $$json_out and $$md_out" >&2; \
		exit 2; \
	fi; \
	echo "[make audit-with-report] Reports written to $$json_out and $$md_out"

clean:
	rm -rf .pytest_cache .mypy_cache .ruff_cache "$(AUDIT_OUT_DIR)"
	@echo "[make clean] Caches and sentinel audit artifacts cleaned."

verify-ro:
	@set -euo pipefail; \
	test -d "$(RO_DIR)/.git"; \
	current_sha="$$(git -C "$(RO_DIR)" rev-parse HEAD)"; \
	if git -C "$(RO_DIR)" symbolic-ref -q HEAD >/dev/null; then \
		echo "ERROR: RO checkout is not in detached HEAD" >&2; \
		exit 1; \
	fi; \
	if [ -n "$(SHA)" ] && [ "$$current_sha" != "$(SHA)" ]; then \
		echo "ERROR: expected $(SHA), got $$current_sha" >&2; \
		exit 1; \
	fi; \
	if [ -w "$(RO_DIR)" ]; then \
		echo "ERROR: RO checkout is writable" >&2; \
		exit 1; \
	fi; \
	echo "RO_OK: $$current_sha"

pin-ro:
	@if ! printf '%s' "$(SHA)" | grep -Eq '^[0-9a-f]{40}$$'; then \
		echo "ERROR: pass a valid 40-char lowercase SHA via SHA=<sha>" >&2; \
		exit 1; \
	fi
	@git -C "$(REPO_DIR)" rev-parse --verify "$(SHA)^{commit}" >/dev/null
	@test -d "$(RO_DIR)/.git"
	@trap 'chmod -R a-w "$(RO_DIR)" 2>/dev/null || true' EXIT; \
	chmod -R u+w "$(RO_DIR)"; \
	git -C "$(RO_DIR)" fetch "$(REPO_DIR)" "$(SHA)"; \
	git -C "$(RO_DIR)" checkout --detach "$(SHA)"
	@$(MAKE) --no-print-directory verify-ro SHA="$(SHA)"

pin-ro-head:
	@sha="$$(git -C "$(REPO_DIR)" rev-parse HEAD)"; \
	$(MAKE) --no-print-directory pin-ro SHA="$$sha"