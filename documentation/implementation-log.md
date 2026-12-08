# Implementation register

## C1 - Preserve the pre-existing infrastructure

Performed by Codex with the owner's explicit authorization, 2026-12-06.
- 05c8927: exclusion rules only (new Codex contribution).
- f78d4b4: unchanged import of 53 pre-existing files; project-owner work, not new Codex implementation.
- 54 baseline candidates inspected; current .env password values and selected private-key/token/SCRAM patterns checked without printing values. Reachable Git blobs checked.
- Index paths and contents checked explicitly; no global git add and no push.
- Two original blank-at-EOF warnings preserved rather than editing baseline sources.
- No running service, volume, host setting or installed timer changed.
- Secret search is heuristic, not a proof of absence of every possible credential.

## C2 - Reproducible installation (source implementation)

Business need: reconstruct Aegis Industries without the owner's absolute paths or manual SQL preparation.
Sources: .env.example, compose.yaml, database bootstrap, pinned application requirements, tool/aisctl.py.
Commands: read deployed importlib.metadata versions; write sources atomically; static and unit results recorded in validation.md.
New installation only: installer refuses existing .env, containers, volumes and overlapping subnets. No automatic migration or volume deletion.
Existing backup scripts and installed systemd services remain unchanged. V1 supports one AIS instance per Docker engine.
Docker contexts available: default Unix socket and desktop-linux Windows pipe, both Docker Desktop endpoints; no independent test engine established.
Clean builds, PostgreSQL initialization and actual ownership behavior must be validated on an independent engine before claiming installation works.

## C3 - Employee API protection (source implementation)

Business need: prevent public access to fictional employee records while
retaining end-to-end availability monitoring.

- Flask `/employees` requires a separate file-mounted bearer token.
- Nginx returns 403 for public `/api` paths.
- `/health/ready` tests the real application SELECT permission but returns
  status only and is limited to the firewall's Blackbox SNAT address.
- Prometheus, security tests and incident simulation reference the new paths.
- Flask unit tests passed 10/10 in a read-only, networkless helper container.

No active service was rebuilt or reloaded. Runtime migration and probe
validation remain pending explicit authorization.

## C4 - Professional training extension (source implementation)

Business need: beginner-accessible assessment and investigation missions
within Aegis Industries without weakening reference mode.

- Five exercise packs, progressive hints and separate solutions.
- Read-only web teaching resources and a networkless temporary PostgreSQL
  service in optional Compose configuration.
- Deterministic 400-event SOC case with checksums and unrelated noise.
- Segmentation validator requires real Nginx markers and matching NFLOG fields.
- Training and installer unit tests passed 17/17.

No training mount or database was activated. Full player journeys, live NFLOG
format, image build and database capability inspection remain pending.

## D - Controlled migration and operational validation

Performed by Codex with explicit owner authorization on 2026-12-07.

- Captured the ten-container baseline, probes, targets, dashboard, alert rules,
  logs, database fingerprint and current image references.
- Created protected pre-migration, database, configuration and monitoring
  backups; verified SHA-256 integrity and preserved rollback images.
- Generated a separate application token without overwriting existing secrets.
- Built and recreated Flask and Nginx; recreated Prometheus with the readiness
  probe. No reference volume was deleted and PostgreSQL was not reset.
- Validated public denial, internal token behavior, readiness, least privilege,
  four probes, nine targets, 17 panels, four log services, NFLOG and 23 network
  controls.
- Triggered and recovered all five Grafana alerts using controlled local events.

The first cold-backup restart encountered a stale Docker Desktop WSL bind-mount
identifier for Loki. The four monitoring containers were recreated with their
existing volumes. A later cold monitoring backup completed and restarted all
services successfully.

`tool/check-availability.py` was corrected to match the four current
service/instance pairs so retained Prometheus series cannot create a migration
false positive.

Training mode was enabled and every mission was completed from the intended
player context. Segmentation validation used real Nginx markers and matching
NFLOG fields. The temporary database had network `none`, no persistent mount,
and denied write/private/admin operations. The SOC case regenerated with the
same checksums.

The SOC documentation recommended Python, but the audit image lacked it.
`python3` was added to the audit Dockerfile with a contract test. The image
was rebuilt and the audit container recreated in reference mode.
