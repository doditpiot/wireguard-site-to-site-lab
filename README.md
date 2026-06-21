# WireGuard Site-to-Site VPN

**Author:** HAMAILI Ahmed-Imad

This repository documents and automates a routed WireGuard site-to-site VPN between two private networks. The setup is built around a small Raspberry Pi gateway on the first site and an edge gateway on the second site. The goal is to let devices from both LANs communicate through an encrypted tunnel without exposing the internal services directly to the Internet.

The project focuses on the parts that matter in a real network installation: key generation, peer configuration, routing, packet forwarding, firewall rules, operational checks and troubleshooting.

![WireGuard site-to-site architecture](docs/figures/site-to-site-architecture.png)

## Network scenario

| Component | Addressing | Role |
| --- | --- | --- |
| Site A LAN | `192.168.10.0/24` | Local network behind the Raspberry Pi gateway |
| Site A gateway | `10.77.0.1/30` on `wg0` | WireGuard peer, router between Site A LAN and the VPN tunnel |
| Site B gateway | `10.77.0.2/30` on `wg0` | Public WireGuard endpoint and router for Site B LAN |
| Site B LAN | `192.168.20.0/24` | Remote network reachable through the tunnel |
| VPN transport | `10.77.0.0/30` | Point-to-point WireGuard tunnel network |
| WireGuard port | `51820/UDP` | Public UDP port used by the reachable peer |

The default topology can be changed in:

```text
config/topology.json
```

## What this repository contains

```text
config/topology.json             # Site addresses, LAN ranges and WireGuard parameters
generated/site-a/wg0.conf        # Generated WireGuard config for the Raspberry Pi gateway
generated/site-b/wg0.conf        # Generated WireGuard config for the remote gateway
docs/figures/                    # Architecture and packet-flow diagrams
docs/notes/                      # Routing and security notes
scripts/linux/                   # Gateway installation, routing, firewall and status scripts
scripts/windows/                 # Helper scripts for generating and validating configs
tools/generate_configs.py        # WireGuard config generator
tools/validate_project.py        # Repository and config validator
```

## How the tunnel works

WireGuard uses public-key authentication. Each gateway owns a private key and only shares its public key with the other peer. The tunnel is not based on usernames or passwords.

The important routing field is `AllowedIPs`:

- On Site A, `AllowedIPs` contains the Site B tunnel address and the Site B LAN subnet.
- On Site B, `AllowedIPs` contains the Site A tunnel address and the Site A LAN subnet.

That is what turns the tunnel into a site-to-site link rather than a simple client VPN.

![Packet flow](docs/figures/packet-flow.png)

## Generate the WireGuard configs

From the project root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python tools/generate_configs.py --topology config/topology.json --output generated --force
python tools/validate_project.py
```

On Windows:

```bat
scripts\windows\generate-configs.bat
scripts\windows\validate.bat
```

The generator writes:

```text
generated/site-a/wg0.conf
generated/site-b/wg0.conf
generated/static-routes.txt
```

The generated private keys are useful for the local installation. Do not publish production private keys.

## Install Site A gateway

Site A is intended for a Raspberry Pi or any Debian-based gateway connected to the local LAN.

```bash
sudo scripts/linux/install_wireguard.sh
sudo cp generated/site-a/wg0.conf /etc/wireguard/wg0.conf
sudo chmod 600 /etc/wireguard/wg0.conf
sudo LAN_INTERFACE=eth0 scripts/linux/apply_gateway_settings.sh
sudo scripts/linux/start_tunnel.sh
```

If the Site A LAN router can be configured, add a static route:

```text
Destination: 192.168.20.0/24
Next hop:    LAN IP of the Site A WireGuard gateway
```

If the LAN router cannot be modified, use the NAT fallback:

```bash
sudo LAN_INTERFACE=eth0 scripts/linux/apply_nat_fallback.sh
```

Static routes are cleaner because they keep original source IP addresses visible across the tunnel. NAT is a practical fallback when the router is locked down.

## Install Site B gateway

Site B is the reachable peer. It should accept UDP traffic on port `51820`.

```bash
sudo scripts/linux/install_wireguard.sh
sudo cp generated/site-b/wg0.conf /etc/wireguard/wg0.conf
sudo chmod 600 /etc/wireguard/wg0.conf
sudo LAN_INTERFACE=eth0 scripts/linux/apply_gateway_settings.sh
sudo scripts/linux/start_tunnel.sh
```

The firewall must allow:

```text
UDP 51820 inbound
Forwarding between wg0 and the LAN interface
```

On the Site B LAN router, add a static route:

```text
Destination: 192.168.10.0/24
Next hop:    LAN IP of the Site B WireGuard gateway
```

## Verify the tunnel

Run this on both gateways:

```bash
scripts/linux/show_status.sh
```

The most useful command is:

```bash
wg show
```

A healthy peer shows a recent handshake and increasing transfer counters.

![WireGuard handshake](docs/figures/wireguard-handshake.png)

Basic tests from Site A:

```bash
ping 10.77.0.2
ping 192.168.20.10
```

Basic tests from Site B:

```bash
ping 10.77.0.1
ping 192.168.10.10
```

Route checks:

```bash
ip route
traceroute 192.168.20.10
```

Firewall counters:

```bash
iptables -L FORWARD -v -n
iptables -t nat -L POSTROUTING -v -n
```

## Troubleshooting table

| Symptom | What to check |
| --- | --- |
| No handshake | Endpoint DNS/IP, UDP port, firewall, public keys |
| Handshake OK but no LAN ping | `AllowedIPs`, Linux forwarding, LAN static routes |
| One direction works only | Return route missing on one LAN router |
| LAN hosts see only the gateway IP | NAT fallback is enabled instead of pure routing |
| Tunnel works after restart only manually | `systemctl enable wg-quick@wg0` |
| Transfer counter increases only one way | Remote firewall or return route issue |

## Why a Raspberry Pi gateway is useful here

A Raspberry Pi is enough for a small site-to-site VPN gateway. It has low power usage, runs Debian-based systems well, and can stay connected next to the ISP router. In this setup it acts as a small network appliance: it owns the WireGuard tunnel, forwards traffic, and keeps the local devices unchanged.

For larger traffic volumes, a small x86 mini PC or a dedicated router can replace it without changing the WireGuard design.

## Repository checks

![Local validation run](docs/screenshots/validation-run.png)

Before committing changes:

```bash
python tools/generate_configs.py --topology config/topology.json --output generated --force
python tools/validate_project.py
bash -n scripts/linux/*.sh
```

## Suggested GitHub description

```text
WireGuard site-to-site VPN setup with Raspberry Pi and edge gateways, routed LAN-to-LAN connectivity, firewall rules, config generation and operational checks.
```
