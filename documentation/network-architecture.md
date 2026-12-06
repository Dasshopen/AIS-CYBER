# Network Architecture

## 1. Overview

The infrastructure is divided into four network zones
to isolate services and control network communications.

## 2. IP Addressing Plan

| Zone | Subnet | Firewall IP |
|------|--------|-------------|
| EXTERNAL | 172.28.10.0/24 | 172.28.10.254 |
| DMZ | 172.28.20.0/24 | 172.28.20.254 |
| INTERNAL | 172.28.30.0/24 | 172.28.30.254 |
| MANAGEMENT | 172.28.40.0/24 | 172.28.40.254 |

## 3. Network Zones

- EXTERNAL: External network and security assessment.
- DMZ: Public-facing services.
- INTERNAL: Internal applications and databases.
- MANAGEMENT: Administration and monitoring.

## 4. Security Principles

- Network segmentation.
- Default deny policy.
- Least privilege.
- Controlled inter-zone communications.
- Network traffic monitoring.

## 5. Network Validation

Existing Docker networks and WSL2 routing tables
were checked for subnet conflicts.

No overlapping subnets were identified.
