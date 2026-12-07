# Hidden Corporate Portal

**Company:** Aegis Industries. **Difficulty:** Easy. **Estimated time:** 25-35 minutes.

## Professional context

A supplier portal migration may have left an obsolete engineering qualification procedure publicly discoverable.

## Mission and technical objectives

- Examine HTTP status codes and discovery hints.
- Enumerate a small, authorized web scope.
- Find the legacy supplier procedure and explain the exposure.

## Prerequisites and tools

Basic Linux terminal and TCP/IP concepts. HTTP basics for web missions; SQL basics for exercise 04. Previous exercises are recommended, not mandatory.

Recommended tools: Curl, optional browser, a small wordlist.

## Starting conditions

The operator has enabled the approved training resources and opened a non-root player session. Reference infrastructure remains secured. For exercise 04 use the separate database shell; for exercise 05 use the generated case files. No Docker command is required from the player.

## Authorized scope

Only http://172.28.20.10/ and its teaching resources. No brute force, denial of service or external targets.

## Deliverable and flag

The document path, discovery sequence, HTTP status, flag and a remediation recommendation.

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
