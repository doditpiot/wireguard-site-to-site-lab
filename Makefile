# WireGuard Site-to-Site VPN helper targets
# Author: HAMAILI Ahmed-Imad

PYTHON ?= python3

.PHONY: generate validate lint-scripts

generate:
	$(PYTHON) tools/generate_configs.py --topology config/topology.json --output generated --force

validate:
	$(PYTHON) tools/validate_project.py

lint-scripts:
	bash -n scripts/linux/*.sh
