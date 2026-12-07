#!/bin/bash
set -euo pipefail

umask 077

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_DIR"

TIMESTAMP=$(date -u +%Y%m%dT%H%M%SZ)
DEST="$PROJECT_DIR/backups/configuration/$TIMESTAMP"

mkdir -p "$PROJECT_DIR/backups/configuration"
mkdir "$DEST"

trap 'rm -rf -- "$DEST"' EXIT

echo "[INFO] Starting configuration backup"

tar \
    --exclude='*.bak' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    -czf "$DEST/configuration.tar.gz" \
    compose.yaml \
    infrastructure \
    security \
    documentation \
    exercises \
    training \
    tool \
    tests \
    README.md \
    .gitignore \
    .env.example \
    compose.training.yaml \
    CONTRIBUTING.md \
    SECURITY.md \
    LICENSE \
    THIRD_PARTY_NOTICES.md

echo "[INFO] Validating archive"

tar -tzf "$DEST/configuration.tar.gz" \
    > "$DEST/contents.txt"

(
    cd "$DEST"
    sha256sum configuration.tar.gz contents.txt > SHA256SUMS
    sha256sum -c SHA256SUMS
)

trap - EXIT

echo "[PASS] Configuration backup completed"
echo "[INFO] Backup directory: $DEST"

ls -lh "$DEST"
