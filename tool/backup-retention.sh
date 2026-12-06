#!/bin/bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_DIR"

KEEP=7
MODE="${1:---dry-run}"

case "$MODE" in
    --dry-run|--apply) ;;
    *) echo "[FAIL] Invalid mode"; exit 1 ;;
esac

exec 9>backups/.backup.lock
flock -n 9 || {
    echo "[FAIL] Backup operation already running"
    exit 1
}

for CATEGORY in database configuration monitoring; do
    echo "========== $CATEGORY =========="

    COUNT=0

    while IFS= read -r DIR; do
        NAME=$(basename "$DIR")

        [[ "$NAME" =~ ^[0-9]{8}T[0-9]{6}Z$ ]] || continue

        if [ ! -f "$DIR/SHA256SUMS" ]; then
            echo "[WARNING] Incomplete backup: $DIR"
            continue
        fi

        if ! (cd "$DIR" && sha256sum --strict -c SHA256SUMS >/dev/null); then
            echo "[WARNING] Invalid backup: $DIR"
            continue
        fi

        COUNT=$((COUNT + 1))

        if [ "$COUNT" -le "$KEEP" ]; then
            echo "[KEEP] $DIR"
        else
            if [ "$MODE" = "--apply" ]; then
                rm -rf -- "$DIR"
                echo "[DELETED] $DIR"
            else
                echo "[DRY-RUN] Would delete $DIR"
            fi
        fi

    done < <(
        find "backups/$CATEGORY" \
            -mindepth 1 -maxdepth 1 \
            -type d | sort -r
    )
done

echo "[PASS] Backup retention completed"
