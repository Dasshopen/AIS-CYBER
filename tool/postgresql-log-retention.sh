#!/bin/bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_DIR"

ACTIVE_LOG=$(docker exec ais-database sh -c '
    PGPASSWORD="$POSTGRES_PASSWORD" psql \
        -X -w -U "$POSTGRES_USER" \
        -d "$POSTGRES_DB" \
        -Atc "SELECT pg_current_logfile();"
')

if [[ ! "$ACTIVE_LOG" =~ ^/var/log/ais/postgresql-[0-9]{4}-[0-9]{2}-[0-9]{2}\.log$ ]]; then
    echo "[FAIL] Unable to identify active PostgreSQL log"
    exit 1
fi

ACTIVE_FILE=$(basename "$ACTIVE_LOG")

echo "[INFO] Active log: $ACTIVE_FILE"

case "${1:---dry-run}" in
    --dry-run)
        echo "[INFO] Files eligible for deletion:"
        ACTION=(-print)
        ;;
    --apply)
        ACTION=(-print -delete)
        ;;
    *)
        echo "[FAIL] Unknown argument"
        exit 1
        ;;
esac

find "$PROJECT_DIR/logs/postgresql" \
    -maxdepth 1 \
    -type f \
    -name 'postgresql-????-??-??.log' \
    ! -name "$ACTIVE_FILE" \
    -mmin +10080 \
    "${ACTION[@]}"

echo "[PASS] PostgreSQL retention check completed"
