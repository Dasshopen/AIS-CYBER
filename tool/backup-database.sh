#!/bin/bash
set -euo pipefail

umask 077

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_DIR"

TIMESTAMP=$(date -u +%Y%m%dT%H%M%SZ)
BACKUP_DIR="$PROJECT_DIR/backups/database"
DEST="$BACKUP_DIR/$TIMESTAMP"

mkdir -p "$BACKUP_DIR"
mkdir "$DEST"

trap 'rm -rf -- "$DEST"' EXIT

echo "[INFO] Starting PostgreSQL backup"

docker compose exec -T database sh -c '
    PGPASSWORD="$POSTGRES_PASSWORD" pg_dump \
        -w \
        -U "$POSTGRES_USER" \
        -d "$POSTGRES_DB" \
        --format=custom
' > "$DEST/database.dump"

docker compose exec -T database sh -c '
    PGPASSWORD="$POSTGRES_PASSWORD" pg_dumpall \
        -w \
        -U "$POSTGRES_USER" \
        --globals-only
' > "$DEST/globals.sql"

echo "[INFO] Validating backup files"

test -s "$DEST/database.dump"
test -s "$DEST/globals.sql"

docker compose exec -T database \
    pg_restore --list \
    < "$DEST/database.dump" \
    > "$DEST/contents.txt"

(
    cd "$DEST"
    sha256sum database.dump globals.sql contents.txt > SHA256SUMS
    sha256sum -c SHA256SUMS
)

trap - EXIT

echo "[PASS] PostgreSQL backup completed"
echo "[INFO] Backup directory: $DEST"

ls -lh "$DEST"
