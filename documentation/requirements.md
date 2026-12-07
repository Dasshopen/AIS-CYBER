# Aegis Industries secure infrastructure requirements

## 1. Context

Aegis Industries is a fictional industrial engineering SME with approximately
50 employees across executive management, human resources, engineering,
production, finance, and IT and cybersecurity.

The project primarily represents its secured information system. Optional
cybersecurity exercises extend that system without weakening the reference
configuration.

## 2. Objectives

- deploy a reproducible containerized information system;
- separate public, internal, management and administrative resources;
- protect fictional employee records through layered access controls;
- monitor services and collect security events;
- back up and restore data, configuration, secrets and monitoring state;
- support authorized assessments and incident investigations;
- provide evidence and limitations suitable for an AIS professional review.

## 3. Constraints

- open-source technologies where practical;
- local deployment through Docker Compose on Linux or WSL2/Docker Desktop;
- one AIS instance per Docker engine in V1;
- six fixed networks and ten reference containers;
- no public Internet exposure;
- limited SME-scale resources and maintainable controls;
- secure reference mode by default;
- fictional data only.

## 4. Deliverables

- versioned infrastructure and network architecture;
- automated fresh installation and PostgreSQL bootstrap;
- firewall, application and database access controls;
- monitoring dashboard, probes, logs and five alert rules;
- backup, restoration and migration procedures;
- five documented professional training missions;
- security, contribution and publication guidance;
- implementation and validation records.

## 5. Training extension

The lab is not a standalone CTF platform. It provides five beginner-accessible
missions within the Aegis Industries context:

1. authorized external network reconnaissance;
2. review of a forgotten supplier portal resource;
3. technical validation of firewall segmentation;
4. authorization review in a separate networkless PostgreSQL instance;
5. investigation of a deterministic fictional incident.

Each mission includes progressive hints, a separate solution, an original
`AIS{...}` flag, validation and a scoped reset where necessary. Players
manipulate real tools and evidence without Docker or administrator access.

## 6. Security requirements

- keep teaching resources absent from reference mode;
- preserve the six networks, firewall and monitoring chain;
- deny public access to employee records;
- require application and database authentication;
- give teaching PostgreSQL no network or persistent reference volume;
- exclude secrets, logs, backups and runtime evidence from Git;
- keep destructive or host-level actions operator-controlled;
- never modify another Docker project.

## 7. Acceptance criteria

- a fresh authorized installation initializes and starts successfully;
- existing data and secrets are never overwritten by the installer;
- four application probes, 17 dashboard panels and five alert rules remain;
- allowed and denied flows are tested from the player's perspective;
- all five flags are reachable through their documented technical method;
- training reset affects only training resources;
- reference mode exposes no teaching content;
- executed tests and untested claims are clearly distinguished;
- no external publication occurs without authorization.
