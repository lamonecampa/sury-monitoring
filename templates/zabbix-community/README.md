# Zabbix Community Template References

Sury Monitoring borrows selected metric definitions and discovery concepts from Zabbix Community Templates. These are reference sources, not runtime Zabbix imports.

## Selected references

| Source template | Purpose in Sury | Adaptation status |
|---|---|---|
| [MikroTik RouterOS 6.0](https://github.com/zabbix/community-templates/tree/main/Network_Appliances/template_mikrotik_routeros/6.0) | CPU, memory, uptime, temperature and interface discovery/traffic concepts | Metric catalogue reviewed; Sury agent uses RouterOS REST for system resource and adds an optional SNMP collector |
| [Proxmox Services 6.0](https://github.com/zabbix/community-templates/tree/main/Virtualization/Proxmox/template_proxmox_5.x_services_monitoring/6.0) | Availability checks for Proxmox service processes | Legacy Zabbix-agent process checks for Proxmox 5.x; not suitable as-is for newer Proxmox VE or GitHub-only runtime |

## Important distinction

Zabbix templates are imported into a running Zabbix Server and linked to Zabbix hosts. Sury Monitoring does not run Zabbix Server. The templates therefore serve as a reviewed metric catalogue and implementation reference. The dashboard consumes Sury's own JSON snapshot schema.

## License and attribution

The upstream zabbix/community-templates repository declares MIT License. Substantial copied portions must retain the original copyright and permission notice. This integration documents upstream links and adapts selected metric concepts; it does not redistribute the complete upstream templates.

- Upstream repository: https://github.com/zabbix/community-templates
- Upstream license: https://github.com/zabbix/community-templates/blob/main/LICENSE
- Template guidelines: https://www.zabbix.com/documentation/guidelines/en/thosts/community_templates
