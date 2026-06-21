#!/usr/bin/env python3
"""
Generate WireGuard site-to-site configuration files from a topology file.

Author: HAMAILI Ahmed-Imad

The generator creates valid X25519 private/public key pairs and renders two
wg0.conf files: one for the Raspberry Pi gateway and one for the remote edge
site. The output is intentionally explicit so the generated files can be read,
reviewed and adjusted before being installed on real hosts.
"""

from __future__ import annotations

import argparse
import base64
import ipaddress
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

try:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import x25519
except ImportError as exc:  # pragma: no cover - handled for user clarity
    raise SystemExit(
        "Missing dependency: cryptography. Install it with 'pip install -r requirements.txt'."
    ) from exc


@dataclass(frozen=True)
class WireGuardKeys:
    """WireGuard-compatible private and public keys."""

    private_key: str
    public_key: str


def generate_wireguard_keys() -> WireGuardKeys:
    """Generate a Curve25519 key pair in the same base64 format used by WireGuard."""

    private = x25519.X25519PrivateKey.generate()
    public = private.public_key()

    private_raw = private.private_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PrivateFormat.Raw,
        encryption_algorithm=serialization.NoEncryption(),
    )
    public_raw = public.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )

    return WireGuardKeys(
        private_key=base64.b64encode(private_raw).decode("ascii"),
        public_key=base64.b64encode(public_raw).decode("ascii"),
    )


def load_topology(path: Path) -> Dict[str, Any]:
    """Load and validate the topology JSON file."""

    data = json.loads(path.read_text(encoding="utf-8"))
    required_sections = ["vpn", "site_a", "site_b"]
    for section in required_sections:
        if section not in data:
            raise ValueError(f"Missing required topology section: {section}")

    for site_name in ["site_a", "site_b"]:
        site = data[site_name]
        ipaddress.ip_network(site["lan_cidr"], strict=False)
        ipaddress.ip_interface(site["wg_address"])

    ipaddress.ip_network(data["vpn"]["network"], strict=False)
    return data


def render_site_a(topology: Dict[str, Any], site_a: WireGuardKeys, site_b: WireGuardKeys) -> str:
    """Render the WireGuard configuration for Site A."""

    vpn = topology["vpn"]
    a = topology["site_a"]
    b = topology["site_b"]
    return f"""# WireGuard site-to-site configuration - Site A
# Author: HAMAILI Ahmed-Imad
# Host role: {a['role']}
# Local LAN: {a['lan_cidr']}
# Remote LAN: {b['lan_cidr']}

[Interface]
Address = {a['wg_address']}
ListenPort = {vpn['port']}
PrivateKey = {site_a.private_key}

# Enable routing on the gateway before bringing the tunnel up:
#   sysctl -w net.ipv4.ip_forward=1
# Persist it with:
#   echo 'net.ipv4.ip_forward=1' > /etc/sysctl.d/99-wireguard-routing.conf

[Peer]
# Remote edge gateway public key
PublicKey = {site_b.public_key}
AllowedIPs = {b['wg_address'].split('/')[0]}/32, {b['lan_cidr']}
Endpoint = {b['endpoint']}
PersistentKeepalive = {vpn['keepalive']}
"""


def render_site_b(topology: Dict[str, Any], site_a: WireGuardKeys, site_b: WireGuardKeys) -> str:
    """Render the WireGuard configuration for Site B."""

    vpn = topology["vpn"]
    a = topology["site_a"]
    b = topology["site_b"]
    return f"""# WireGuard site-to-site configuration - Site B
# Author: HAMAILI Ahmed-Imad
# Host role: {b['role']}
# Local LAN: {b['lan_cidr']}
# Remote LAN: {a['lan_cidr']}

[Interface]
Address = {b['wg_address']}
ListenPort = {vpn['port']}
PrivateKey = {site_b.private_key}

# Enable routing on the gateway before bringing the tunnel up:
#   sysctl -w net.ipv4.ip_forward=1
# Persist it with:
#   echo 'net.ipv4.ip_forward=1' > /etc/sysctl.d/99-wireguard-routing.conf

[Peer]
# Raspberry Pi gateway public key
PublicKey = {site_a.public_key}
AllowedIPs = {a['wg_address'].split('/')[0]}/32, {a['lan_cidr']}
"""


def render_routes(topology: Dict[str, Any]) -> str:
    """Render static route notes for LAN routers."""

    a = topology["site_a"]
    b = topology["site_b"]
    return f"""# Static route plan
# Author: HAMAILI Ahmed-Imad

# On the Site A LAN router, add:
# Destination: {b['lan_cidr']}
# Next hop:    {a['lan_gateway_ip']} or the LAN IP of the Site A WireGuard gateway

# On the Site B LAN router, add:
# Destination: {a['lan_cidr']}
# Next hop:    {b['lan_gateway_ip']} or the LAN IP of the Site B WireGuard gateway

# If static routes cannot be added on the LAN routers, use the NAT helper scripts
# in scripts/linux as a practical fallback. Static routes remain the cleaner
# site-to-site design because hosts keep their original source addresses.
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate WireGuard site-to-site configs.")
    parser.add_argument("--topology", default="config/topology.json", help="Path to topology JSON file.")
    parser.add_argument("--output", default="generated", help="Output directory.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing generated config files.")
    args = parser.parse_args()

    topology_path = Path(args.topology)
    output_dir = Path(args.output)
    topology = load_topology(topology_path)

    output_dir.mkdir(parents=True, exist_ok=True)
    site_a_dir = output_dir / "site-a"
    site_b_dir = output_dir / "site-b"
    site_a_dir.mkdir(parents=True, exist_ok=True)
    site_b_dir.mkdir(parents=True, exist_ok=True)

    target_files = [site_a_dir / "wg0.conf", site_b_dir / "wg0.conf", output_dir / "static-routes.txt"]
    if not args.force:
        for file_path in target_files:
            if file_path.exists():
                raise FileExistsError(f"Refusing to overwrite {file_path}; use --force to replace it.")

    keys_a = generate_wireguard_keys()
    keys_b = generate_wireguard_keys()

    (site_a_dir / "wg0.conf").write_text(render_site_a(topology, keys_a, keys_b), encoding="utf-8")
    (site_b_dir / "wg0.conf").write_text(render_site_b(topology, keys_a, keys_b), encoding="utf-8")
    (output_dir / "static-routes.txt").write_text(render_routes(topology), encoding="utf-8")

    print("Generated WireGuard configuration files:")
    for file_path in target_files:
        print(f"- {file_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
