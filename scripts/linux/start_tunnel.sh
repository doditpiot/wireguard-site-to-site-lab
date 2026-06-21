#!/usr/bin/env bash
# Start the WireGuard tunnel and show a short status summary.
# Author: HAMAILI Ahmed-Imad

set -euo pipefail

if [[ "${EUID}" -ne 0 ]]; then
  echo "Run this script as root."
  exit 1
fi

wg-quick up wg0 || systemctl start wg-quick@wg0
wg show wg0
ip route
