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

The corporate portal is published separately on `127.0.0.1:8080`. This
binding belongs to the firewall container, not the DMZ Nginx container.

## 4. Local Corporate Portal Path

The browser path is:

```text
Windows or Kali WSL2 browser
  -> 127.0.0.1:8080 (Docker host-only publication)
  -> firewall container TCP/8080
  -> nftables prerouting DNAT to 172.28.20.10:80
  -> nftables default-deny FORWARD chain
  -> Nginx in the DMZ
```

The dedicated forwarding rule requires conntrack DNAT status and the exact
Nginx destination and port. The firewall assigns secondary DMZ address
`172.28.20.253/32` to the interface that owns `172.28.20.0/24` and uses it
only as the local-browser SNAT identity. Blackbox keeps its existing
`172.28.20.254` SNAT identity. Nginx allows only `.254` on
`/health/ready`, so local-browser requests are denied while the monitoring
probe remains authorized. Both return paths remain inside conntrack. The host
binding is loopback-only and is not an Internet exposure.


## 5. Security Principles

- stateful default-deny inter-zone forwarding;
- external access limited to Nginx TCP/80;
- local browser access limited to firewall-published TCP/8080 and DNAT to Nginx;
- Nginx access to Flask TCP/5000;
- restricted Blackbox HTTP and TCP probes;
- source-specific SNAT limited to the local portal and approved monitoring
  probes;
- no default route and blocked Docker gateways on hardened services;
- NFLOG records denied forwarded traffic subject to rate limiting.

Flask and PostgreSQL share INTERNAL. Their traffic does not traverse the
inter-zone firewall, so SCRAM, `pg_hba.conf` and table grants are required
independent controls.

## 6. Network Validation

The fresh installer checks existing Docker networks and host routes for overlap
before creating any AIS resource. An existing AIS deployment causes the
installer to refuse rather than guess ownership.

The Phase D deployment passed all 23 controls in the current hardening script.
Portal validation additionally confirmed HTTP 200 from Windows and Kali WSL2,
non-zero nftables DNAT, FORWARD and SNAT counters, public API denial, and four
successful Blackbox probes.

The post-portal correction added a dedicated local-flow readiness denial and
raised the current hardening suite to 24 controls. Actual results were 24/24,
with local statuses 200/403/403 for portal/readiness/API, Blackbox readiness
HTTP 200 and all four probes successful.

Secure Mode and Training Mode returned identical portal and stylesheet
SHA-256 values. Secure Mode returned 404 for the training paths and exposed no
training header. Training Mode restored the existing paths, hints, headers and
flags without changing the six-network topology.

## 7. Training

Web training resources use the existing DMZ service and firewall path. The
training override adds no network or firewall rule. Exercise 03 validates real
Nginx markers
and NFLOG denials from the audit workstation.

The optional PostgreSQL teaching container uses `network_mode: none`, has no
published port and stores its database in tmpfs. Players reach it only through
an operator-opened shell inside that container.
