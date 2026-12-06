#!/bin/sh

set -eu

umask 027

echo "[+] Loading firewall rules"
nft -f /etc/nftables.conf

echo "[+] Applying network hardening"
/bin/sh /opt/security/network-hardening.sh

echo "[+] Starting NFLOG collector"
exec /usr/sbin/ulogd -c /etc/ulogd.conf
