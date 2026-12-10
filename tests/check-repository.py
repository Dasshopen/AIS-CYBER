#!/usr/bin/env python3
"""Static repository contract checks; does not start Docker resources."""
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def compose(*files, profile=None):
    command = ["docker", "compose"]
    for path in files:
        command += ["-f", str(ROOT / path)]
    if profile:
        command += ["--profile", profile]
    command += ["config", "--format", "json"]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    if result.returncode:
        raise AssertionError("Compose configuration failed")
    return json.loads(result.stdout)


def check_compose():
    base = compose("compose.yaml")
    assert set(base["services"]) == {
        "prometheus", "grafana", "loki", "alloy", "database",
        "internal-app", "dmz-web", "firewall", "audit-workstation", "blackbox",
    }
    assert set(base["networks"]) == {
        "external", "dmz", "internal", "management",
        "admin-access", "monitoring-transit",
    }
    assert base["networks"]["management"]["internal"] is True
    assert base["services"]["grafana"]["ports"][0]["host_ip"] == "127.0.0.1"
    portal_port = base["services"]["firewall"]["ports"][0]
    assert portal_port["host_ip"] == "127.0.0.1"
    assert portal_port["published"] == "8080"
    assert portal_port["target"] == 8080
    assert not base["services"]["dmz-web"].get("ports")
    assert not base["services"]["internal-app"].get("ports")
    assert not base["services"]["database"].get("ports")
    assert "api-token" in base["secrets"]
    assert all("/training/" not in str(volume)
               for volume in base["services"]["dmz-web"].get("volumes", []))

    training = compose(
        "compose.yaml", "compose.training.yaml", profile="database-training"
    )
    database = training["services"]["training-db"]
    assert database["network_mode"] == "none"
    assert not database.get("ports")
    assert database["cap_drop"] == ["ALL"]
    assert "/var/lib/postgresql/data" in " ".join(database["tmpfs"])


def check_portal():
    portal = (ROOT / "infrastructure/dmz-web/index.html").read_text()
    styles = (ROOT / "infrastructure/dmz-web/styles.css").read_text()
    firewall = (ROOT / "infrastructure/firewall/nftables.conf").read_text()
    firewall_entrypoint = (ROOT / "infrastructure/firewall/entrypoint.sh").read_text()
    nginx = (ROOT / "infrastructure/dmz-web/nginx.conf").read_text()
    for section in ("about", "activities", "suppliers", "contact"):
        assert f'id="{section}"' in portal
        assert f'href="#{section}"' in portal
    assert 'name="viewport"' in portal
    assert "@media (max-width: 680px)" in styles
    assert "tcp dport 8080" in firewall
    assert "dnat to 172.28.20.10:80" in firewall
    assert "ct status dnat ip daddr 172.28.20.10" in firewall
    assert "ct status dnat ip daddr 172.28.20.10 tcp dport 80 counter snat to 172.28.20.253" in firewall
    assert (
        "ip saddr 172.28.60.50 ip daddr 172.28.20.10 tcp dport 80 "
        "counter snat to 172.28.20.254"
    ) in firewall
    assert "route show 172.28.20.0/24" in firewall_entrypoint
    assert "ip address replace 172.28.20.253/32" in firewall_entrypoint
    assert "allow 172.28.20.254;" in nginx and "deny all;" in nginx


def check_generated_configuration():
    dashboard = json.loads((ROOT / "infrastructure/monitoring/grafana/"
                            "dashboards/security-operations.json").read_text())
    alerts = json.loads((ROOT / "infrastructure/monitoring/grafana/"
                         "alerting/security-alerts.json").read_text())
    assert len(dashboard["panels"]) == 17
    assert sum(len(group["rules"]) for group in alerts["groups"]) == 5
    prometheus = (ROOT / "infrastructure/monitoring/prometheus/"
                  "prometheus.yml").read_text()
    assert "http://172.28.20.10/health/ready" in prometheus
    assert "/api/employees" not in prometheus


def check_exercises():
    roots = sorted((ROOT / "exercises").glob("[0-9][0-9]-*"))
    assert len(roots) == 5
    for exercise in roots:
        for name in ("README.md", "hints.md", "solution.md"):
            assert (exercise / name).is_file()
        public = (exercise / "README.md").read_text() + (exercise / "hints.md").read_text()
        flags = set(re.findall(r"AIS\{[^}]+\}", public))
        assert flags <= {"AIS{meaningful_flag_name}"}
        assert re.search(r"AIS\{[^}]+\}", (exercise / "solution.md").read_text())


def check_local_links():
    missing = []
    for document in list(ROOT.rglob("*.md")):
        if any(part in {".git", "backups", "logs", "evidence", "runtime"} for part in document.parts):
            continue
        for target in re.findall(r"\[[^]]*\]\(([^)]+)\)", document.read_text()):
            target = target.strip("<>").split("#", 1)[0]
            if not target or re.match(r"^[a-z]+://", target):
                continue
            if not (document.parent / target).resolve().exists():
                missing.append(f"{document.relative_to(ROOT)} -> {target}")
    assert not missing, "Missing local links: " + ", ".join(missing)


if __name__ == "__main__":
    try:
        check_compose()
        check_portal()
        check_generated_configuration()
        check_exercises()
        check_local_links()
    except (AssertionError, KeyError, ValueError) as error:
        print("FAIL:", error, file=sys.stderr)
        raise SystemExit(1)
    print("PASS: repository contracts, documentation links and exercise layout")
