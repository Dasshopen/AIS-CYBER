import json
from pathlib import Path

panels = []

def panel(title, kind, source, query, x, y, w, h):
    datasource = {
        "type": source,
        "uid": f"ais-{source}"
    }

    panels.append({
        "id": len(panels) + 1,
        "title": title,
        "type": kind,
        "datasource": datasource,
        "gridPos": {"x": x, "y": y, "w": w, "h": h},
        "targets": [{
            "refId": "A",
            "datasource": datasource,
            "expr": query,
            "queryType": "instant" if kind == "stat" else "range",
            "instant": kind == "stat",
            "range": kind != "stat"
        }],
        "fieldConfig": {
            "defaults": {},
            "overrides": []
        },
        "options": {}
    })

panel("Monitoring Services UP", "stat", "prometheus",
      'sum(up{job!~"blackbox-http|blackbox-tcp"})', 0, 0, 6, 4)

panel("HTTP Requests - 5 min", "stat", "loki",
      'sum(count_over_time({service="nginx",filename=~".*/access.log"}[5m])) or vector(0)',
      6, 0, 6, 4)

panel("HTTP 404 Errors - 5 min", "stat", "loki",
      'sum(count_over_time({service="nginx",filename=~".*/access.log"} |= " 404 " [5m])) or vector(0)',
      12, 0, 6, 4)

panel("Blocked Packets Logged - 5 min", "stat", "loki",
      'sum(count_over_time({service="firewall"} |= "AIS_FORWARD_DROP" [5m])) or vector(0)',
      18, 0, 6, 4)

panel("Monitoring Availability", "timeseries", "prometheus",
      'up{job!~"blackbox-http|blackbox-tcp"}', 0, 4, 12, 8)

panel("HTTP Traffic", "timeseries", "loki",
      'sum(count_over_time({service="nginx",filename=~".*/access.log"}[1m]))',
      12, 4, 12, 8)

panel("Firewall Blocked Traffic", "timeseries", "loki",
      'sum(count_over_time({service="firewall"} |= "AIS_FORWARD_DROP" [1m]))',
      0, 12, 12, 8)

panel("PostgreSQL Authentication", "timeseries", "loki",
      'sum(count_over_time({service="postgresql"} |= "connection authenticated" [1m]))',
      12, 12, 12, 8)

panel("Firewall Security Events", "logs", "loki",
      '{service="firewall"} |= "AIS_FORWARD_DROP"',
      0, 20, 24, 10)

panel("Nginx Access Logs", "logs", "loki",
      '{service="nginx",filename=~".*/access.log"}',
      0, 30, 12, 10)

panel("PostgreSQL Logs", "logs", "loki",
      '{service="postgresql"}',
      12, 30, 12, 10)


panel("Application Services UP - Target 4", "stat", "prometheus",
      "sum(probe_success) or vector(0)", 0, 40, 8, 4)

panel("Application Services DOWN", "stat", "prometheus",
      "4 - (sum(probe_success) or vector(0))", 8, 40, 8, 4)

panel("Application Availability - 1h (%)", "stat", "prometheus",
      "100 * avg(avg_over_time(probe_success[1h]))",
      16, 40, 8, 4)

panel("Application Service Availability", "timeseries", "prometheus",
      "probe_success", 0, 44, 12, 8)

panel("Application Response Time (ms)", "timeseries", "prometheus",
      "probe_duration_seconds * 1000", 12, 44, 12, 8)

panel("HTTP Response Status Codes", "timeseries", "prometheus",
      "probe_http_status_code", 0, 52, 24, 8)


# Application display settings
for p in panels:
    title = p["title"]
    defaults = p["fieldConfig"]["defaults"]

    if title == "Application Services UP - Target 4":
        defaults["thresholds"] = {
            "mode": "absolute",
            "steps": [
                {"color": "red", "value": None},
                {"color": "orange", "value": 2},
                {"color": "green", "value": 4}
            ]
        }

    elif title == "Application Services DOWN":
        defaults["thresholds"] = {
            "mode": "absolute",
            "steps": [
                {"color": "green", "value": None},
                {"color": "red", "value": 1}
            ]
        }

    elif title == "Application Availability - 1h (%)":
        defaults["unit"] = "percent"
        defaults["min"] = 0
        defaults["max"] = 100

    elif title == "Application Service Availability":
        defaults["min"] = 0
        defaults["max"] = 1
        p["targets"][0]["legendFormat"] = "{{service}}"

    elif title == "Application Response Time (ms)":
        defaults["unit"] = "ms"
        p["targets"][0]["legendFormat"] = "{{service}}"

    elif title == "HTTP Response Status Codes":
        p["targets"][0]["legendFormat"] = "{{service}}"

dashboard = {
    "uid": "ais-security-operations",
    "title": "AIS - Security Operations Dashboard",
    "tags": ["AIS", "Security", "Monitoring", "SOC"],
    "timezone": "browser",
    "schemaVersion": 39,
    "version": 3,
    "refresh": "10s",
    "editable": True,
    "time": {"from": "now-1h", "to": "now"},
    "panels": panels
}

output = Path(
    "infrastructure/monitoring/grafana/dashboards/security-operations.json"
)

output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(dashboard, indent=2))

print(f"[PASS] Dashboard generated: {output}")
print(f"[PASS] Panels created: {len(panels)}")
