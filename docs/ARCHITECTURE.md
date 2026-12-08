# Architecture

Browser -> Cloudflare Access/Tunnel -> frontend Nginx -> FastAPI -> Prometheus HTTP API.

Prometheus scrapes itself, Node Exporter, and Blackbox Exporter. PostgreSQL is reserved for device inventory, users, alert events, and configuration. Redis is reserved for caching and background jobs.

## Security boundaries
- Only the frontend hostname is routed through Cloudflare Tunnel.
- Prometheus, PostgreSQL, Redis, and exporters remain on the private Docker network.
- Apply Cloudflare Access with MFA.
- Use a dedicated least-privilege Proxmox API token for future integration.
- Prefer SNMPv3 authPriv for network devices.
