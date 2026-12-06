#!/bin/sh

set -eu

# Apply shared network hardening
/bin/sh /opt/security/network-hardening.sh

# Start PostgreSQL using its official entrypoint
exec /bin/sh /opt/security/drop-capabilities.sh /usr/local/bin/docker-entrypoint.sh "$@"
