# Routing plan

Author: HAMAILI Ahmed-Imad

This project uses a routed site-to-site design. The VPN does not only connect two individual hosts; it connects two private LANs through two WireGuard gateways.

## Addressing

| Segment | CIDR | Role |
| --- | --- | --- |
| Site A LAN | `192.168.10.0/24` | Local devices behind the Raspberry Pi gateway |
| Site B LAN | `192.168.20.0/24` | Remote devices behind the edge gateway |
| WireGuard tunnel | `10.77.0.0/30` | Point-to-point VPN transport network |
| Site A tunnel address | `10.77.0.1/30` | WireGuard interface on Site A |
| Site B tunnel address | `10.77.0.2/30` | WireGuard interface on Site B |

## Clean routing approach

The clean design is to add static routes on the LAN routers:

- On the Site A router: route `192.168.20.0/24` through the Site A WireGuard gateway.
- On the Site B router: route `192.168.10.0/24` through the Site B WireGuard gateway.

This keeps original source addresses visible across the tunnel, which is useful for logs, access control and troubleshooting.

## NAT fallback

When the LAN router cannot be modified, the gateway can masquerade traffic on its LAN side. This is easier to deploy, but the remote LAN will see traffic as coming from the gateway instead of the original client.

The NAT fallback is implemented in:

```bash
scripts/linux/apply_nat_fallback.sh
```

## Troubleshooting commands

```bash
wg show
ip -brief address
ip route
sysctl net.ipv4.ip_forward
iptables -L FORWARD -v -n
ping 10.77.0.2
ping 192.168.20.10
```
