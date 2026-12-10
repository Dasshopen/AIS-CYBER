# Validation record

## Evidence rules

PASS means the command was actually executed in the stated scope. Static
validation does not prove deployment behavior. Historical results are marked
separately. No evidence is attributed to the project owner when Codex executed
the operation.

## Pre-existing deployment observed on 2026-12-06

Executed by Codex before implementation:

| Control | Result |
|---|---|
| Docker Compose configuration | PASS |
| Existing network-hardening script | PASS, 21/21 |
| Blackbox probes | PASS, 4/4 |
| Prometheus targets | PASS, 9/9 |
| Grafana health | PASS |
| Dashboard/rule JSON | 17 panels and 5 rules present |
| PostgreSQL role metadata | Application role not privileged; SELECT grant observed |

These results describe the original deployed configuration. They do not prove
the new API behavior, clean bootstrap or training mode.

## Source implementation checks on 2026-12-06

Executed by Codex after C2-C4 source changes:

| Check | Result |
|---|---|
| Python compile | PASS |
| Active shell scripts with `bash -n` | PASS |
| Reference Compose resolution | PASS |
| Reference plus training Compose resolution | PASS |
| Training/installer unit tests | PASS, 18 tests |
| Flask authentication/readiness unit tests | PASS, 10 tests |
| Reference and training Nginx configuration syntax | PASS |
| Heuristic candidate publication scan | PASS, 105 files |
| Final staged whitespace and publication checks | PASS |

The Flask tests ran in an ephemeral, read-only, networkless container using the
existing application image for dependencies. It mounted source and tests
read-only, used no AIS volume and did not interact with reference services.

The first Nginx helper test lacked the startup `CHOWN` capability and stopped
while preparing an empty cache directory. It did not indicate a configuration
error. Both reference and training configurations then passed in ephemeral,
networkless helpers with only that required startup capability restored.

The first attempted shell-syntax loop was altered by PowerShell command
substitution and did not run. It is excluded from evidence. A subsequent
`find ... -exec bash -n` command passed.

## Historical gaps before Phase D

The following items had not been executed when the Phase C source review was
recorded. The Phase D section below supersedes the items subsequently validated
on the active local instance.

- image builds for the modified application, Nginx, reference database or
  teaching database;
- clean installation on a separate Docker engine;
- execution of the bootstrap against an empty PostgreSQL volume;
- migration of the operational ten-container instance;
- public API denial and authenticated API test in deployed containers;
- updated Blackbox readiness path;
- five full player journeys and live NFLOG validation;
- training enable/disable and database reset;
- alert firing/recovery after migration;
- restoration with the new source set and API token.

No independent Docker engine was identified. The available `default` Unix
socket and `desktop-linux` Windows pipe both refer to Docker Desktop. Starting
a second Compose project on either would not provide the required isolation.

## Historical acceptance status before Phase D

| Area | Status |
|---|---|
| C1 protected baseline | Complete |
| C2 source implementation | Static/unit validated; clean deployment pending |
| C3 source implementation | Unit validated; runtime migration pending |
| C4 source implementation | Generator/validator unit validated; player tests pending |
| D full validation | Pending independent engine and migration authorization |
| E publication readiness | Documentation in progress; no push/publication |

## Historical validation limitations before Phase D

- secret scanning is heuristic and requires manual review;
- Compose resolution does not build an image or validate runtime ownership;
- mocked database failures do not replace integration tests;
- the segmentation validator's expected NFLOG format needs a live controlled
  session;
- deterministic SOC data proves repeatability, not learning quality;
- training database capability reduction must be inspected after an actual
  build;
- MIT applies to original project files; transitive image licenses require
  release-time SBOM review.

## Historical next validations before Phase D

On an independent engine: build all images, install from a fresh checkout,
verify bootstrap data and permissions, execute all player missions, reset
training resources and test clean uninstall while retaining volumes.

On the operational instance, only after explicit authorization: perform the
documented backup, migration, updated probes, alert checks and rollback drill.

## Phase D operational validation on 2026-12-07

The owner explicitly authorized backup, controlled migration and validation on
the local AIS Docker Desktop instance. Codex executed the operations.

### Migration and secure mode

| Control | Result |
|---|---|
| Ten reference containers | PASS |
| PostgreSQL data fingerprint | PASS, unchanged |
| Public portal | PASS, HTTP 200 |
| Public employee API | PASS, HTTP 403 |
| Public readiness path | PASS, HTTP 403 |
| Internal API without/bad token | PASS, HTTP 401 |
| Internal API with valid token | PASS, HTTP 200 and five rows |
| Readiness response | PASS, status only |
| Current Blackbox probes | PASS, 4/4 |
| Prometheus targets | PASS, 9/9 |
| Grafana dashboard | PASS, 17 panels |
| Loki service labels | PASS, four services |
| Network hardening | PASS, 23/23 |
| Monitoring backup and SHA-256 | PASS |

All five Grafana rules reached firing state through controlled events:
`WebReconnaissance`, `UnauthorizedNetworkAccess`,
`DatabaseAuthenticationFailure`, `MonitoringServiceDown` and
`ApplicationServiceDown`. Availability alerts recovered after service
restart.

### Player journeys

| Mission | Runtime evidence | Result |
|---|---|---|
| 01 | Unprivileged TCP connect scan and HTTP headers | PASS |
| 02 | robots.txt and three discovered legacy paths | PASS |
| 03 | Two successful markers and three matching NFLOG denials | PASS |
| 04 | Networkless temporary DB, limited role and denied operations | PASS |
| 05 | 400 synthetic events, four correlated IDs and two SHA-256 files | PASS |

Mission 03 reset removed only session metadata. Mission 04 reset changed the
ephemeral container ID and restored four approved records. Mission 05 reset
regenerated byte-identical logs; the result file intentionally remains until
training is disabled because `reset-case` affects synthetic case files only.

The SOC journey exposed a source/runtime mismatch: Python was recommended but
not installed in the player image. The journey remained feasible with standard
Unix tools. Python was then added to the audit Dockerfile, covered by a unit
test, built and verified as Python 3.14 under the player account.

### Return to reference mode and final regression

- `training.py disable --apply`: PASS.
- Temporary training database absent: PASS.
- Nginx and audit labels reference only `compose.yaml`: PASS.
- Training path unavailable in secure mode: PASS, HTTP 404.
- Training response header absent: PASS.
- Python compile and shell syntax: PASS.
- Reference/training Compose resolution: PASS.
- Training/installer tests: PASS, 19 tests.
- Flask authentication/readiness tests: PASS, 10 tests in a read-only,
  networkless container.
- Repository contracts and documentation links: PASS.
- Publication heuristic: PASS, 106 reviewed files and 0 issues.
- Operational verification: PASS, 23/23 and 4/4 current probes.

## Current acceptance status

| Area | Status |
|---|---|
| C1 protected baseline | Complete |
| C2 reproducible source and installer controls | Source/static/unit checks complete; active-instance components built; independent clean installation not executed |
| C3 employee API protection | Complete; migrated and operationally validated |
| C4 professional training extension | Complete; five player journeys, flags, validators and resets validated |
| D operational migration and validation | Complete in the authorized active-instance scope |
| Publication readiness | Documentation and heuristic publication checks complete; local documentation commit complete; no push |

## Definitive executed evidence

The following results were produced by commands actually executed in the stated
scope:

| Evidence | Final result |
|---|---|
| Training/installer unit tests | PASS, 19 tests |
| Flask authentication/readiness unit tests | PASS, 10 tests in a read-only networkless helper |
| Network hardening and public API checks | PASS, 23/23 |
| Current Blackbox probes | PASS, 4/4 |
| Prometheus targets | PASS, 9/9 |
| Grafana dashboard and rules | PASS, 17 panels and 5 rules |
| Functional alert firing/recovery | PASS, all 5 rules |
| Player missions | PASS, 5/5 from intended player contexts |
| Mission reset mechanisms | PASS, session metadata, ephemeral DB and synthetic case |
| Employee API migration | PASS, public denial and authenticated internal access |
| PostgreSQL preservation | PASS, five rows and fingerprint unchanged |
| Return to secure reference mode | PASS, ten containers and no temporary training DB/mounts |
| Repository contracts and local links | PASS |
| Publication candidate review | PASS, 106 files and 0 heuristic issues |

The 19 training tests include the audit-image Python contract added after the
SOC player journey exposed the missing runtime tool. The 10 Flask tests used
the application image only for dependencies and did not access operational
volumes or networks.

## Post-portal access correction

The December 9, 2026 regression review found that local portal traffic and
Blackbox readiness traffic shared the same Nginx-visible SNAT address. The
firewall now uses reserved DMZ alias `172.28.20.253/32` for local-browser
traffic while Blackbox retains `172.28.20.254`. Nginx continues to authorize
only the Blackbox identity for `/health/ready`.

Executed results: local portal HTTP 200, local readiness HTTP 403, local
employee API HTTP 403, Blackbox readiness HTTP 200, four of four current
probes successful, and 24 of 24 network controls successful. The secure mode
was restored after validation.

The Exercise 01 Nmap guidance now uses `-n` because DNS is intentionally
filtered; the option prevents resolver delays without changing DNS policy.

## Tests not executed

- A complete clean installation from a fresh checkout on an independent Docker
  engine.
- Bootstrap and ownership validation against a new empty PostgreSQL volume as
  part of that independent installation.
- A complete uninstall/reinstall cycle retaining volumes on an independent
  engine.
- Off-site backup transfer and restoration.
- A timed end-to-end recovery of the complete infrastructure; the global RTO
  was not measured.
- Internal HTTP transport-encryption validation, because V1 does not implement
  TLS between services.

These omissions do not invalidate the active-instance migration, but they
remain unvalidated release and resilience scenarios.

## Remaining technical limitations

- The independent clean-install workflow is not fully validated.
- Internal service-to-service HTTP is unencrypted.
- Flask and PostgreSQL share the INTERNAL network. Their traffic bypasses the
  inter-zone firewall and depends on SCRAM, `pg_hba.conf` and database grants.
- Backups are local; no off-site copy or complete 3-2-1 strategy was validated.
- The global recovery time was not measured, so the 30-minute RTO is a target.
- Publication and secret checks are heuristic and require manual review.
- Image tags and the Kali package repository do not provide full bit-for-bit
  build reproducibility.
- Release-time SBOM and transitive-license review remain necessary.
