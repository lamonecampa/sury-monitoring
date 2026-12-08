from datetime import datetime, timezone
import os
from typing import Any

import httpx
from fastapi import FastAPI, HTTPException, Query

PROMETHEUS_URL = os.getenv("PROMETHEUS_URL", "http://prometheus:9090").rstrip("/")
APP_VERSION = "0.1.1"
app = FastAPI(title="Sury Monitoring API", version=APP_VERSION)

async def prom_query(query: str) -> list[dict[str, Any]]:
    try:
        async with httpx.AsyncClient(timeout=6.0) as client:
            response = await client.get(f"{PROMETHEUS_URL}/api/v1/query", params={"query": query})
            response.raise_for_status()
            payload = response.json()
        if payload.get("status") != "success":
            raise ValueError("Prometheus returned a non-success response")
        return payload["data"]["result"]
    except (httpx.HTTPError, ValueError, KeyError) as exc:
        raise HTTPException(status_code=503, detail=f"Prometheus unavailable: {exc}") from exc

def numeric_value(rows: list[dict[str, Any]]) -> float | None:
    values = []
    for row in rows:
        try:
            values.append(float(row["value"][1]))
        except (KeyError, TypeError, ValueError, IndexError):
            continue
    return round(sum(values) / len(values), 1) if values else None

@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "sury-monitoring-api", "version": APP_VERSION, "time": datetime.now(timezone.utc).isoformat()}

@app.get("/api/v1/overview")
async def overview():
    queries = {
        "up": "sum(up)",
        "targets": "count(up)",
        "cpu": '100 - (avg(rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)',
        "memory": "(1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)) * 100",
        "disk": '(1 - (node_filesystem_avail_bytes{mountpoint="/",fstype!="rootfs"} / node_filesystem_size_bytes{mountpoint="/",fstype!="rootfs"})) * 100',
    }
    results = {name: await prom_query(query) for name, query in queries.items()}
    up_rows, target_rows = results["up"], results["targets"]
    up_count = int(float(up_rows[0]["value"][1])) if up_rows else 0
    target_count = int(float(target_rows[0]["value"][1])) if target_rows else 0
    return {"status": "online" if up_count > 0 else "degraded", "targets_up": up_count, "targets_total": target_count, "cpu_percent": numeric_value(results["cpu"]), "memory_percent": numeric_value(results["memory"]), "disk_percent": numeric_value(results["disk"]), "updated_at": datetime.now(timezone.utc).isoformat()}

@app.get("/api/v1/targets")
async def targets():
    rows = await prom_query("up")
    return [{"job": r.get("metric", {}).get("job", "unknown"), "instance": r.get("metric", {}).get("instance", "unknown"), "up": int(float(r["value"][1]))} for r in rows]

@app.get("/api/v1/website-probes")
async def website_probes():
    rows = await prom_query("probe_success")
    return [{"target": r.get("metric", {}).get("instance", "unknown"), "up": int(float(r["value"][1]))} for r in rows]

@app.get("/api/v1/query")
async def query_metrics(expr: str = Query(min_length=1, max_length=500)):
    return await prom_query(expr)
