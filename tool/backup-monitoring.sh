#!/bin/bash
set -euo pipefail

umask 077

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_DIR"

TIMESTAMP=$(date -u +%Y%m%dT%H%M%SZ)
DEST="$PROJECT_DIR/backups/monitoring/$TIMESTAMP"

SERVICES=(grafana alloy prometheus loki)
VOLUMES=(grafana-data alloy-data prometheus-data loki-data)

mkdir -p "$PROJECT_DIR/backups/monitoring"

echo "[INFO] Checking prerequisites"

docker image inspect alpine:3.21 >/dev/null

for VOLUME in "${VOLUMES[@]}"; do
    docker volume inspect "ais-lab_$VOLUME" >/dev/null
done

mkdir "$DEST"

cleanup() {
    STATUS=$?
    trap - EXIT

    echo "[INFO] Restarting monitoring services"

    if ! docker compose start loki prometheus alloy grafana; then
        echo "[FAIL] Monitoring services restart failed"
        STATUS=1
    fi

    if [ "$STATUS" -ne 0 ]; then
        echo "[FAIL] Backup operation incomplete"
    else
        echo "[PASS] Monitoring backup completed"
        echo "[INFO] Backup directory: $DEST"
    fi

    exit "$STATUS"
}

trap cleanup EXIT

echo "[INFO] Stopping monitoring services"

docker compose stop "${SERVICES[@]}"

for VOLUME in "${VOLUMES[@]}"; do
    echo "[INFO] Backing up $VOLUME"

    docker run --rm \
        --network none \
        --security-opt no-new-privileges:true \
        --mount "type=volume,source=ais-lab_$VOLUME,target=/data,readonly" \
        alpine:3.21 \
        tar -czf - -C /data . \
        > "$DEST/$VOLUME.tar.gz"

    tar -tzf "$DEST/$VOLUME.tar.gz" >/dev/null

    echo "[PASS] $VOLUME archived"
done

(
    cd "$DEST"
    sha256sum *.tar.gz > SHA256SUMS
    sha256sum -c SHA256SUMS
)

ls -lh "$DEST"
