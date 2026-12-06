# Secure Infrastructure Project

## 1. Context

A small company needs a secure infrastructure to host
its internal services and web applications.

## 2. Objectives

- Deploy a containerized infrastructure.
- Implement network segmentation.
- Secure systems and services.
- Control network communications.
- Monitor infrastructure availability.
- Implement backup and recovery procedures.
- Perform security assessments.
- Detect and investigate security incidents.

## 3. Constraints

- Open-source technologies where possible.
- Local deployment using Docker Compose.
- Reproducible infrastructure.
- Limited hardware resources.
- Secure configuration.
- Technical documentation.

## 4. Deliverables

- Network architecture.
- IP addressing plan.
- Docker Compose configuration.
- Firewall rules.
- Security policy.
- Backup and recovery procedures.
- Monitoring dashboards.
- Security assessment report.
- Incident response procedures.

## 5. Cybersecurity Training Lab

The infrastructure will provide a local Capture The Flag
(CTF) environment for cybersecurity training.

### Functional requirements

- Deploy the entire lab using Docker Compose.
- Provide five beginner-friendly challenges.
- Implement flags and optional hints.
- Provide challenge documentation and solutions.
- Allow users to reset the lab.
- Provide vulnerable and hardened configurations.

### Security requirements

- Isolate vulnerable services from external networks.
- Use fictional data and credentials.
- Control communications between network zones.
- Monitor and log security events.
- Avoid privileged containers wherever possible.
- Prevent unauthorized access to the host system.

### Acceptance criteria

- The infrastructure starts successfully.
- All five challenges are functional.
- Network isolation is tested.
- Security corrections are validated.
- Backup and recovery procedures are tested.
- Installation and usage are documented.
