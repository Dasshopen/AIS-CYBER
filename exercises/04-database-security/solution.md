# Operator solution - spoilers

The operator starts the optional database and opens a player shell. Connect with `psql -h /var/run/postgresql -U training_reader -d aegis_training`. Your own `.pgpass` supplies only the limited account's password.

Inspect `\dn`, `\dt corporate.*`, `\dp corporate.*` and `\d+ corporate.audit_records`. Run `SELECT current_user;` and inspect your role using `\du`.

Use `SELECT d.name,r.sequence,r.reference FROM corporate.audit_records r JOIN corporate.departments d ON d.id=r.department_id WHERE r.approved ORDER BY r.sequence;`. This links the reference to its business department and excludes unapproved records.

Reconstruct the flag with `SELECT 'AIS{' || string_agg(r.reference,'_' ORDER BY r.sequence) || '}' FROM corporate.audit_records r JOIN corporate.departments d ON d.id=r.department_id WHERE r.approved;`. It returns `AIS{aegis_least_privilege_verified}`.

Demonstrate denial using `UPDATE corporate.departments SET name=name WHERE false;`, `SELECT * FROM administration.private_notes;`, and `CREATE ROLE unauthorized_role;`. The UPDATE changes no row even if a defect granted access, but it still requires UPDATE privilege. Do not execute destructive write tests.

A read-only role is defined by privileges, not merely by naming it reader or relying on a session default. The learner is not an owner or a member of privileged server roles. Offensive relevance: understand accessible data. Defensive relevance: test authorization with the actual application role.

The operator resets the dedicated ephemeral container only. Check own credentials are accessible but `/run/private/admin`, the server process environment and Docker sockets are not.

## Validation limits

Flags are visible to deliberate source readers in this open-source project. They reward learning, not competitive secrecy. Report observed results accurately and preserve evidence.
