from datetime import datetime, timezone
import os
import httpx
from fastapi import FastAPI, HTTPException

PROMETHEUS_URL = os.getenv('PROMETHEUS_URL', 'http://prometheus:9090')
app = FastAPI(title='Sury Monitoring API', version='0.1.0')

async def prom_query(query: str):
    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            response = await client.get(f'{PROMETHEUS_URL}/api/v1/query', params={'query': query})
            response.raise_for_status()
            data = response.json()
            if data.get('status') != 'success':
                raise ValueError('Prometheus query failed')
            return data['data']['result']
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f'Prometheus unavailable: {exc}')

@app.get('/api/health')
async def health():
    return {'status': 'ok', 'service': 'sury-monitoring-api', 'time': datetime.now(timezone.utc).isoformat()}

@app.get('/api/v1/overview')
async def overview():
    queries = {'up': 'sum(up)', 'targets': 'count(up)', 'cpu': '100 - (avg by(instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)', 'memory': '(1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)) * 100', 'disk': '(1 - (node_filesystem_avail_bytes{mountpoint="/",fstype!="rootfs"} / node_filesystem_size_bytes{mountpoint="/",fstype!="rootfs"})) * 100'}
    results = {}
    for key, query in queries.items():
        try:
            results[key] = await prom_query(query)
        except HTTPException:
            if key in ('up', 'targets'):
                raise
            results[key] = []
    def scalar(key):
        rows = results.get(key, [])
        if key in ('up', 'targets'):
            return int(float(rows[0]['value'][1])) if rows else 0
        values = [float(row['value'][1]) for row in rows if row.get('value')]
        return round(sum(values) / len(values), 1) if values else None
    return {'status': 'online' if scalar('up') > 0 else 'degraded', 'targets_up': scalar('up'), 'targets_total': scalar('targets'), 'cpu_percent': scalar('cpu'), 'memory_percent': scalar('memory'), 'disk_percent': scalar('disk'), 'updated_at': datetime.now(timezone.utc).isoformat()}

@app.get('/api/v1/targets')
async def targets():
    rows = await prom_query('up')
    return [{'job': r['metric'].get('job', 'unknown'), 'instance': r['metric'].get('instance', 'unknown'), 'up': int(float(r['value'][1]))} for r in rows]
