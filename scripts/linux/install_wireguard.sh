#!/usr/bin/env bash
# Install WireGuard on a Debian or Raspberry Pi OS gateway.
# Author: HAMAILI Ahmed-Imad

set -euo pipefail

if [[ "${EUID}" -ne 0 ]]; then
  echo "Run this script as root."
  exit 1
fi

apt-get update
apt-get install -y wireguard wireguard-tools iproute2 iptables-persistent resolvconf

systemctl enable wg-quick@wg0 || true

echo "WireGuard packages are installed. Copy wg0.conf to /etc/wireguard/wg0.conf before starting the tunnel."
