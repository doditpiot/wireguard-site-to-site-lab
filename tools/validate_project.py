#!/usr/bin/env python3
"""
Validate the repository structure and the generated WireGuard files.

Author: HAMAILI Ahmed-Imad
"""

from __future__ import annotations

import ipaddress
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE64_KEY = re.compile(r"^[A-Za-z0-9+/]{43}=$")


def require(path: str) -> Path:
    """Return a path if it exists, otherwise raise a clear validation error."""

    target = ROOT / path
    if not target.exists():
        raise AssertionError(f"Missing required file or directory: {path}")
    return target


def validate_topology() -> None:
    """Validate the network topology values."""

    topology = json.loads(require("config/topology.json").read_text(encoding="utf-8"))
    ipaddress.ip_network(topology["vpn"]["network"], strict=False)

    for site in (topology["site_a"], topology["site_b"]):
        ipaddress.ip_network(site["lan_cidr"], strict=False)
        ipaddress.ip_interface(site["wg_address"])
        if not site["name"]:
            raise AssertionError("Site name cannot be empty")


def validate_generated_configs() -> None:
    """Check that generated WireGuard configs look usable."""

    for relative in ["generated/site-a/wg0.conf", "generated/site-b/wg0.conf"]:
        content = require(relative).read_text(encoding="utf-8")
        for section in ["[Interface]", "[Peer]", "PrivateKey", "PublicKey", "AllowedIPs"]:
            if section not in content:
                raise AssertionError(f"{relative} does not contain {section}")

        for key_name in ["PrivateKey", "PublicKey"]:
            for line in content.splitlines():
                if line.startswith(key_name):
                    key = line.split("=", 1)[1].strip()
                    if not BASE64_KEY.match(key):
                        raise AssertionError(f"Invalid {key_name} format in {relative}")


def validate_docs() -> None:
    """Ensure that documentation assets are present."""

    require("README.md")
    require("docs/figures/site-to-site-architecture.png")
    require("docs/figures/packet-flow.png")
    require("docs/figures/wireguard-handshake.png")
    require("docs/notes/routing-plan.md")
    require("scripts/linux/install_wireguard.sh")
    require("scripts/linux/apply_gateway_settings.sh")
    require("scripts/linux/show_status.sh")


def main() -> int:
    validate_topology()
    validate_generated_configs()
    validate_docs()
    print("Project validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
