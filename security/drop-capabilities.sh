#!/bin/sh

set -eu

echo "[+] Dropping unnecessary Linux capabilities"

exec setpriv \
    --bounding-set=-net_admin,-net_raw,-mknod \
    --inh-caps=-all \
    --ambient-caps=-all \
    --no-new-privs \
    "$@"
