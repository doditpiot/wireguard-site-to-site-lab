# Security notes

Author: HAMAILI Ahmed-Imad

WireGuard keeps its configuration small, but the gateway still needs careful operational rules.

## Key handling

- Private keys stay on the gateway that uses them.
- Public keys can be shared with the remote peer.
- Generated keys are ignored by Git through `.gitignore`.
- A new key pair can be generated and rolled by updating the peer public key on the opposite side.

## Firewall policy

The minimum firewall policy is:

- Allow UDP `51820` on the public-facing side of the reachable peer.
- Allow forwarding between `wg0` and the LAN interface.
- Restrict administrative SSH to trusted source IPs when possible.
- Keep packet forwarding explicit instead of relying on broad ACCEPT policies.

## Operational checks

A healthy tunnel shows a recent handshake in `wg show`. If the handshake is missing, check endpoint reachability, UDP forwarding, peer public keys and clock synchronization.
