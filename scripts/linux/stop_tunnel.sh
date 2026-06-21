#!/usr/bin/env bash
# Stop the WireGuard tunnel.
# Author: HAMAILI Ahmed-Imad

set -euo pipefail

if [[ "${EUID}" -ne 0 ]]; then
  echo "Run this script as root."
  exit 1
fi

wg-quick down wg0 || systemctl stop wg-quick@wg0
