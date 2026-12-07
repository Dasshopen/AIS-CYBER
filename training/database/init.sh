#!/bin/bash
set -euo pipefail
export TRAINING_PLAYER_PASSWORD="$(cat "$TRAINING_PASSWORD_FILE")"
psql -X -q -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<'SQL'
\getenv learner_password TRAINING_PLAYER_PASSWORD
BEGIN;
CREATE ROLE training_reader LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION PASSWORD :'learner_password';
REVOKE ALL ON DATABASE aegis_training FROM PUBLIC;
GRANT CONNECT ON DATABASE aegis_training TO training_reader;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
CREATE SCHEMA corporate;
CREATE SCHEMA administration;
CREATE TABLE corporate.departments(id integer PRIMARY KEY,name text);
INSERT INTO corporate.departments VALUES(1,'Engineering'),(2,'Production'),(3,'Finance');
CREATE TABLE corporate.audit_records(department_id integer,sequence integer,reference text,approved boolean);
INSERT INTO corporate.audit_records VALUES
(1,1,'aegis',true),(2,2,'least',true),(3,3,'privilege',true),(1,4,'verified',true),
(3,5,'obsolete',false),(2,6,'unapproved',false);
COMMENT ON TABLE corporate.audit_records IS 'Approved records in sequence form the audit reference; use department names to explain the scope. Format: AIS{words_joined_by_underscores}.';
CREATE TABLE administration.private_notes(note text);
INSERT INTO administration.private_notes VALUES('Fictional administrator-only notes. No real secret.');
GRANT USAGE ON SCHEMA corporate TO training_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA corporate TO training_reader;
COMMIT;
SQL
unset TRAINING_PLAYER_PASSWORD
