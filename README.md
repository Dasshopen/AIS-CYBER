# Aegis Industries Security Lab

A reproducible enterprise cybersecurity lab for the fictional company **Aegis
Industries**, an industrial engineering SME with about 50 employees. The
secured information system is the primary product. Five optional professional
training missions extend it without weakening the reference configuration.

> **Project status:** Phase C implementation and the authorized Phase D
> migration are complete on the active local AIS instance. The employee API is
> protected, all five player journeys and reset mechanisms were validated, and
> the ten-container platform was returned to secure reference mode. Final
> checks passed: 20 training/installer tests, 10 Flask tests, 13 interactive
> launcher tests, 24 network controls, four Blackbox probes and a 109-file
> publication review with zero reported issues. A clean installation on a
> separate Docker engine has not
> been executed and is not claimed as validated.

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
    H[Local browser<br/>127.0.0.1:8080] -->|Host-only publish<br/>DNAT and filtering| F
    F --> W[Nginx portal<br/>DMZ 172.28.20.10]
    W -->|Application readiness| A[Flask service<br/>INTERNAL 172.28.30.10]
    A -->|SCRAM / least privilege| D[(PostgreSQL<br/>172.28.30.20)]
    B[Blackbox<br/>MONITORING-TRANSIT] -->|Restricted probes| F
    M[Prometheus / Grafana / Loki / Alloy<br/>MANAGEMENT 172.28.40.0/24] --> B
```

Six Docker networks separate EXTERNAL, DMZ, INTERNAL, MANAGEMENT,
ADMIN-ACCESS and MONITORING-TRANSIT. The management network is internal.
Grafana binds to `127.0.0.1:3000`. The corporate portal is also available
locally at `http://localhost:8080`, but its host port terminates on the
firewall container rather than Nginx. The firewall performs DNAT, applies its
default-deny forwarding policy and preserves the stateful return path before
traffic reaches the DMZ.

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
system. The migrated instance rejected public employee API requests, rejected
missing and incorrect internal tokens, and returned the five preserved
fictional employee records only with the valid service token. Readiness
responses expose status only, not employee data.

Internal HTTP traffic is not encrypted in V1 and remains a documented residual
risk.

See [security architecture](documentation/security-architecture.md) and
[known limitations](documentation/validation.md).

## Quick start

Requirements: Linux, or Windows 11 with WSL2 and Docker Desktop; Docker Engine;
Docker Compose; Python 3; Git; `tar`, `sha256sum` and `flock`.

`aegis.py` is the recommended entry point after installation:

```bash
git clone <repository-url> AIS
cd AIS
python3 tool/aisctl.py install
python3 tool/aisctl.py install --apply
python3 tool/aisctl.py verify
python3 aegis.py
```

Open the corporate portal at `http://localhost:8080`.

### Grafana access

Open [http://localhost:3000](http://localhost:3000) and sign in with:

- Username: `ais_admin`
- Password: automatically generated during installation.

Retrieve the generated password locally:

```bash
grep '^GRAFANA_ADMIN_PASSWORD=' .env
```

Never share or commit your generated credentials.

The first install command performs a dry preflight. The applied installation
refuses an existing AIS instance, occupied port, overlapping subnet, existing
`.env`, logs or volumes. It generates credentials without printing them.
Read the complete [installation guide](documentation/installation.md) before
deployment.

The installer and Compose contracts are statically and unit tested, but the
complete clean-install workflow against a separate, empty Docker engine and
fresh PostgreSQL volume has not been executed.

### Interactive launcher

Run `python3 aegis.py` from the repository root to open the ANSI operator
console. It provides the five existing missions, laboratory status, controlled
training-mode lifecycle actions, scoped resets and project documentation.
Set the standard `NO_COLOR` environment variable to disable colors.

The launcher delegates to the existing `tool/aisctl.py` and
`tool/training.py` controls; it does not duplicate exercise logic. Mission
shells use the real non-root player environment. Its **Open corporate web
portal** option launches `http://localhost:8080` in the default browser.
Exercise 04 opens its dedicated networkless PostgreSQL training environment,
while Exercises 03 and 05 use their existing validators.

The operator account must be able to run Docker commands. The launcher asks
for confirmation before an action can recreate a service, change training
mode or discard scoped training data. Reading documentation and leaving menus
do not change the infrastructure. Press `Ctrl+C` to interrupt a running
command or return safely from a menu.

For automation and troubleshooting, the documented command-line tools remain
available directly.

## Training missions

Training is operator-controlled and optional. Players receive no Docker socket,
sudo access, firewall administration or production credentials.

| Mission | Difficulty | Main skill | Phase D result |
|---|---|---|---|
| [Network reconnaissance](exercises/01-network-reconnaissance/README.md) | Easy | Service discovery and HTTP evidence | PASS |
| [Hidden corporate portal](exercises/02-hidden-corporate-portal/README.md) | Easy | Authorized web enumeration | PASS |
| [Firewall segmentation](exercises/03-firewall-segmentation/README.md) | Easy–intermediate | Connectivity evidence and NFLOG correlation | PASS |
| [Database security](exercises/04-database-security/README.md) | Easy–intermediate | SQL permissions and least privilege | PASS |
| [Incident investigation](exercises/05-incident-investigation/README.md) | Intermediate | Timeline and evidence correlation | PASS |

Each mission contains progressive hints, a separate solution, a reset method
and an original `AIS{...}` flag. Source readers can see solutions; the flags
reward the technical journey rather than competitive secrecy.

All five missions were executed from the intended non-root player context.
Their flags, validators and scoped reset mechanisms were verified. Training
was then disabled and its temporary database was removed.

## Monitoring and recovery

Prometheus collects service metrics and Blackbox probes. Grafana provisions a
17-panel dashboard and five alert rules. Loki and Alloy centralize Nginx,
Flask, PostgreSQL and firewall logs.

The institutional portal is the same responsive HTML/CSS site in both modes.
Secure Mode exposes no training resource. Training Mode mounts the existing
exercise-only Nginx fragment and static resources without changing the portal,
API policy or network topology. Nginx itself has no published host port, and
Flask and PostgreSQL remain unexposed.


Backups cover PostgreSQL data and roles, versioned configuration, monitoring
volumes and the encrypted `.env`. The API service token has a separate manual
encrypted-backup command. Existing systemd schedules are optional host
integration and are not installed or changed automatically.

The authorized migration preserved the PostgreSQL fingerprint and existing
five employee records. Pre-migration and post-migration backups passed their
SHA-256 checks. These backups remain local; no off-site copy was validated.

## Validation status

The active local instance passed the migration, API access-control, logging,
alerting, availability, backup-integrity and training checks recorded in the
[validation report](documentation/validation.md). The platform is currently in
secure reference mode with ten running containers, four successful Blackbox
probes and no training mounts or temporary training database.

Executed evidence and source-only checks are identified separately in the
validation report. In particular, successful operational validation of the
existing instance does not prove a clean deployment on a second engine.

## Documentation

- [Installation](documentation/installation.md)
- [Operations and training lifecycle](documentation/operations.md)
- [Network architecture](documentation/network-architecture.md)
- [Monitoring architecture](documentation/monitoring-architecture.md)
- [Backup and recovery](documentation/backup-and-recovery.md)
- [Controlled migration and rollback](documentation/migration-plan.md)
- [Validation record](documentation/validation.md)
- [Contribution guide](CONTRIBUTING.md) and [security policy](SECURITY.md)
- [Phase C/D handover and history](documentation/handover.md)

## Remaining limitations

- A complete clean installation, empty-volume bootstrap and uninstall cycle
  have not been executed on an independent Docker engine.
- Service-to-service HTTP traffic is not encrypted.
- Flask and PostgreSQL share the INTERNAL network; their traffic does not cross
  the inter-zone firewall and therefore relies on SCRAM, `pg_hba.conf` and
  database grants.
- Backups are local; no off-site backup or 3-2-1 workflow was validated.
- The global infrastructure recovery time was not measured, so the 30-minute
  RTO remains a target rather than a demonstrated result.
- Secret and publication scanning is heuristic, and release-time manual review
  plus third-party license/SBOM review remain necessary.

## Roadmap

1. Validate a clean installation, fresh PostgreSQL bootstrap and retained-volume
   uninstall on an independent Docker engine.
2. Design and test authenticated transport encryption for internal HTTP.
3. Evaluate separating Flask and PostgreSQL into distinct filtered zones.
4. Add an operator-controlled off-site backup copy and perform a timed full
   recovery exercise to measure the global RTO.
5. Complete release-time SBOM, third-party license and manual secret review.
6. Add future missions only when they serve a defined Aegis Industries need
   without weakening secure reference mode.

## Authorized use

Use this lab only on systems you own or are explicitly authorized to assess.
It is designed for local training. Do not expose it directly to the Internet.

Original project contributions are licensed under the [MIT License](LICENSE).
Third-party components retain their own licenses; see
[third-party notices](THIRD_PARTY_NOTICES.md).
