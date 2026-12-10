#!/bin/bash

set -u

FAILED=0
PASSED=0

pass() {
    echo "[PASS] $1"
    PASSED=$((PASSED + 1))
}

fail() {
    echo "[FAIL] $1"
    FAILED=$((FAILED + 1))
}

for SERVICE in audit-workstation dmz-web internal-app database firewall; do

    echo
    echo "========== $SERVICE =========="

    # Check IPv4 and IPv6 default routes
    for FAMILY in -4 -6; do
        if ROUTES=$(docker compose exec -T --user root "$SERVICE" \
            ip "$FAMILY" route show default); then

            if [ -z "$ROUTES" ]; then
                pass "No default route ($FAMILY)"
            else
                fail "Default route detected ($FAMILY)"
            fi

        else
            fail "Unable to inspect routes ($FAMILY)"
        fi
    done

    # Retrieve local firewall rules
    if RULES=$(docker compose exec -T --user root "$SERVICE" \
        nft list table inet audit_filter); then

        # Check DNS filtering
        if echo "$RULES" | grep -q 'udp dport 53.*drop' &&
           echo "$RULES" | grep -q 'tcp dport 53.*drop'; then
            pass "DNS filtering configured"
        else
            fail "Missing DNS filtering rules"
        fi

        # Check Docker gateway filtering
        if echo "$RULES" | grep -q 'ip daddr.*172\.28\.10\.1.*172\.28\.20\.1.*172\.28\.30\.1.*172\.28\.40\.1.*drop'; then
            pass "Docker gateway filtering configured"
        else
            fail "Docker gateway filtering missing"
        fi

    else
        fail "DNS filtering table unavailable"
        fail "Unable to verify Docker gateway filtering"
    fi

done

# Public portal and public API policy (post-migration only).
LOCAL_PORTAL=$(curl -sS -o /dev/null -w '%{http_code}' --max-time 10 http://127.0.0.1:8080/)
LOCAL_READY=$(curl -sS -o /dev/null -w '%{http_code}' --max-time 10 http://127.0.0.1:8080/health/ready)
LOCAL_API=$(curl -sS -o /dev/null -w '%{http_code}' --max-time 10 http://127.0.0.1:8080/api/employees)
if [ "$LOCAL_PORTAL" = 200 ] &&
   [ "$LOCAL_READY" = 403 ] &&
   [ "$LOCAL_API" = 403 ]; then
    pass "Local portal flow separated from monitoring readiness"
else
    fail "Expected local portal/readiness/API statuses 200/403/403; got $LOCAL_PORTAL/$LOCAL_READY/$LOCAL_API"
fi

if docker compose exec -T --user player audit-workstation curl -fsS --max-time 10 http://172.28.20.10/ >/dev/null; then
    pass "Public corporate portal available"
else
    fail "Public portal unavailable"
fi
CODE=$(docker compose exec -T --user player audit-workstation curl -sS -o /dev/null -w '%{http_code}' --max-time 5 http://172.28.20.10/api/employees)
if [ "$CODE" = 403 ]; then
    pass "Employee API not exposed publicly"
else
    fail "Expected HTTP 403 for public employee API"
fi
if python3 tool/check-availability.py; then
    pass "Four application probes successful"
else
    fail "Application availability probe failure"
fi

# Final report
echo
echo "========== FINAL RESULT =========="
echo "Total checks : $((PASSED + FAILED))"
echo "Passed       : $PASSED"
echo "Failed       : $FAILED"

if [ "$FAILED" -eq 0 ]; then
    echo "[PASS] All checks successful"
    exit 0
else
    echo "[FAIL] Some checks failed"
    exit 1
fi
