import json
from pathlib import Path

rules = []


def alert(uid, title, source, query, threshold,
          severity, duration, description):

    datasource = f"ais-{source}"

    rules.append({
        "uid": uid,
        "title": title,
        "condition": "B",
        "data": [
            {
                "refId": "A",
                "relativeTimeRange": {
                    "from": 600,
                    "to": 0
                },
                "datasourceUid": datasource,
                "model": {
                    "refId": "A",
                    "datasource": {
                        "type": source,
                        "uid": datasource
                    },
                    "expr": query,
                    "queryType": "instant",
                    "instant": True,
                    "range": False,
                    "intervalMs": 1000,
                    "maxDataPoints": 43200
                }
            },
            {
                "refId": "B",
                "relativeTimeRange": {
                    "from": 0,
                    "to": 0
                },
                "datasourceUid": "__expr__",
                "model": {
                    "refId": "B",
                    "type": "threshold",
                    "expression": "A",
                    "datasource": {
                        "type": "__expr__",
                        "uid": "__expr__"
                    },
                    "conditions": [{
                        "type": "query",
                        "evaluator": {
                            "type": "gt",
                            "params": [threshold]
                        },
                        "operator": {"type": "and"},
                        "query": {"params": ["B"]},
                        "reducer": {
                            "type": "last",
                            "params": []
                        }
                    }]
                }
            }
        ],
        "noDataState": "NoData",
        "execErrState": "Error",
        "for": duration,
        "annotations": {
            "summary": title,
            "description": description
        },
        "labels": {
            "severity": severity,
            "project": "AIS"
        },
        "isPaused": False
    })


alert(
    "ais-web-recon",
    "WebReconnaissance",
    "loki",
    'sum(count_over_time({service="nginx",filename=~".*/access.log"} |= " 404 " [1m])) or vector(0)',
    4,
    "warning",
    "0s",
    "Potential web reconnaissance detected."
)

alert(
    "ais-network-denied",
    "UnauthorizedNetworkAccess",
    "loki",
    'sum(count_over_time({service="firewall"} |= "AIS_FORWARD_DROP" [1m])) or vector(0)',
    0,
    "high",
    "0s",
    "Unauthorized inter-zone communication blocked."
)

alert(
    "ais-service-down",
    "MonitoringServiceDown",
    "prometheus",
    "1 - up",
    0,
    "critical",
    "1m",
    "Monitoring service is unavailable."
)

alert(
    "ais-db-auth-failure",
    "DatabaseAuthenticationFailure",
    "loki",
    'sum(count_over_time({service="postgresql"} |= "password authentication failed" [5m])) or vector(0)',
    2,
    "high",
    "0s",
    "Repeated PostgreSQL authentication failures."
)


alert(
    "ais-application-down",
    "ApplicationServiceDown",
    "prometheus",
    "1 - probe_success",
    0,
    "critical",
    "1m",
    "Application availability probe failed for at least one minute."
)

config = {
    "apiVersion": 1,
    "groups": [{
        "orgId": 1,
        "name": "AIS Security Alerts",
        "folder": "AIS",
        "interval": "10s",
        "rules": rules
    }]
}

output = Path(
    "infrastructure/monitoring/grafana/alerting/security-alerts.json"
)

output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(config, indent=2))

print(f"[PASS] Alert configuration generated: {output}")
print(f"[PASS] Alert rules created: {len(rules)}")
