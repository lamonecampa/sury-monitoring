# Sury Monitoring: GitHub-centric architecture (B)

## Runtime model

- **GitHub repository**: source of truth for code, configuration examples, and change history.
- **GitHub Pages**: static React dashboard. No application server, Docker, FastAPI, PostgreSQL, or Redis.
- **LAN agent**: a small Python process on an always-on machine inside the monitored network. It polls private devices every 60 seconds.
- **GitHub Actions**: receives a repository_dispatch event from the agent, builds the static dashboard, attaches the latest JSON snapshot, and deploys it to GitHub Pages.
- **Cloudflare**: optional custom DNS/proxy and Cloudflare Access in front of the Pages hostname, subject to DNS and Access configuration.

## Data flow

`Proxmox + MikroTik + websites + TCP endpoints` -> `LAN agent (60s)` -> `GitHub repository_dispatch` -> `GitHub Actions` -> `GitHub Pages /data/status.json` -> `browser dashboard`.

## Important constraints

1. A GitHub-hosted runner cannot directly reach RFC1918/private LAN addresses. The LAN agent is mandatory for private Proxmox and MikroTik checks.
2. The agent must run continuously on an always-on device. This is not a monitoring application server, but it is still a process on a device inside the network.
3. A one-minute collection interval is configured. GitHub Actions queue time and Pages deployment are variable, so the dashboard update is **best effort**, not a hard real-time one-minute SLA.
4. Each snapshot is delivered through GitHub Actions and a Pages deployment. This is suitable for an MVP, not high-frequency telemetry or long-term time-series storage.
5. The agent needs a fine-grained GitHub token with repository Contents: read/write permission to send repository_dispatch. Store it only in the agent host's local environment file. Never commit it.
6. Use a dedicated least-privilege Proxmox API token and a dedicated MikroTik account. Enable RouterOS REST over HTTPS only, restrict source IPs, and do not expose management APIs to the public internet.
7. GitHub Pages is static hosting. Do not put credentials, private configuration, or sensitive inventory in the published JSON snapshot.

## Initial supported checks

- Proxmox: node list and node status via API token.
- MikroTik: RouterOS REST system resource.
- Websites: HTTP/HTTPS response and latency.
- TCP: connection availability and latency.

SNMP interface counters, Proxmox VM/container inventory, alert routing, authentication/RBAC, and historical charts are later milestones.
