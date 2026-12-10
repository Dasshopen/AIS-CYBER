#!/bin/sh

set -eu

umask 027

echo "[+] Loading firewall rules"
nft -f /etc/nftables.conf

echo "[+] Applying network hardening"
/bin/sh /opt/security/network-hardening.sh

echo "[+] Configuring the local-portal SNAT identity"
DMZ_DEVICE=$(ip -o -4 route show 172.28.20.0/24 | awk 'NR == 1 {print $3}')
if [ -z "$DMZ_DEVICE" ]; then
    echo "[-] Unable to identify the DMZ interface" >&2
    exit 1
fi
ip address replace 172.28.20.253/32 dev "$DMZ_DEVICE"

echo "[+] Starting NFLOG collector"
exec /usr/sbin/ulogd -c /etc/ulogd.conf
