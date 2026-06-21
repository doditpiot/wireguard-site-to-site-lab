#!/usr/bin/env bash
# Print useful status commands for the VPN gateway.
# Author: HAMAILI Ahmed-Imad

set -euo pipefail

echo "== WireGuard =="
wg show || true

echo "\n== Interfaces =="
ip -brief address

echo "\n== Routes =="
ip route

echo "\n== Forwarding =="
sysctl net.ipv4.ip_forward

echo "\n== Firewall counters =="
iptables -L FORWARD -v -n || true
