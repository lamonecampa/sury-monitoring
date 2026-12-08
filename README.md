# Sury Monitoring

**GitHub-centric infrastructure monitoring dashboard** for Proxmox VE, MikroTik, network endpoints, and websites.

## Architecture B

- React + TypeScript dashboard hosted on GitHub Pages.
- A lightweight Python LAN agent collects data from private network devices every **60 seconds**.
- The agent sends snapshots to GitHub using `repository_dispatch`.
- GitHub Actions builds and deploys the latest snapshot to GitHub Pages.
- Optional Cloudflare DNS/proxy and Cloudflare Access can protect a custom dashboard hostname.

**No Docker, FastAPI, PostgreSQL, Redis, or dedicated application server is required.** An always-on machine inside the monitored LAN is still required to run the agent. GitHub-hosted runners cannot directly reach private LAN addresses.

## MVP capabilities

- Proxmox node status and basic resource metrics via API token.
- MikroTik system resource via RouterOS REST API over HTTPS.
- Optional SNMPv3 interface discovery, status, byte counters, uptime and model-dependent temperature OIDs.
- HTTP/HTTPS website availability and response latency.
- TCP port availability and latency.
- Dashboard snapshot refresh after GitHub Actions deployment.

## Quick start

1. Enable GitHub Pages for this repository: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
2. Optionally install `agent/requirements-snmp.txt` and configure MikroTik SNMPv3 in the local agent environment.
3. Run the LAN agent on an always-on host that can reach Proxmox and MikroTik. Follow [Agent setup](docs/AGENT-SETUP.md).
4. Configure private credentials in the agent host's local `.env`, based on [agent/.env.example](agent/.env.example).
5. Review [GitHub architecture](docs/ARCHITECTURE-GITHUB.md).
6. Push to `main` to deploy the dashboard. The agent will trigger subsequent deployments with its 60-second snapshots.

## Important timing limitation

The agent polls every 60 seconds. GitHub Actions queue time and GitHub Pages deployment time are variable, so the dashboard is **best effort** and is not a hard real-time one-minute SLA. This GitHub-based MVP is not intended for high-frequency telemetry or long-term time-series storage.

## Security

- Never commit real tokens, passwords, or private keys.
- Use a fine-grained GitHub token restricted to this repository for the agent's dispatch operation.
- Use read-only, least-privilege Proxmox and MikroTik accounts.
- Keep Proxmox and RouterOS management APIs private; do not expose them to the public internet.
- Treat published status JSON as public data unless the Pages site is protected by a correctly configured access layer.
- Do not put secrets or sensitive device inventory into the dashboard snapshot.

## Roadmap

1. Validate the 60-second agent-to-Pages data path.
2. Add Proxmox VM/LXC inventory and resource metrics.
3. Add SNMP counter-delta throughput calculation and traffic history.
4. Add alert rules and notifications.
5. Add history storage and authentication only if the GitHub Pages model remains suitable.

See [Zabbix community template mapping](templates/zabbix-community/README.md), [Agent setup](docs/AGENT-SETUP.md) and [Architecture](docs/ARCHITECTURE-GITHUB.md).
