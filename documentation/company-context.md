# Aegis Industries business context

## Company

Aegis Industries is a fictional industrial engineering SME with approximately
50 employees. It designs small industrial equipment, coordinates production
and qualifies engineering suppliers. All identities and records in AIS are
fictional.

| Department | Information-system need |
|---|---|
| Executive management | Continuity, risk visibility and incident reporting |
| Human resources | Controlled employee-directory information |
| Engineering | Reliable coordination with production and suppliers |
| Production | Availability of operational contacts and services |
| Finance | Confidential internal information and auditability |
| IT and cybersecurity | Administration, monitoring, recovery and assessment |

## Critical resources

- PostgreSQL corporate data and role definitions;
- Flask internal employee-directory service;
- network and security configuration;
- credentials and service tokens;
- monitoring metrics and security logs;
- backups and documented recovery procedures.

The employee directory is an intentionally small three-tier demonstration, not
a complete HR information system.

## Security and continuity requirements

| Requirement | Implementation direction |
|---|---|
| Confidentiality | Internal API authentication, SCRAM and network filtering |
| Integrity | Explicit database permissions, read-only mounts and checksums |
| Availability | Four application probes, dashboard and five alert rules |
| Traceability | Nginx, Flask, PostgreSQL and NFLOG collection |
| Recovery | Database, configuration, monitoring and encrypted-secret backups |
| Least privilege | Limited application role and reduced container capabilities |

The business targets an RPO of 24 hours and an RTO of 30 minutes. The complete
recovery time has not been measured, so the RTO remains a target rather than a
demonstrated service level.

## Access model

The corporate portal contains public, non-sensitive company information.
Employee records are internal and require a service token when requested
directly from Flask. PostgreSQL also authenticates the application role and
limits it to reading the required table.

Training resources contain only fictional content. They are absent from the
reference configuration and are attached by an operator through a separate
Compose file.

## Principal risks

- accidental publication of internal employee information;
- unauthorized inter-zone access;
- loss or corruption of database and monitoring data;
- configuration drift or unrecorded manual installation steps;
- missing or misleading security evidence;
- misuse of Docker administration privileges;
- loss of scheduled operations when WSL2 is unavailable.

## Design boundaries

AIS is proportionate to a small company and uses existing components for
multiple needs. It does not add an identity provider, CTF platform,
orchestration cluster or cloud service in V1. A service token protects the
application API but is not presented as employee identity management.

The five exercises are professional missions within this company context:
authorized perimeter mapping, portal publication review, segmentation
verification, database authorization review and incident investigation.
