#!/usr/bin/env bash
# Test the WireGuard peer and a remote LAN host.
# Author: HAMAILI Ahmed-Imad

set -euo pipefail

REMOTE_WG_IP="${REMOTE_WG_IP:-10.77.0.2}"
REMOTE_LAN_HOST="${REMOTE_LAN_HOST:-192.168.20.10}"

ping -c 3 "${REMOTE_WG_IP}"
ping -c 3 "${REMOTE_LAN_HOST}"

echo "Connectivity checks completed."
