# Sury Monitoring

Self-hosted infrastructure monitoring for Proxmox, servers, MikroTik, network devices, and websites.

MVP v0.1 includes React + TypeScript, FastAPI, Prometheus, Node Exporter, Blackbox Exporter, PostgreSQL/Redis foundations, and optional Cloudflare Tunnel.

This is an initial MVP, not yet a complete Zabbix replacement. Proxmox API, MikroTik SNMP, authentication/RBAC, alert routing, and persistent inventory are planned next.

## Quick start
1. Copy .env.example to .env.
2. Set a strong POSTGRES_PASSWORD.
3. Run docker compose up -d --build.
4. Open http://127.0.0.1:8080 on the VM.

## Proxmox
Deploy on a dedicated Debian 12 or Ubuntu 24.04 VM, not directly on the Proxmox host. Suggested starting point: 2 vCPU, 4 GB RAM, 40 GB disk.

## Cloudflare
Route your Cloudflare Tunnel hostname to http://frontend:80 and apply Cloudflare Access with MFA. Never expose Prometheus, PostgreSQL, Redis, or exporters publicly.

## Limitations
Node Exporter currently observes the Docker VM host, not the Proxmox hypervisor automatically. Production authentication is not included yet.