#!/bin/sh

set -eu

echo "[+] Configuring monitoring routes"

ip route replace 172.28.20.0/24 via 172.28.60.254
ip route replace 172.28.30.0/24 via 172.28.60.254

echo "[+] Applying network hardening"

/bin/sh /opt/security/network-hardening.sh

echo "[+] Starting Blackbox Exporter"

exec /bin/sh /opt/security/drop-capabilities.sh \
    setpriv \
    --reuid=blackbox \
    --regid=blackbox \
    --clear-groups \
    /usr/local/bin/blackbox_exporter \
    --config.file=/etc/blackbox/blackbox.yml \
    --web.listen-address=0.0.0.0:9115
