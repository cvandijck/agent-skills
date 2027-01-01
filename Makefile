# The APM version is pinned here, for local runs and CI alike.
APM := uvx --from apm-cli==1.0.2 apm
PLUGINS := $(patsubst %/apm.yml,%,$(wildcard plugins/*/apm.yml))
BASE ?= origin/main

.PHONY: help pack check check-versions

help: ## List the targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | sed -E 's/:.*## /\t/' | expand -t 18

pack: ## Generate the plugin and marketplace manifests from the apm.yml files and claude-extras.json
	@set -e; for plugin in $(PLUGINS); do (cd $$plugin \
		&& rm -rf plugin.json build/agent-plugin \
		&& $(APM) pack --force --offline \
		&& $(APM) pack --format agent-plugin --offline -o build/agent-plugin \
		&& cp build/agent-plugin/*/plugin.json plugin.json); done
	@$(APM) pack --offline --check-versions
	@$(APM) pack --offline
	@uv run --no-project scripts/add_claude_extras.py

check: pack ## Fail when a committed manifest is stale or a skill hides Unicode characters
	@test -z "$$(git status --porcelain -- .claude-plugin 'plugins/*/.claude-plugin' 'plugins/*/plugin.json')" || { echo 'error: stale manifests; commit what `make pack` generated'; exit 1; }
	@set -e; for file in $$(git ls-files 'plugins/*.md'); do $(APM) audit --file "$$file"; done

check-versions: ## Fail when a plugin changed since BASE (origin/main) without a new version
	@BASE=$(BASE) scripts/check_versions.sh $(PLUGINS)
