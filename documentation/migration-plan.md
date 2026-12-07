# Controlled migration and rollback plan

## Status

This is a prepared procedure, not an executed validation. Running it changes
the operational AIS instance and therefore requires explicit authorization,
a maintenance window and a verified backup.

The migration closes the public employee API and changes the application
Blackbox target. It rebuilds or recreates only Flask, Nginx and Prometheus.
PostgreSQL data and the six network definitions are not changed.

## Preconditions

1. Working tree clean and all source changes locally committed.
2. Ten reference containers healthy.
3. Existing 21/21 hardening result captured as pre-migration evidence.
4. Sufficient disk space and current image IDs recorded.
5. No training session active.
6. Authorized backup window.

Record without exposing secrets:

```bash
git rev-parse HEAD
docker ps --filter label=com.docker.compose.project=ais-lab
docker image inspect ais-internal-app:1.0 ais-dmz-web:1.0 \
  --format '{{.RepoTags}} {{.Id}}'
```

## Backup

```bash
bash tool/backup-all.sh
bash tool/verify-backups.sh
```

`backup-all.sh` stops monitoring temporarily for cold-volume copies. Confirm
that all four monitoring services restarted and that no invalid backup set is
reported.

## Prepare new secret

```bash
python3 tool/aisctl.py prepare-upgrade
python3 tool/aisctl.py prepare-upgrade --apply
bash tool/backup-api-token.sh
```

The command creates only a missing API-token file. It preserves `.env`,
containers and volumes. The manual encrypted backup requires an
operator-controlled GnuPG passphrase.

## Build before service change

```bash
docker compose build internal-app dmz-web
```

If either build fails, stop. The current containers continue using their
existing images.

## Apply the authorized migration

```bash
docker compose up -d --no-deps internal-app dmz-web
docker compose up -d --no-deps --force-recreate prometheus
```

Do not include `database`, `firewall` or unrelated monitoring services in
these commands.

## Validate

```bash
docker compose ps
python3 tool/aisctl.py verify
python3 tool/check-availability.py
```

Also verify:

- public `/api/employees` returns 403 from the player;
- direct Flask `/employees` without a token returns 401;
- `/health/ready` succeeds through the Blackbox path;
- four `probe_success` series are 1;
- dashboard still has 17 panels and the five rules are provisioned;
- Loki receives new Nginx, Flask, PostgreSQL and firewall events;
- the current hardening test total is recorded rather than reusing 21/21.

## Rollback

If validation fails:

1. Capture the failure and current service logs.
2. Keep PostgreSQL and its volume running.
3. Switch source to the recorded pre-migration baseline commit in a clean
   worktree.
4. Rebuild only `internal-app` and `dmz-web`.
5. Recreate those two services and Prometheus from the baseline configuration.
6. Execute the baseline 21-control test and four original probes.
7. Return to the implementation commit only after diagnosing the failure.

Example source rollback, only after confirming a clean tree:

```bash
git switch --detach f78d4b4
docker compose build internal-app dmz-web
docker compose up -d --no-deps internal-app dmz-web
docker compose up -d --no-deps --force-recreate prometheus
bash tests/check-network-hardening.sh
```

The ignored `.env`, backups, logs, volumes and prepared API token remain.
Never use `docker compose down -v`, global prune commands or Git destructive
reset as rollback tools.

## Evidence

Record authorization, timestamps, backup manifests, before/after image IDs,
commands, actual return codes, probe values, alert state, incidents and
residual limitations. Distinguish operator actions from Codex source changes.
