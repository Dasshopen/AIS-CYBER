# SOC and Incident Investigation

**Company:** Aegis Industries. **Difficulty:** Intermediate. **Estimated time:** 45-60 minutes.

## Professional context

The SOC receives a fictional report of unusual portal activity. Determine what happened, what was blocked, and what cannot be concluded.

## Mission and technical objectives

- Search and correlate two timestamped log sources.
- Separate normal activity and unrelated noise from the incident.
- Produce a defensible timeline with evidence references.

## Prerequisites and tools

Basic Linux terminal and TCP/IP concepts. HTTP basics for web missions; SQL basics for exercise 04. Previous exercises are recommended, not mandatory.

Recommended tools: Python standard library, text search and sorting tools.

## Starting conditions

The operator has enabled the approved training resources and opened a non-root player session. Reference infrastructure remains secured. For exercise 04 use the separate database shell; for exercise 05 use the generated case files. No Docker command is required from the player.

Read `manifest.json` and `answer-template.json` first. Submit exactly four evidence IDs: first suspicious web request, successful target-document request, and the two related firewall denials. Express destinations as `IP:port` and timestamps in UTC. Outcome codes: `no_incident`, `document_accessed_internal_connections_blocked`, or `confirmed_database_compromise`. Select the code supported by evidence. Save your submission as `/home/player/answers.json`.

## Authorized scope

Read-only synthetic files in /home/player/case. Do not query or delete production logs.

## Deliverable and flag

An answers.json file and a written conclusion covering facts, uncertainty, impact and corrective actions.

One original flag uses the format `AIS{meaningful_flag_name}`. Discover it through the mission; its value is not supplied here. No score or ranking.

## Validation and reset

Follow the operator instructions in [operations](../../documentation/operations.md). Exercises 01 and 02 use static resources; 03 resets session metadata only; 04 recreates only its temporary database; 05 regenerates only synthetic files. Never reset reference volumes or delete real logs.

## Help and acquired skills

Use [progressive hints](hints.md) only when needed. The separate [solution](solution.md) explains interpretation, frequent mistakes, offensive relevance and defensive controls.

Skills: authorized assessment, evidence collection, least privilege and clear technical reporting. No formal certification competency is claimed.

## Official references

- [Nmap TCP connect scan](https://nmap.org/book/scan-methods-connect-scan.html)
- [Curl manual](https://curl.se/docs/manpage.html)
- [PostgreSQL 17 privileges](https://www.postgresql.org/docs/17/ddl-priv.html)
- [nftables documentation](https://wiki.nftables.org/wiki-nftables/index.php/Main_Page)
- [Loki LogQL](https://grafana.com/docs/loki/latest/query/)
