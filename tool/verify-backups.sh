#!/bin/bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_DIR"

PASSED=0
FAILED=0

while IFS= read -r -d '' MANIFEST; do
    DIRECTORY=$(dirname "$MANIFEST")

    echo
    echo "========== $DIRECTORY =========="

    if (cd "$DIRECTORY" && sha256sum --strict -c SHA256SUMS); then
        PASSED=$((PASSED + 1))
    else
        FAILED=$((FAILED + 1))
    fi

done < <(find backups -type f -name SHA256SUMS -print0)

echo
echo "========== BACKUP VERIFICATION =========="
echo "Valid backup sets: $PASSED"
echo "Invalid backup sets: $FAILED"

if [ "$FAILED" -ne 0 ] || [ "$PASSED" -eq 0 ]; then
    echo "[FAIL] Backup verification failed"
    exit 1
fi

echo "[PASS] All discovered backup sets passed integrity checks"
