# Installation

Sury Monitoring is hosted on GitHub Pages. It is not installed on Proxmox and does not require Docker or an application server.

## 1. Enable GitHub Pages

In the repository, open **Settings → Pages → Build and deployment** and select **GitHub Actions** as the source. Merge the GitHub Pages workflow to `main`; the first deployment runs after the merge.

## 2. Install the LAN agent

Choose an always-on Linux or Windows host that can reach Proxmox and MikroTik management IPs. Follow [AGENT-SETUP.md](AGENT-SETUP.md). The agent polls every 60 seconds and sends snapshots to GitHub.

## 3. Configure Cloudflare (optional)

Use a custom hostname for GitHub Pages and configure Cloudflare DNS/proxy as supported by the Pages custom-domain setup. Cloudflare Access can be placed in front of the dashboard only after validating the custom-domain and Access routing configuration. Do not expose Proxmox or MikroTik management APIs publicly.

## 4. Validate

- Confirm the `Deploy Sury Monitoring` workflow succeeds in the Actions tab.
- Confirm the GitHub Pages URL loads the dashboard.
- Start the LAN agent and verify each repository_dispatch triggers a deployment.
- Confirm the snapshot timestamp updates on the dashboard.

## Operational limitation

The LAN agent has a 60-second polling interval, but GitHub Actions scheduling, queueing, and Pages deployment add variable delay. This is not a hard real-time one-minute SLA.
