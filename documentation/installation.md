# Reproducible installation

## Scope and support

V1 supports one AIS installation per Docker engine. The intended environments
are Linux and Windows 11 with Kali WSL2 plus Docker Desktop. Compatibility may
only be claimed after validation on the named environment.

The installer is for a fresh checkout. It deliberately refuses an existing
AIS deployment, `.env`, logs, volumes, occupied local service ports or
overlapping Docker/host subnet. Use the controlled migration plan for an
existing system.

## Prerequisites

- Docker Engine and Docker Compose;
- Python 3, Git, `tar`, `sha256sum` and `flock`;
- enough space for ten images and five persistent volumes;
- unused Docker subnets `172.28.10.0/24` through `172.28.60.0/24`;
- host addresses `127.0.0.1:3000` and `127.0.0.1:8080` available.

Docker administration is highly privileged. Only the operator runs the
installer. Players never receive that access.

## Fresh installation

```bash
cd /path/to/AIS
python3 tool/aisctl.py install
python3 tool/aisctl.py install --apply
python3 tool/aisctl.py verify
```

The dry command performs prerequisite, ownership and conflict checks. The
applied command:

1. creates `.env` with mode 0600 and generated 256-bit values;
2. creates the API token under the ignored `runtime/secrets` directory;
3. creates new log directories with explicit ownership and modes;
4. validates Compose and builds the local images;
5. prepares ownership on named monitoring volumes;
6. starts the reference services and waits for health checks.

Credentials are not printed. If an installation fails after creating local
state, investigate it; do not delete volumes or rerun blindly.

## Grafana access

Open [http://localhost:3000](http://localhost:3000) and sign in with:

- Username: `ais_admin`
- Password: automatically generated during installation.

Retrieve the generated password locally:

```bash
grep '^GRAFANA_ADMIN_PASSWORD=' .env
```

Never share or commit your generated credentials.

## PostgreSQL bootstrap

For an empty database volume, the official PostgreSQL entrypoint runs
`infrastructure/database/init/10-corporate.sh`. It creates:

- database and administrative identity fixed by the access policy;
- limited `ais_app` role;
- `corporate.employees` schema and table;
- explicit CONNECT, USAGE and SELECT grants;
- 50 fictional employees covering all six departments.

The bootstrap uses SCRAM for local and host initialization. It runs only when
the data directory is empty. Existing PostgreSQL data is never migrated,
reinitialized or supplemented automatically.

## Secrets

`.env.example` documents keys and fixed identifiers but contains no usable
credential. Generated values belong in the ignored `.env`.

The API service token is independent from PostgreSQL credentials. It is
mounted into Flask as a Compose secret file and is never placed in a URL.
After installation, create a manual encrypted copy:

```bash
bash tool/backup-api-token.sh
```

Store its GnuPG passphrase separately. The existing scheduled backup retains
its current behavior and does not prompt for this manual passphrase.

## Start, stop and verify

```bash
python3 tool/aisctl.py start --apply
python3 tool/aisctl.py stop --apply
python3 tool/aisctl.py verify
```

Start and stop do not rebuild services or remove data. Verification executes
the current hardening and application checks.

## Uninstall

```bash
python3 tool/aisctl.py uninstall --apply --confirm-project ais-lab
```

This removes only recognized AIS containers and networks through Compose.
Volumes, logs, backups, `.env` and API tokens are retained. Their removal is
a separate destructive operation that requires an explicit inventory,
backup decision and authorization.

## Optional systemd scheduling

Systemd units are host-specific and not installed by `aisctl.py`. Future
users may adapt documented examples after reviewing absolute paths and WSL2
availability. Existing installed AIS timers must not be changed by project
installation or migration.

The versioned logrotate configuration is a path-independent template. Render
a local candidate without installing it:

```bash
python3 tool/render-host-config.py
python3 tool/render-host-config.py --apply
```

The output is ignored under `runtime/host-config`. Review it before any
separately authorized copy into a host configuration directory.


## Installation limitations

- fixed container names and subnets prevent two instances on one engine;
- images using moving distribution tags require future digest pinning for
  fully deterministic rebuilds;
- Docker image builds require network access to upstream registries;
- clean installation and ownership behavior are not validated until executed
  on an independent engine;
- systemd behavior differs between Linux hosts and WSL2.
