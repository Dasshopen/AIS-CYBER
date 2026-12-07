#!/bin/sh

set -e
umask 027

ip route replace 172.28.10.0/24 via 172.28.20.254
ip route replace 172.28.30.0/24 via 172.28.20.254
ip route replace 172.28.40.0/24 via 172.28.20.254


/bin/sh /opt/security/network-hardening.sh

exec /bin/sh /opt/security/drop-capabilities.sh /docker-entrypoint.sh "$@"
