#!/usr/bin/env bash
# Apply NAT for environments where static routes cannot be configured on LAN routers.
# Author: HAMAILI Ahmed-Imad

set -euo pipefail

LAN_INTERFACE="${LAN_INTERFACE:-eth0}"
WG_INTERFACE="${WG_INTERFACE:-wg0}"

if [[ "${EUID}" -ne 0 ]]; then
  echo "Run this script as root."
  exit 1
fi

iptables -t nat -A POSTROUTING -o "${LAN_INTERFACE}" -j MASQUERADE || true
iptables -A FORWARD -i "${WG_INTERFACE}" -o "${LAN_INTERFACE}" -j ACCEPT || true
iptables -A FORWARD -i "${LAN_INTERFACE}" -o "${WG_INTERFACE}" -m state --state RELATED,ESTABLISHED -j ACCEPT || true

if command -v netfilter-persistent >/dev/null 2>&1; then
  netfilter-persistent save
fi

echo "NAT fallback is enabled on ${LAN_INTERFACE}. Prefer static LAN routes when possible."
