#!/bin/bash
set -euo pipefail
[[ "$POSTGRES_USER" == ais_admin && "$POSTGRES_DB" == ais_corporate ]]
: "${APP_DB_PASSWORD:?Application database password required}"
# Disable statement/error text logging for this bootstrap session only.
export PGOPTIONS='-c log_statement=none -c log_min_duration_statement=-1 -c log_min_error_statement=panic'
psql -X -q -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<'SQL'
\getenv app_password APP_DB_PASSWORD
BEGIN;
CREATE ROLE ais_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION PASSWORD :'app_password';
REVOKE ALL ON DATABASE ais_corporate FROM PUBLIC;
GRANT CONNECT ON DATABASE ais_corporate TO ais_app;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
CREATE SCHEMA corporate AUTHORIZATION ais_admin;
REVOKE ALL ON SCHEMA corporate FROM PUBLIC;
GRANT USAGE ON SCHEMA corporate TO ais_app;
CREATE TABLE corporate.employees (
 id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 full_name text NOT NULL,
 department text NOT NULL,
 email text NOT NULL UNIQUE
);
INSERT INTO corporate.employees(full_name,department,email)
SELECT 'Fictional Employee ' || lpad(n::text,2,'0'),
 (ARRAY['Direction','Human Resources','Engineering','Production','Finance','IT and Cybersecurity'])[1+((n-1)%6)],
 'employee' || lpad(n::text,2,'0') || '@aegis.example'
FROM generate_series(1,50) AS n;
GRANT SELECT ON corporate.employees TO ais_app;
CREATE TABLE corporate.bootstrap_version(version integer PRIMARY KEY);
INSERT INTO corporate.bootstrap_version VALUES(1);
COMMIT;
SQL
