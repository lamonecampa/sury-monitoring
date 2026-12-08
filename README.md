# Sury Monitoring

Self-hosted monitoring dashboard for servers, Proxmox VE, MikroTik, network devices, and websites.

## MVP v0.1.1
- React + TypeScript dashboard and FastAPI backend
- Prometheus, Node Exporter, and Blackbox Exporter
- PostgreSQL and Redis service foundations
- Optional Cloudflare Tunnel profile
- API endpoints: health, overview, targets, website probes, read-only Prometheus instant query

This is an evolving MVP, not a complete Zabbix replacement. Proxmox API metrics, MikroTik SNMPv3, persistent inventory, login/RBAC, alert routing, and incident management are subsequent milestones.

## Deploy on Proxmox
Create a dedicated Debian 12 or Ubuntu 24.04 VM (starting point: 2 vCPU, 4 GB RAM, 40 GB disk). Do not install the stack directly on the Proxmox hypervisor.

Install Docker Engine and the Compose plugin. Then run:

```bash
git clone https://github.com/lamonecampa/sury-monitoring.git
cd sury-monitoring
cp .env.example .env
```

Set a long random POSTGRES_PASSWORD in .env. Validate and start:

```bash
docker compose config
docker compose up -d --build
docker compose ps
curl http://127.0.0.1:8080/api/health
```

The default web port is bound to loopback for safety. Use Cloudflare Tunnel for remote access, or deliberately configure a restricted LAN binding and firewall rule.

## Cloudflare Tunnel
Set TUNNEL_TOKEN in .env. In Cloudflare Zero Trust configure the public hostname service as http://frontend:80 and enforce Cloudflare Access with MFA. Start:

```bash
docker compose --profile cloudflare up -d cloudflared
```

Do not publish Prometheus, PostgreSQL, Redis, exporters, or the backend directly to the internet. Cloudflare Access is an outer access layer; application login/RBAC remains future work.

## Website checks
Edit monitoring/prometheus/prometheus.yml and replace https://example.com with endpoints you own or are authorized to monitor. Apply with docker compose restart prometheus.

## Current limitations
- Node Exporter observes the dedicated monitoring VM, not the Proxmox hypervisor host.
- Proxmox API and MikroTik SNMP exporters are not implemented yet.
- PostgreSQL/Redis are provisioned but inventory persistence is not wired into the API.
- Application login, RBAC, and production authorization are not implemented.
- Docker build and live deployment must be validated on the target VM.