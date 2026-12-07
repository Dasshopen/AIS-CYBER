#!/bin/bash
# Optional manual companion; existing backup scripts/timers are not modified.
set -euo pipefail
umask 077
PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_DIR"
command -v gpg >/dev/null
[[ -s runtime/secrets/api-token ]]
DEST="backups/api-token/$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p backups/api-token
mkdir "$DEST"
gpg --pinentry-mode loopback --symmetric --cipher-algo AES256 --output "$DEST/api-token.gpg" runtime/secrets/api-token
(cd "$DEST"; sha256sum api-token.gpg > SHA256SUMS; sha256sum -c SHA256SUMS)
printf 'Encrypted API-token backup completed. Keep its passphrase separately.\n'
