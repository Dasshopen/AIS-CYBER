# Operator solution - spoilers

Inspect `curl -i http://172.28.20.10/robots.txt`. The legacy teaching path is discoverable there. Request `/training/legacy/`, then `/training/legacy/suppliers/`. Read each response rather than treating every 200 as a vulnerability.

The archive index links to `/training/legacy/suppliers/qualification-r3.html`. Fetch it with Curl and find `AIS{forgotten_supplier_records_found}`. The procedure contains only fictional supplier process information.

A 404 is a failed resource lookup, 403 is an explicit refusal, and 200 means a representation was returned. `robots.txt` does not protect a resource. Remove obsolete documents or apply genuine authorization; preserve evidence before remediation. The secure configuration has no training mounts and therefore no such archive.

Offensive relevance: inexpensive discovery of neglected content. Defensive relevance: publication inventories, migration checks and data classification.

## Validation limits

Flags are visible to deliberate source readers in this open-source project. They reward learning, not competitive secrecy. Report observed results accurately and preserve evidence.
