#!/usr/bin/env bash
# Enable IPv4 routing and apply basic forwarding rules for a WireGuard gateway.
# Author: HAMAILI Ahmed-Imad

set -euo pipefail

LAN_INTERFACE="${LAN_INTERFACE:-eth0}"
WG_INTERFACE="${WG_INTERFACE:-wg0}"

if [[ "${EUID}" -ne 0 ]]; then
  echo "Run this script as root."
  exit 1
fi

cat >/etc/sysctl.d/99-wireguard-site-to-site.conf <<EOF
net.ipv4.ip_forward=1
EOF
sysctl --system

# Accept routed traffic between the LAN and WireGuard interfaces.
iptables -A FORWARD -i "${LAN_INTERFACE}" -o "${WG_INTERFACE}" -j ACCEPT || true
iptables -A FORWARD -i "${WG_INTERFACE}" -o "${LAN_INTERFACE}" -j ACCEPT || true

# Save rules when iptables-persistent is available.
if command -v netfilter-persistent >/dev/null 2>&1; then
  netfilter-persistent save
fi

echo "Gateway forwarding is enabled between ${LAN_INTERFACE} and ${WG_INTERFACE}."
