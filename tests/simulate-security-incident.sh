#!/bin/bash

echo "========== WEB RECONNAISSANCE =========="

for RESOURCE in admin login backup config test; do
    docker compose exec -T --user player audit-workstation \
        curl -sS -o /dev/null \
        -w "HTTP %{http_code}\n" \
        --max-time 3 \
        "http://172.28.20.10/$RESOURCE"
done

echo
echo "========== UNAUTHORIZED NETWORK ACCESS =========="

docker compose exec -T --user player audit-workstation \
    curl --connect-timeout 2 --max-time 3 \
    http://172.28.30.10:5000

echo
echo "========== DATABASE AUTHENTICATION FAILURES =========="

for ATTEMPT in 1 2 3; do
    docker compose exec -T database \
        env PGPASSWORD=invalid_test_password \
        psql -w -h 127.0.0.1 \
        -U ais_admin -d ais_corporate \
        -c "SELECT 1;"
done

echo
echo "========== APPLICATION AVAILABILITY =========="

docker compose exec -T --user player audit-workstation \
    curl -fsS --max-time 5 \
    http://172.28.20.10/api/employees

echo
echo "========== SIMULATION COMPLETED =========="
