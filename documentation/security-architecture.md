# Security architecture

## Trust boundaries

```mermaid
flowchart LR
    EXT[EXTERNAL<br/>player] --> FW[Firewall<br/>default deny]
    FW --> DMZ[DMZ<br/>public Nginx]
    DMZ --> INT[INTERNAL<br/>Flask and PostgreSQL]
    BB[Monitoring transit<br/>Blackbox] --> FW
    MGMT[Internal management<br/>monitoring stack] --> BB
    ADMIN[Admin access<br/>localhost Grafana] --> MGMT
```

The firewall applies stateful, default-deny forwarding. Explicit rules allow:

- external audit traffic to Nginx TCP/80;
- Nginx to Flask TCP/5000;
- Blackbox probes through the monitoring-transit interface to Nginx, Flask and
  PostgreSQL.

Flask and PostgreSQL share INTERNAL. Their direct communication does not cross
the inter-zone firewall, so PostgreSQL authentication and object privileges
remain independent controls.

## Public, internal and teaching resources

| Category | Location and control |
|---|---|
| Public | Nginx corporate page; no employee data |
| Internal | Flask `/employees`, bearer service token plus database role |
| Availability | Flask `/health`; Nginx `/health/ready` limited to firewall SNAT source |
| Teaching | Read-only Nginx mounts enabled only by `compose.training.yaml` |

Nginx refuses `/api` and `/api/*` publicly. The readiness route queries the
table with the real application account but returns only a status. Nginx uses
the connection source address, not client-supplied forwarding headers, for the
Blackbox allow rule.

The service token is compared with a constant-time function and fails closed
if its file is missing or malformed. It does not implement individual
employee identities, authorization levels, rotation or revocation workflows.
Internal HTTP is unencrypted, so a sufficiently privileged network
administrator can observe service traffic.

## Database authorization

`pg_hba.conf` permits:

- SCRAM local/loopback administration by `ais_admin`;
- SCRAM access by `ais_app` only from Flask's fixed address;
- explicit rejection for other combinations.

The bootstrap grants `ais_app` CONNECT, schema USAGE and SELECT on the
employee table. It cannot create roles or databases and is not a
superuser. New tables require explicit grants.

The optional teaching database is a separate, networkless container with a
temporary data directory. Players receive only a limited password. Reference
database credentials and volumes are not mounted.

## Container controls

- no AIS service uses Docker privileged mode;
- monitoring services drop all Linux capabilities where possible;
- services needing startup networking receive NET_ADMIN and drop selected
  capabilities before the application command;
- `NoNewPrivileges` is set;
- configuration and teaching data mounts are read-only;
- players receive no Docker socket;
- Grafana outbound traffic is restricted to Prometheus and Loki.

The firewall retains capabilities for packet filtering and NFLOG. Root startup
processes and Docker administrators remain privileged trust anchors.

## Logging and monitoring

Alloy reads log directories read-only and sends labels to Loki. NFLOG denial
events are rate limited. A missing event can therefore make exercise 03
inconclusive; the validator must not infer a denial from a timeout alone.

Blackbox checks:

1. public Nginx page;
2. Flask process health;
3. Nginx-to-Flask-to-PostgreSQL readiness;
4. PostgreSQL TCP reachability.

The TCP probe does not authenticate. Dashboard and alert claims require
runtime validation after migration.

## Residual risks

- fixed Docker subnets can conflict with another installation;
- Docker administration implies host-level control;
- image tags and unpinned package repositories reduce build reproducibility;
- service-to-service HTTP has no transport encryption;
- rate-limited firewall logging is not a complete packet audit;
- local backups do not meet a 3-2-1 strategy;
- WSL2 timers depend on distribution availability;
- optional exercise flags are visible in open source;
- one training player/session is supported at a time.
