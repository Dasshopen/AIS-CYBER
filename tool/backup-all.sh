#!/bin/bash
set -euo pipefail

umask 077

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_DIR"

exec 9>backups/.backup.lock

if ! flock -n 9; then
    echo "[FAIL] Another backup is already running"
    exit 1
fi

START=$(date +%s)

echo "========== AIS BACKUP =========="

bash tool/backup-database.sh
bash tool/backup-configuration.sh
bash tool/backup-monitoring.sh
bash tool/verify-backups.sh

END=$(date +%s)

echo "========== BACKUP SUMMARY =========="
echo "Duration: $((END - START)) seconds"
echo "[PASS] AIS backup completed"
