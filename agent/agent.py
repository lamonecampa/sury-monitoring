#!/usr/bin/env python3
"""Sury Monitoring LAN agent. Runs on an always-on machine inside the monitored network."""
import base64
import json
import os
import socket
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

INTERVAL = max(60, int(os.getenv("POLL_INTERVAL_SECONDS", "60")))
REPOSITORY = os.getenv("GITHUB_REPOSITORY", "")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
GITHUB_API = "https://api.github.com"
TIMEOUT = 8


def request_json(url, headers=None, data=None, method=None, timeout=TIMEOUT):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        raw = response.read()
        return json.loads(raw.decode("utf-8")) if raw else {}


def probe_website(url):
    started = time.monotonic()
    display_target = urllib.parse.urlsplit(url).hostname or "website"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "SuryMonitoring/0.2"})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as response:
            return {"target": display_target, "up": response.status < 500, "status_code": response.status,
                    "latency_ms": round((time.monotonic() - started) * 1000, 1), "error": None}
    except Exception as exc:
        return {"target": display_target, "up": False, "status_code": None,
                "latency_ms": round((time.monotonic() - started) * 1000, 1), "error": type(exc).__name__}


def probe_tcp(spec):
    # Format: friendly-label=host:port. The raw private address is never published.
    label, separator, endpoint = spec.partition("=")
    if not separator:
        label, endpoint = "TCP service", spec
    host, _, port = endpoint.rpartition(":")
    started = time.monotonic()
    try:
        with socket.create_connection((host, int(port)), timeout=TIMEOUT):
            return {"target": label, "up": True, "latency_ms": round((time.monotonic() - started) * 1000, 1), "error": None}
    except Exception as exc:
        return {"target": label, "up": False, "latency_ms": round((time.monotonic() - started) * 1000, 1), "error": type(exc).__name__}


def proxmox_snapshot():
    base = os.getenv("PROXMOX_URL", "").rstrip("/")
    token = os.getenv("PROXMOX_API_TOKEN", "")
    if not base or not token:
        return {"configured": False, "up": None, "nodes": [], "error": "Not configured"}
    try:
        headers = {"Authorization": "PVEAPIToken=" + token}
        data = request_json(base + "/api2/json/nodes", headers=headers)
        nodes = data.get("data", [])
        node_status = []
        for node in nodes:
            name = node.get("node", "")
            try:
                status = request_json(base + "/api2/json/nodes/" + urllib.parse.quote(name) + "/status", headers=headers).get("data", {})
                memory = status.get("memory") or {}
                node_status.append({"name": name, "status": status.get("status", "unknown"),
                                    "cpu": round(float(status.get("cpu", 0)) * 100, 1),
                                    "memory_used": memory.get("used"), "memory_total": memory.get("total"),
                                    "uptime_seconds": status.get("uptime")})
            except Exception as exc:
                node_status.append({"name": name, "status": "error", "error": type(exc).__name__})
        return {"configured": True, "up": True, "nodes": node_status, "error": None}
    except Exception as exc:
        return {"configured": True, "up": False, "nodes": [], "error": type(exc).__name__}


def mikrotik_snapshot():
    base = os.getenv("MIKROTIK_URL", "").rstrip("/")
    username = os.getenv("MIKROTIK_USERNAME", "")
    password = os.getenv("MIKROTIK_PASSWORD", "")
    if not base or not username:
        return {"configured": False, "up": None, "resource": None, "error": "Not configured"}
    try:
        encoded = base64.b64encode((username + ":" + password).encode()).decode()
        headers = {"Authorization": "Basic " + encoded, "Accept": "application/json"}
        resource = request_json(base + "/rest/system/resource", headers=headers)
        return {"configured": True, "up": True, "resource": {
            "board_name": resource.get("board-name"), "version": resource.get("version"),
            "cpu_load": resource.get("cpu-load"), "free_memory": resource.get("free-memory"),
            "total_memory": resource.get("total-memory"), "uptime": resource.get("uptime")}, "error": None}
    except Exception as exc:
        return {"configured": True, "up": False, "resource": None, "error": type(exc).__name__}


def collect():
    websites = [x.strip() for x in os.getenv("WEBSITE_URLS", "").split(",") if x.strip()]
    tcp_targets = [x.strip() for x in os.getenv("TCP_TARGETS", "").split(",") if x.strip()]
    website_results = [probe_website(url) for url in websites]
    tcp_results = [probe_tcp(target) for target in tcp_targets]
    proxmox = proxmox_snapshot()
    mikrotik = mikrotik_snapshot()
    # Optional SNMP adapter informed by the community RouterOS metric template.
    try:
        from collectors.mikrotik_snmp import collect_sync
        mikrotik_snmp = collect_sync()
    except Exception as exc:
        mikrotik_snmp = {"configured": bool(os.getenv("MIKROTIK_SNMP_HOST")),
                         "up": False if os.getenv("MIKROTIK_SNMP_HOST") else None,
                         "interfaces": [], "error": type(exc).__name__}
    checks = website_results + tcp_results
    devices = [x for x in (proxmox, mikrotik, mikrotik_snmp) if x.get("configured")]
    up = sum(1 for x in checks if x["up"]) + sum(1 for x in devices if x.get("up"))
    total = len(checks) + len(devices)
    return {"schema_version": 2, "updated_at": datetime.now(timezone.utc).isoformat(),
            "agent": {"status": "online", "interval_seconds": INTERVAL},
            "summary": {"checks_up": up, "checks_total": total,
                        "status": "online" if total == up else ("degraded" if up else "offline")},
            "proxmox": proxmox, "mikrotik": mikrotik, "mikrotik_snmp": mikrotik_snmp,
            "websites": website_results, "tcp_checks": tcp_results}


def publish(snapshot):
    if not REPOSITORY or not GITHUB_TOKEN:
        raise RuntimeError("Set GITHUB_REPOSITORY and GITHUB_TOKEN")
    body = json.dumps({"event_type": "sury-monitoring-snapshot", "client_payload": {"snapshot": snapshot}}).encode()
    headers = {"Accept": "application/vnd.github+json", "Authorization": "Bearer " + GITHUB_TOKEN,
               "X-GitHub-Api-Version": "2022-11-28", "Content-Type": "application/json",
               "User-Agent": "SuryMonitoring-Agent"}
    request_json(GITHUB_API + "/repos/" + REPOSITORY + "/dispatches", headers=headers, data=body, method="POST")


def main():
    print("Sury Monitoring agent started; interval =", INTERVAL, "seconds", flush=True)
    while True:
        started = time.monotonic()
        try:
            snapshot = collect()
            publish(snapshot)
            print(snapshot["updated_at"], snapshot["summary"], flush=True)
        except Exception as exc:
            print("Collection/publish error:", type(exc).__name__, flush=True)
        time.sleep(max(1, INTERVAL - (time.monotonic() - started)))


if __name__ == "__main__":
    main()
