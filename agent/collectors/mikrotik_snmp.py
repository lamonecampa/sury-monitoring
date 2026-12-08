"""Optional MikroTik SNMP collector inspired by the upstream Zabbix metric catalogue.

Uses standard IF-MIB and MikroTik enterprise OIDs. Model support varies.
Install agent/requirements-snmp.txt to enable. SNMPv3 authPriv is preferred.
"""
from __future__ import annotations

import asyncio
import os
from typing import Any

try:
    from pysnmp.hlapi.v3arch.asyncio import (
        SnmpEngine, UdpTransportTarget, ContextData, ObjectType, ObjectIdentity,
        get_cmd, next_cmd, UsmUserData, CommunityData,
        usmHMACSHAAuthProtocol, usmAesCfb128Protocol,
    )
except ImportError:
    SnmpEngine = None  # type: ignore

IF_MIB = {
    "ifName": "1.3.6.1.2.1.31.1.1.1.1",
    "ifHCInOctets": "1.3.6.1.2.1.31.1.1.1.6",
    "ifHCOutOctets": "1.3.6.1.2.1.31.1.1.1.10",
    "ifOperStatus": "1.3.6.1.2.1.2.2.1.8",
}
MIKROTIK_OIDS = {
    "cpu_temperature": "1.3.6.1.4.1.14988.1.1.3.11.0",
    "device_temperature": "1.3.6.1.4.1.14988.1.1.3.10.0",
}


def _auth() -> Any:
    version = os.getenv("MIKROTIK_SNMP_VERSION", "3").strip()
    if version == "2c":
        community = os.getenv("MIKROTIK_SNMP_COMMUNITY", "")
        if not community:
            raise ValueError("MIKROTIK_SNMP_COMMUNITY is required for SNMPv2c")
        return CommunityData(community, mpModel=1)
    username = os.getenv("MIKROTIK_SNMPV3_USER", "")
    auth_key = os.getenv("MIKROTIK_SNMPV3_AUTH_KEY", "")
    priv_key = os.getenv("MIKROTIK_SNMPV3_PRIV_KEY", "")
    if not username or not auth_key or not priv_key:
        raise ValueError("SNMPv3 user, authentication key and privacy key are required")
    return UsmUserData(username, authKey=auth_key, privKey=priv_key,
                       authProtocol=usmHMACSHAAuthProtocol, privProtocol=usmAesCfb128Protocol)


async def _get(host: str, port: int, auth: Any, oid: str, timeout: int) -> str | None:
    engine = SnmpEngine()
    transport = await UdpTransportTarget.create((host, port), timeout=timeout, retries=1)
    indication, status, index, binds = await get_cmd(
        engine, auth, transport, ContextData(), ObjectType(ObjectIdentity(oid)))
    if indication or status or not binds:
        return None
    return str(binds[0][1])


async def _walk(host: str, port: int, auth: Any, root_oid: str, timeout: int) -> list[tuple[str, str]]:
    engine = SnmpEngine()
    transport = await UdpTransportTarget.create((host, port), timeout=timeout, retries=1)
    rows: list[tuple[str, str]] = []
    async for indication, status, index, binds in next_cmd(
        engine, auth, transport, ContextData(),
        ObjectType(ObjectIdentity(root_oid)), lexicographicMode=False):
        if indication or status:
            break
        for oid, value in binds:
            rows.append((str(oid), str(value)))
    return rows


async def collect() -> dict[str, Any]:
    host = os.getenv("MIKROTIK_SNMP_HOST", "")
    if not host:
        return {"configured": False, "up": None, "interfaces": [], "error": "Not configured"}
    if SnmpEngine is None:
        return {"configured": True, "up": False, "interfaces": [],
                "error": "Install optional pysnmp dependency"}
    port = int(os.getenv("MIKROTIK_SNMP_PORT", "161"))
    timeout = int(os.getenv("SNMP_TIMEOUT_SECONDS", "3"))
    try:
        auth = _auth()
        uptime = await _get(host, port, auth, "1.3.6.1.2.1.1.3.0", timeout)
        cpu_temp = await _get(host, port, auth, MIKROTIK_OIDS["cpu_temperature"], timeout)
        device_temp = await _get(host, port, auth, MIKROTIK_OIDS["device_temperature"], timeout)
        names = await _walk(host, port, auth, IF_MIB["ifName"], timeout)
        incoming = await _walk(host, port, auth, IF_MIB["ifHCInOctets"], timeout)
        outgoing = await _walk(host, port, auth, IF_MIB["ifHCOutOctets"], timeout)
        operational = await _walk(host, port, auth, IF_MIB["ifOperStatus"], timeout)

        def indexed(rows: list[tuple[str, str]]) -> dict[str, str]:
            return {oid.rsplit(".", 1)[-1]: value for oid, value in rows}

        ins, outs, ops = indexed(incoming), indexed(outgoing), indexed(operational)
        interfaces = []
        for oid, name in names:
            index = oid.rsplit(".", 1)[-1]
            interfaces.append({
                "index": index, "name": name,
                "in_octets": int(ins[index]) if ins.get(index, "").isdigit() else None,
                "out_octets": int(outs[index]) if outs.get(index, "").isdigit() else None,
                "oper_status": ops.get(index),
            })
        return {
            "configured": True, "up": True,
            "uptime_ticks": int(uptime) if uptime and uptime.isdigit() else None,
            "cpu_temperature_c": float(cpu_temp) / 10 if cpu_temp and cpu_temp.isdigit() else None,
            "device_temperature_c": float(device_temp) / 10 if device_temp and device_temp.isdigit() else None,
            "interfaces": interfaces, "error": None,
        }
    except Exception as exc:
        return {"configured": True, "up": False, "interfaces": [], "error": type(exc).__name__}


def collect_sync() -> dict[str, Any]:
    return asyncio.run(collect())
