# Installation on Proxmox

## 1. Create a dedicated VM
- OS: Debian 12 or Ubuntu 24.04
- Starting point: 2 vCPU, 4 GB RAM, 40 GB disk
- Use a static IP or DHCP reservation
- Ensure the management network can reach monitored devices

Do not install this stack directly on the Proxmox host.

## 2. Install Docker
Install Docker Engine and the Docker Compose plugin using the official Docker instructions for the guest OS. Confirm docker --version and docker compose version.

## 3. Clone and configure
```bash
git clone https://github.com/lamonecampa/sury-monitoring.git
cd sury-monitoring
cp .env.example .env
```
Edit .env and replace POSTGRES_PASSWORD with a long random secret. Never commit .env.

## 4. Validate and start
```bash
docker compose config
docker compose up -d --build
docker compose ps
curl http://127.0.0.1:8080/api/health
```

The web port is loopback-only by default. Use Cloudflare Tunnel or deliberately configure restricted LAN exposure and firewall rules.

## 5. Cloudflare Tunnel
Create a tunnel in Cloudflare Zero Trust. Configure the public hostname service as http://frontend:80, enforce Cloudflare Access with MFA, set TUNNEL_TOKEN in .env, then run:

```bash
docker compose --profile cloudflare up -d cloudflared
```

Only the frontend should be routed through the tunnel. Keep Prometheus, PostgreSQL, Redis, exporters, and backend private.

## 6. Website checks
Edit monitoring/prometheus/prometheus.yml and replace https://example.com with authorized endpoints, then run docker compose restart prometheus.

## 7. Troubleshooting
- Logs: docker compose logs -f backend prometheus frontend
- Container state: docker compose ps
- API health: curl http://127.0.0.1:8080/api/health
- Prometheus targets: access its /targets page only through a secure local port-forward.

This MVP is not production-complete until authentication/RBAC, Proxmox API integration, MikroTik SNMPv3, backups, and deployment validation are finished.