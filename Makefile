.PHONY: install smoke smoke-safe

install:
	python3.12 -m venv .venv 2>/dev/null || python3 -m venv .venv
	.venv/bin/python -m pip install -U pip setuptools wheel
	.venv/bin/pip install -e .
	@mkdir -p "$(HOME)/.local/bin"
	@ln -sf "$(CURDIR)/.venv/bin/prompter" "$(HOME)/.local/bin/prompter"
	@echo "installed: $(HOME)/.local/bin/prompter"

smoke-safe:
	./Scripts/smoke-safe.sh

smoke:
	prompter doctor
	prompter hub status || true
	prompter list | head -20
