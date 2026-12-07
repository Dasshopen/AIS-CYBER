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

## Not executed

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

## Acceptance status

| Area | Status |
|---|---|
| C1 protected baseline | Complete |
| C2 source implementation | Static/unit validated; clean deployment pending |
| C3 source implementation | Unit validated; runtime migration pending |
| C4 source implementation | Generator/validator unit validated; player tests pending |
| D full validation | Pending independent engine and migration authorization |
| E publication readiness | Documentation in progress; no push/publication |

## Known validation limitations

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

## Next authorized validations

On an independent engine: build all images, install from a fresh checkout,
verify bootstrap data and permissions, execute all player missions, reset
training resources and test clean uninstall while retaining volumes.

On the operational instance, only after explicit authorization: perform the
documented backup, migration, updated probes, alert checks and rollback drill.
