# Firewall and Network Segmentation

**Company:** Aegis Industries. **Difficulty:** Easy to intermediate. **Estimated time:** 35-45 minutes.

## Professional context

IT and cybersecurity must demonstrate that an external audit workstation cannot connect directly to internal or monitoring services.

## Mission and technical objectives

- Build an allowed/denied connectivity matrix.
- Correlate real connection attempts with firewall denials.
- Separate segmentation from a general outage.

## Prerequisites and tools

Basic Linux terminal and TCP/IP concepts. HTTP basics for web missions; SQL basics for exercise 04. Previous exercises are recommended, not mandatory.

Recommended tools: Curl with a selected local TCP port, Nmap -sT, operator evidence validator.

## Starting conditions

The operator has enabled the approved training resources and opened a non-root player session. Reference infrastructure remains secured. For exercise 04 use the separate database shell; for exercise 05 use the generated case files. No Docker command is required from the player.

The operator must arm a fresh session. Read `/opt/ais-results/03.json`. Send start and end HTTP markers using query parameters `ais_session=<assigned identifier>&phase=start` and `phase=end`, around the tests. Use the three assigned local ports in this order: Flask, PostgreSQL, Prometheus. Session limit: ten minutes. Do not change the result file.

## Authorized scope

172.28.20.10:80; 172.28.30.10:5000; 172.28.30.20:5432; 172.28.40.10:9090. No firewall changes.

## Deliverable and flag

A connectivity matrix with commands, outcomes, limitations, and the technically validated flag.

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
