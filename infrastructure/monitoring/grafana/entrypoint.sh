#!/bin/sh
set -eu

if nft list table inet grafana_egress >/dev/null 2>&1; then
    nft delete table inet grafana_egress
fi

nft -f /etc/grafana-egress.conf

exec setpriv \
    --reuid=472 \
    --regid=0 \
    --clear-groups \
    --bounding-set=-all \
    --inh-caps=-all \
    --ambient-caps=-all \
    --no-new-privs \
    /run.sh "$@"
