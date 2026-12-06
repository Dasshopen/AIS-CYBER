#!/bin/bash
set -euo pipefail

umask 077

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_DIR"

command -v gpg >/dev/null

test -s .env

TIMESTAMP=$(date -u +%Y%m%dT%H%M%SZ)
DEST="$PROJECT_DIR/backups/secrets/$TIMESTAMP"

mkdir -p "$PROJECT_DIR/backups/secrets"
chmod 700 "$PROJECT_DIR/backups/secrets"
mkdir "$DEST"

trap 'rm -rf -- "$DEST"' EXIT

gpg --pinentry-mode loopback --symmetric \
    --cipher-algo AES256 \
    --output "$DEST/secrets.env.gpg" \
    .env

test -s "$DEST/secrets.env.gpg"

(
    cd "$DEST"
    sha256sum secrets.env.gpg > SHA256SUMS
    sha256sum -c SHA256SUMS
)

trap - EXIT

echo "[PASS] Encrypted secrets backup completed"
ls -lh "$DEST"
