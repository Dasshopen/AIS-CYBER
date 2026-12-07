# Backup and Recovery Strategy

## 1. Objectives

- Protect business data and infrastructure configurations.
- Preserve monitoring metrics and security logs.
- Protect application secrets.
- Validate backup integrity and recoverability.
- Reduce data loss and service recovery time.

## 2. Recovery Objectives

| Objective | Target |
|---|---|
| RPO | 24 hours |
| RTO | 30 minutes |

These values are recovery objectives for the fictional company.
The complete infrastructure recovery time has not been measured.

## 3. Backup Scope

| Component | Method |
|---|---|
| PostgreSQL database | pg_dump custom format |
| PostgreSQL roles | pg_dumpall --globals-only |
| Infrastructure configuration | Compressed TAR archive |
| Grafana | Cold volume backup |
| Prometheus | Cold volume backup |
| Loki | Cold volume backup |
| Alloy | Cold volume backup |
| Environment secrets | GPG AES-256 encryption |
| API service token | Separate manual GPG AES-256 encryption |

## 4. Backup Scripts

| Script | Purpose |
|---|---|
| backup-database.sh | Database and global roles |
| backup-configuration.sh | Infrastructure configuration |
| backup-monitoring.sh | Monitoring volumes |
| backup-secrets.sh | Encrypted environment secrets |
| backup-all.sh | Centralized backup execution |
| verify-backups.sh | SHA-256 integrity verification |
| backup-retention.sh | Backup retention management |
| backup-api-token.sh | Manual encrypted API-token backup |

All scripts are located in the tool directory.

## 5. Backup Security

- Backup directories use permissions 0700.
- Backup files use permissions 0600.
- Backups are excluded from Git.
- SHA-256 manifests provide integrity verification.
- Environment secrets are encrypted using GPG AES-256.
- Encryption passphrases are not stored in scripts.
- Monitoring source volumes are mounted read-only.
- Backup helper containers have no network access.
- Centralized backup execution uses flock.

PostgreSQL global backups contain password verifiers
and must be treated as confidential.

The API-token backup is deliberately manual because GnuPG needs an
operator-controlled passphrase. Existing scheduled services are not changed
and do not silently prompt for that passphrase.

## 6. Backup Scheduling

Backups are scheduled using systemd.

| Task | Schedule |
|---|---|
| Infrastructure backup | Daily at 02:00 |
| PostgreSQL log retention check | Daily at 03:00 |
| Secret backup | Manual, after configuration changes |

The backup service runs under the local administrator
account rather than directly as root.

Persistent systemd timers support missed execution recovery.

The centralized backup operation was successfully tested
with an observed duration of approximately eight seconds.

## 7. Backup Retention

The retention script targets seven valid backup sets
per category:

- Database
- Configuration
- Monitoring

Incomplete or invalid backups are reported.

Encrypted secret backups are excluded from automatic cleanup.

Scheduled retention currently operates in dry-run mode.
Automatic deletion is not enabled.

## 8. PostgreSQL Recovery

Database recovery was performed in an isolated container:

- Container: ais-restore-test
- Image: postgres:17-alpine
- Network: none
- Dedicated temporary volume
- No published ports

Recovery procedure:

1. Verify backup checksums.
2. Restore global PostgreSQL roles.
3. Create the target database.
4. Restore the custom-format database backup.
5. Compare restored business data.
6. Verify restored access permissions.

Validation results:

| Control | Result |
|---|---|
| Global roles restored | PASS |
| Five employee records restored | PASS |
| Production and restored data hashes match | PASS |
| Application read access | PASS |
| Application write restriction | PASS |
| SCRAM password verifier preservation | PASS |

The actual SCRAM password authentication was not tested.

## 9. Configuration Recovery

The configuration archive was extracted into a separate
temporary directory.

The restored Docker Compose configuration passed validation
using the existing environment configuration.

Infrastructure, security rules, documentation and tests
matched the corresponding production files.

Scripts created after the backup were naturally absent
from the restored archive.

No production files were overwritten.

## 10. Monitoring Recovery

Four monitoring volumes were restored independently.

| Component | File Integrity | Metadata | Functional Test |
|---|---|---|---|
| Grafana | PASS | PASS | Internal database healthy |
| Prometheus | PASS | PASS | Historical metrics recovered |
| Loki | PASS | PASS | Historical logs recovered |
| Alloy | PASS | PASS | Not performed |

Restored historical data:

- Prometheus: four Blackbox probe metric series.
- Loki: 366 Nginx log entries in the tested time range.

Temporary recovery containers and volumes were removed
after testing.

## 11. Secret Recovery

The encrypted environment backup was decrypted and compared
directly with the original environment file.

Validation result: identical content.

No additional plaintext secret file was created on disk
during the validation.

## 12. Incident Register

### INC-014

Initial post-restoration data comparison script terminated
before displaying its results.

Resolution: execute the database queries and permission
checks separately.

Validation: matching employee data hashes and restored
access restrictions.

The original termination cause was not conclusively identified.

### INC-015

Encrypted backup script terminated because GnuPG
was not installed.

Resolution: install GnuPG and repeat the backup.

Validation: successful AES-256 encryption and decryption.

## 13. Known Limitations

- Backups are stored locally.
- The 3-2-1 backup strategy is not yet implemented.
- Complete infrastructure recovery time is not measured.
- Scheduled tasks depend on WSL2 availability.
- Cold monitoring backups temporarily interrupt monitoring.
- SHA-256 checksums alone do not prove backup authenticity.
- Database and monitoring backups are not encrypted at rest.
- Automatic backup retention deletion is disabled.
- Alloy functional recovery was not tested.
- PostgreSQL authentication was not tested after recovery.
- Host-level systemd configuration requires separate recovery.
- Docker administration access remains highly privileged.
- Incomplete monitoring backups may require manual cleanup.

- The new API-token recovery path has not yet been tested.

## 14. Final Validation

Backup and recovery procedures have been successfully
demonstrated within the tested laboratory scope.

Production data and services were preserved during
isolated recovery tests.

New source files and the API token require a future authorized recovery test.
