# Network Architecture

## 1. Overview

The secured reference infrastructure uses six Docker bridge networks. These
networks, addresses and the ten reference containers remain unchanged by the
training extension.

## 2. IP Addressing Plan

| Zone | Subnet | Firewall IP |
|------|--------|-------------|
| EXTERNAL | 172.28.10.0/24 | 172.28.10.254 |
| DMZ | 172.28.20.0/24 | 172.28.20.254 |
| INTERNAL | 172.28.30.0/24 | 172.28.30.254 |
| MANAGEMENT | 172.28.40.0/24 | 172.28.40.254 |
| ADMIN-ACCESS | 172.28.50.0/24 | Not connected |
| MONITORING-TRANSIT | 172.28.60.0/24 | 172.28.60.254 |

## 3. Network Zones

- EXTERNAL: non-root authorized audit workstation;
- DMZ: public Nginx corporate portal;
- INTERNAL: Flask employee-directory service and PostgreSQL;
- MANAGEMENT: internal monitoring services;
- ADMIN-ACCESS: localhost-published Grafana administrative path;
- MONITORING-TRANSIT: Blackbox probes routed through the firewall.

MANAGEMENT uses Docker `internal: true`. Grafana is attached to
ADMIN-ACCESS and publishes only `127.0.0.1:3000`. Blackbox is dual-homed on
MANAGEMENT and MONITORING-TRANSIT.

## 4. Security Principles

- stateful default-deny inter-zone forwarding;
- external access limited to Nginx TCP/80;
- Nginx access to Flask TCP/5000;
- restricted Blackbox HTTP and TCP probes;
- SNAT limited to approved monitoring probes;
- no default route and blocked Docker gateways on hardened services;
- NFLOG records denied forwarded traffic subject to rate limiting.

Flask and PostgreSQL share INTERNAL. Their traffic does not traverse the
inter-zone firewall, so SCRAM, `pg_hba.conf` and table grants are required
independent controls.

## 5. Network Validation

The fresh installer checks existing Docker networks and host routes for overlap
before creating any AIS resource. An existing AIS deployment causes the
installer to refuse rather than guess ownership.

The pre-implementation deployment passed its 21-control hardening script.
After migration the revised test adds public API denial and four-probe
verification, so its actual new total must be recorded instead of reusing
21/21.

## 6. Training

Web training resources use the existing DMZ service and firewall path. No
network or firewall rule is added. Exercise 03 validates real Nginx markers
and NFLOG denials from the audit workstation.

The optional PostgreSQL teaching container uses `network_mode: none`, has no
published port and stores its database in tmpfs. Players reach it only through
an operator-opened shell inside that container.
