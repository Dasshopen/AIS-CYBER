# Operations and training lifecycle

## Reference mode

`compose.yaml` is the secured default. It contains the six reference
networks, ten services and no exercise content.

```bash
python3 tool/aisctl.py preflight
python3 tool/aisctl.py verify
```

The preflight identifies prerequisites and checks that AIS names belong to
this checkout. Verification does not install or migrate the project.

## Training preparation

The operator first generates the deterministic SOC case and result
directories:

```bash
python3 tool/training.py prepare --apply
```

This writes only ignored files under `runtime/training`. It does not change
live logs or reference volumes.

## Enable web missions

```bash
python3 tool/training.py enable --apply
```

This applies `compose.training.yaml` and may recreate only Nginx and the
audit workstation to attach read-only teaching resources. It is therefore a
controlled runtime change and needs the operator's authorization and a short
service window.

Open the non-root player shell:

```bash
python3 tool/training.py shell
```

Exercise 01 and 02 resources are static. Exercise 03 requires an operator
session:

```bash
python3 tool/training.py start-03
# player performs the documented tests
python3 tool/training.py validate-03
```

Validation correlates successful Nginx markers and three matching NFLOG
denials. A timeout alone cannot release the flag. Session metadata expires
after ten minutes. To discard only that metadata:

```bash
python3 tool/training.py reset-session --apply
```

Real logs are never cleared by the reset.

## Database mission

```bash
python3 tool/training.py database-start --apply
python3 tool/training.py database-shell
```

The extra container has no network and no persistent volume. It generates an
administrator password inside an operator-only directory and gives the player
only the limited account's `.pgpass`.

Reset discards only the temporary training database:

```bash
python3 tool/training.py database-reset --apply
```

The command displays the destructive scope in its help and output. It does not
address the reference PostgreSQL volume.

## SOC mission

The player reads `/home/player/case`, copies the answer template to
`/home/player/answers.json`, performs the investigation and writes a
conclusion. The operator validates fixed facts:

```bash
python3 tool/training.py validate-05
```

The conclusion still requires human review. Regenerate the same 400 fictional
events and checksum manifest with:

```bash
python3 tool/training.py reset-case --apply
```

## Return to reference mode

```bash
python3 tool/training.py disable --apply
python3 tool/aisctl.py verify
```

Disable recreates Nginx and the audit workstation from the reference Compose
configuration, then removes only the optional ephemeral training-database
container. Its temporary exercise data is discarded. It does not remove or
address reference volumes. Because it changes running services, schedule and
authorize it like enable.

## Backups

Existing backup commands remain:

```bash
bash tool/backup-all.sh
bash tool/verify-backups.sh
bash tool/backup-retention.sh --dry-run
```

`backup-all.sh` temporarily stops monitoring services for cold volume
archives. Run it only in an authorized window. The API token has a separate
manual encrypted backup because GnuPG requires an operator-controlled
passphrase.

Never use Docker-wide prune commands. Restrict every operation to resources
owned by Compose project `ais-lab`.
