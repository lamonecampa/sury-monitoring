# Installation on Proxmox

1. Create a dedicated Debian 12 or Ubuntu 24.04 VM (suggested starting point: 2 vCPU, 4 GB RAM, 40 GB disk).
2. Install Docker Engine and the Compose plugin.
3. Clone this repository and copy .env.example to .env.
4. Set a strong unique database password.
5. Run docker compose up -d --build.
6. Verify docker compose ps and curl http://127.0.0.1:8080/api/health.
7. Configure Cloudflare Tunnel and Access; set TUNNEL_TOKEN, then run docker compose --profile cloudflare up -d cloudflared.

Do not expose internal data services directly to the internet.
