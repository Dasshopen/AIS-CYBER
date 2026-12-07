# Aegis Industries Security Lab

A reproducible enterprise cybersecurity lab for the fictional company **Aegis
Industries**, an industrial engineering SME with about 50 employees. The
secured information system is the primary product. Five optional professional
training missions extend it without weakening the reference configuration.

> **Project status:** source implementation is under validation. The existing
> deployed instance has not yet been migrated to the API-protected version.
> Clean installation, image builds and full player journeys still require an
> independent Docker engine before they can be claimed as validated.

## Business context

Aegis Industries coordinates engineering, production, supplier qualification,
finance, human resources and cybersecurity. Its local information system must
protect a fictional employee directory, record security events, monitor
availability and support recovery after an incident.

Business priorities:

- confidentiality and least privilege for internal employee information;
- integrity of business data and infrastructure configuration;
- availability, monitoring and incident investigation;
- a 24-hour recovery point objective and a 30-minute recovery time target;
- documented limitations and evidence suitable for an AIS professional review.

## Architecture

```mermaid
flowchart LR
    P[Audit workstation<br/>EXTERNAL 172.28.10.10] -->|HTTP allowed| F[Stateful firewall<br/>default deny]
    F --> W[Nginx portal<br/>DMZ 172.28.20.10]
    W -->|Application readiness| A[Flask service<br/>INTERNAL 172.28.30.10]
    A -->|SCRAM / least privilege| D[(PostgreSQL<br/>172.28.30.20)]
    B[Blackbox<br/>MONITORING-TRANSIT] -->|Restricted probes| F
    M[Prometheus / Grafana / Loki / Alloy<br/>MANAGEMENT 172.28.40.0/24] --> B
```

Six Docker networks separate EXTERNAL, DMZ, INTERNAL, MANAGEMENT,
ADMIN-ACCESS and MONITORING-TRANSIT. The management network is internal.
Grafana is the only host-published service and binds to
`127.0.0.1:3000`.

| Component | Purpose |
|---|---|
| nftables firewall | Inter-zone routing, default-deny filtering and NFLOG |
| Nginx | Public corporate portal and restricted readiness proxy |
| Flask / Gunicorn | Authenticated internal employee-directory API |
| PostgreSQL | Fictional corporate data and least-privilege application role |
| Prometheus / Blackbox | Metrics and four availability probes |
| Grafana | Seventeen-panel security operations dashboard and five alerts |
| Loki / Alloy | Centralized application and firewall logs |
| Kali audit workstation | Non-root player and authorized assessment tools |

## Security model

The reference Compose file contains no exercise resources. It uses network
segmentation, stateful filtering, explicit routes, restricted Linux
capabilities, `NoNewPrivileges`, SCRAM authentication and read-only
configuration mounts.

The public portal does not proxy employee records. Direct API access requires a
service token in addition to PostgreSQL credentials. This token is a
service-to-service control, not a complete employee identity-management
system. Internal HTTP traffic is not encrypted in V1 and this remains a
documented residual risk.

See [security architecture](documentation/security-architecture.md) and
[known limitations](documentation/validation.md).

## Quick start

Requirements: Linux, or Windows 11 with WSL2 and Docker Desktop; Docker Engine;
Docker Compose; Python 3; Git; `tar`, `sha256sum` and `flock`.

```bash
git clone <repository-url> AIS
cd AIS
python3 tool/aisctl.py install
python3 tool/aisctl.py install --apply
python3 tool/aisctl.py verify
```

The first install command performs a dry preflight. The applied installation
refuses an existing AIS instance, occupied port, overlapping subnet, existing
`.env`, logs or volumes. It generates credentials without printing them.
Read the complete [installation guide](documentation/installation.md) before
deployment.

## Training missions

Training is operator-controlled and optional. Players receive no Docker socket,
sudo access, firewall administration or production credentials.

| Mission | Difficulty | Main skill |
|---|---|---|
| [Network reconnaissance](exercises/01-network-reconnaissance/README.md) | Easy | Service discovery and HTTP evidence |
| [Hidden corporate portal](exercises/02-hidden-corporate-portal/README.md) | Easy | Authorized web enumeration |
| [Firewall segmentation](exercises/03-firewall-segmentation/README.md) | Easy–intermediate | Connectivity evidence and NFLOG correlation |
| [Database security](exercises/04-database-security/README.md) | Easy–intermediate | SQL permissions and least privilege |
| [Incident investigation](exercises/05-incident-investigation/README.md) | Intermediate | Timeline and evidence correlation |

Each mission contains progressive hints, a separate solution, a reset method
and an original `AIS{...}` flag. Source readers can see solutions; the flags
reward the technical journey rather than competitive secrecy.

## Monitoring and recovery

Prometheus collects service metrics and Blackbox probes. Grafana provisions a
17-panel dashboard and five alert rules. Loki and Alloy centralize Nginx,
Flask, PostgreSQL and firewall logs.

Backups cover PostgreSQL data and roles, versioned configuration, monitoring
volumes and the encrypted `.env`. The API service token has a separate manual
encrypted-backup command. Existing systemd schedules are optional host
integration and are not installed or changed automatically.

## Documentation

- [Installation](documentation/installation.md)
- [Operations and training lifecycle](documentation/operations.md)
- [Network architecture](documentation/network-architecture.md)
- [Monitoring architecture](documentation/monitoring-architecture.md)
- [Backup and recovery](documentation/backup-and-recovery.md)
- [Controlled migration and rollback](documentation/migration-plan.md)
- [Validation record](documentation/validation.md)
- [Contribution guide](CONTRIBUTING.md) and [security policy](SECURITY.md)

## Roadmap

1. Validate clean installation and builds on an independent Docker engine.
2. Execute the controlled migration after an authorized backup window.
3. Validate all five missions from the player's actual perspective.
4. Add an isolated Grafana/Loki teaching environment for future SOC exercises.
5. Expand administration, incident response and DevSecOps missions
   incrementally when they serve a defined Aegis Industries need.

## Authorized use

Use this lab only on systems you own or are explicitly authorized to assess.
It is designed for local training. Do not expose it directly to the Internet.

Original project contributions are licensed under the [MIT License](LICENSE).
Third-party components retain their own licenses; see
[third-party notices](THIRD_PARTY_NOTICES.md).
