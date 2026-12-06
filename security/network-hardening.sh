#!/bin/sh

set -eu

echo "[+] Applying network hardening"

# Remove default IPv4 route
if ip route show default | grep -q '^default'; then
    ip route del default
fi

# Remove default IPv6 route
if ip -6 route show default | grep -q '^default'; then
    ip -6 route del default
fi

# Remove previous custom filtering table if present
if nft list table inet audit_filter >/dev/null 2>&1; then
    nft delete table inet audit_filter
fi

# Apply DNS filtering
nft -f - <<'EOF'
table inet audit_filter {
    chain output {
        type filter hook output priority -150;
        policy accept;

        udp dport 53 counter drop
        tcp dport 53 counter drop

        ip daddr { 172.28.10.1, 172.28.20.1, 172.28.30.1, 172.28.40.1, 172.28.50.1, 172.28.60.1 } counter drop
    }
}
EOF

echo "[+] Network hardening completed"
