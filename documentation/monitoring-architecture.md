# Monitoring and Logging Architecture

## 1. Objectives

- Monitor infrastructure and application availability.
- Collect and centralize service logs.
- Detect unauthorized network communications.
- Generate security alerts.
- Support incident detection and investigation.
- Maintain local log retention policies.
- Apply network segmentation and least privilege.

## 2. Monitoring Components

| Component | Version | IP Address | Port |
|---|---|---|---|
| Prometheus | 3.5.0 | 172.28.40.10 | 9090 |
| Grafana | 12.1.0 | 172.28.40.20 | 3000 |
| Loki | 3.5.0 | 172.28.40.30 | 3100 |
| Alloy | 1.10.0 | 172.28.40.40 | 12345 |
| Blackbox Exporter | 0.27.0 | 172.28.40.50 | 9115 |

## 3. Network Architecture

| Network | Subnet | Purpose |
|---|---|---|
| Management | 172.28.40.0/24 | Monitoring services |
| Admin Access | 172.28.50.0/24 | Local Grafana access |
| Monitoring Transit | 172.28.60.0/24 | Application probes |

The management network is configured as an internal
Docker network.

Grafana is accessible through 127.0.0.1:3000.

Blackbox Exporter uses a dedicated transit interface
with address 172.28.60.50.

The firewall transit interface is 172.28.60.254.

Application probes are routed through the firewall
using static routes and restricted SNAT rules.

## 4. Authorized Application Probes

| Source | Destination | Protocol |
|---|---|---|
| 172.28.60.50 | 172.28.20.10 | TCP/80 |
| 172.28.60.50 | 172.28.30.10 | TCP/5000 |
| 172.28.60.50 | 172.28.30.20 | TCP/5432 |

Other forwarded connections are denied by default.

SNAT translates probe traffic to the firewall interface
address in the destination network.

## 5. Metrics Collection

Prometheus collects metrics every 15 seconds.

Monitoring targets:

- Prometheus
- Grafana
- Loki
- Alloy
- Blackbox Exporter

Application probes:

| Service | Target | Expected Result |
|---|---|---|
| Nginx | http://172.28.20.10/ | HTTP 200 |
| Flask | http://172.28.30.10:5000/health | HTTP 200 |
| Application | http://172.28.20.10/health/ready | HTTP 200 |
| PostgreSQL | 172.28.30.20:5432 | TCP connection |

The up metric represents metric collection availability.

The probe_success metric represents application probe
success or failure.

The PostgreSQL TCP probe does not validate authentication.

The readiness endpoint performs an end-to-end Nginx, Flask and PostgreSQL
check with the limited application role, but returns no employee record. Nginx
allows this exact route only from the firewall address produced by the
existing restricted Blackbox SNAT. The public employee API is denied.

This source change requires controlled recreation of Nginx, Flask and
Prometheus before it describes the operational instance.

## 6. Centralized Logging

Alloy collects local service logs through read-only mounts
and forwards them to Loki.

| Source | Log Directory |
|---|---|
| Nginx | logs/nginx |
| Flask | logs/flask |
| PostgreSQL | logs/postgresql |
| Firewall | logs/firewall |

Firewall events are generated using nftables NFLOG.

ulogd2 writes firewall events to firewall.log.

Unauthorized forwarded packets are logged using the
AIS_FORWARD_DROP prefix, subject to rate limiting.

Alloy runs without Linux capabilities and uses UID/GID 473.

No Docker socket is exposed to Alloy.

## 7. Grafana Dashboard

The Security Operations Dashboard contains 17 panels:

1. Monitoring Services UP
2. HTTP Requests
3. HTTP 404 Errors
4. Blocked Packets Logged
5. Monitoring Availability
6. HTTP Traffic
7. Firewall Blocked Traffic
8. PostgreSQL Authentication
9. Firewall Security Events
10. Nginx Access Logs
11. PostgreSQL Logs
12. Application Services UP
13. Application Services DOWN
14. Application Availability
15. Application Service Availability
16. Application Response Time
17. HTTP Response Status Codes

The dashboard is generated from a version-controlled
Python script and provisioned automatically.

## 8. Security Alerting

| Alert | Severity | Condition | Pending Period |
|---|---|---|---|
| WebReconnaissance | Warning | More than 4 HTTP 404 events in 1 minute | 0s |
| UnauthorizedNetworkAccess | High | At least one logged firewall denial | 0s |
| MonitoringServiceDown | Critical | Metric collection failure | 1m |
| DatabaseAuthenticationFailure | High | More than 2 authentication failures in 5 minutes | 0s |
| ApplicationServiceDown | Critical | Application probe failure | 1m |

Alert rules are evaluated every 10 seconds.

All five alert rules were tested successfully.

Stopping Flask caused two application probes to fail.

The application alert transitioned through Pending
and Firing, then returned to Normal after recovery.

External notification channels are not configured.

## 9. Security Hardening

### Grafana

Grafana uses a custom Alpine-based image.

A dedicated nftables output chain applies a default-deny
policy to new outbound connections.

Authorized outbound destinations:

- Prometheus TCP/9090
- Loki TCP/3100

Established and related connections are permitted.

DNS queries and unauthorized outbound traffic are blocked.

Grafana retains its default route to support administrative
connections through the published localhost port.

After firewall initialization, Grafana runs as UID 472.

Validated process security attributes:

- CapPrm: 0
- CapEff: 0
- CapBnd: 0
- NoNewPrivs: 1

### Blackbox Exporter

Blackbox Exporter uses static routes to reach monitored
services through the firewall.

Default routes and access to Docker gateways are restricted.

Only explicitly authorized inter-zone application probes
are permitted.

### Other Monitoring Services

Prometheus, Loki and Alloy run without Linux capabilities
and use the isolated management network.

Monitoring services use persistent storage where required.

## 10. Log Rotation and Retention

### Local Logs

Nginx, Flask and firewall logs are managed by logrotate.

Policy:

- Daily rotation.
- Early rotation above 10 MiB when logrotate runs.
- Seven retained archives.
- Compression with delayed compression.
- Copytruncate rotation.
- Restricted file permissions.

The logrotate systemd timer is enabled.

A forced rotation was successfully tested.

A new Nginx event was successfully collected by Loki
after rotation without restarting Alloy.

### PostgreSQL

PostgreSQL uses its native logging collector.

Configuration:

- Rotation age: 1440 minutes.
- Rotation size: 10240 kB.
- Daily filename pattern.
- File permissions: 0640.

A retention script identifies the active PostgreSQL log
using pg_current_logfile().

Files older than seven days are selected for cleanup,
excluding the identified active log.

Manual deletion was validated using a synthetic old log.

A systemd timer schedules a daily dry-run at 03:00.

Automatic deletion is not enabled.

### Loki

Loki retention is configured to 168 hours.

Local log retention and centralized log retention are
independent mechanisms.

## 11. Incident Register

### INC-007

Undefined monitoring storage volumes.

Resolution: declare the missing Compose volumes.

### INC-008

Alloy storage permission failure.

Resolution: configure UID/GID 473 and correct volume
permissions.

### INC-009

Grafana localhost port publication unavailable with
the initial internal-only network configuration.

Resolution: introduce a dedicated administrative
access network.

### INC-010

Grafana dashboard provisioning failure.

Resolution: generate and provision the dashboard JSON.

### INC-011

Invalid Grafana alert evaluation interval.

Resolution: configure a compatible 10-second interval.

### INC-012

All four Blackbox application probes failed.

Observations:

- Static routes were correctly installed.
- Firewall and SNAT counters remained at zero.
- Packet captures showed no matching probe traffic.
- Docker internal network filtering was suspected.

Resolution:

- Preserve the internal management network.
- Introduce a dedicated monitoring transit network.
- Update static routes and firewall rules.
- Adapt SNAT and gateway restrictions.

Validation: four successful application probes.

### INC-013

Logrotate configuration and permission failures.

Resolution:

- Use privileged file discovery.
- Install a root-owned logrotate configuration.
- Replace the unresolved numeric group in the su directive.

Validation: five local log files rotated successfully.

## 12. Security Validation

| Control | Result |
|---|---|
| Monitoring metric collection | PASS |
| Centralized log collection | PASS |
| Existing network hardening tests | 21/21 PASS |
| Application probes | 4/4 PASS |
| Unauthorized Blackbox connections | 3/3 blocked |
| Security alert rules | 5/5 tested |
| Application failure detection | PASS |
| Application recovery detection | PASS |
| Grafana Internet access restriction | PASS |
| Grafana external DNS restriction | PASS |
| Grafana process capability restrictions | PASS |
| Local log rotation | PASS |
| Nginx log collection after rotation | PASS |
| PostgreSQL manual retention | PASS |
| PostgreSQL scheduled dry-run setup | PASS |

## 13. Known Limitations

- Copytruncate may lose events during the copy/truncate window.
- Seven archives do not necessarily represent seven days.
- Log size thresholds are not strict real-time limits.
- PostgreSQL daily filenames can be reused during size-based rotation.
- PostgreSQL automatic deletion is not enabled.
- The retention service still requires dependency hardening.
- WSL2 scheduled tasks depend on distribution availability.
- The availability percentage is not a contractual SLA.
- Firewall logging is rate limited.
- The suspected Docker filtering rule was not directly identified.
- Firewall logging requires an exception to the general
  capability-dropping policy for ulogd2.
- Container initialization and trusted Docker administrators
  retain privileges unavailable to normal application processes.

