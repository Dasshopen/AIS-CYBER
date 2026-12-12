# Aegis Industries Cyber Range

Local Docker lab built for the Administrateur d'infrastructures sécurisées
(AIS) qualification. It models the network of a fictional company with a
segmented DMZ, an internal Flask/PostgreSQL application, firewall filtering,
monitoring and backups.

## Run locally

Requires Linux or WSL2, Docker Engine with Docker Compose, Python 3, Git,
`tar`, `sha256sum` and `flock`. Use a fresh checkout with ports 3000 and 8080
available.

```bash
git clone https://github.com/Dasshopen/AIS-CYBER.git
cd AIS-CYBER
python3 tool/aisctl.py install
python3 tool/aisctl.py install --apply
python3 tool/aisctl.py verify
python3 aegis.py
```

- [Corporate portal](http://localhost:8080)
- [Grafana](http://localhost:3000) — username `ais_admin`, generated password
  stored in the local `.env` file
- [Optional training missions](exercises/README.md)

Validated on the existing local deployment. A fresh install on an independent
Docker engine remains unverified. Internal HTTP is unencrypted.

## Optional AWS deployment

For the validated AWS deployment using Terraform, EC2, Docker Compose and Systems Manager, see the [AWS deployment guide](cloud/terraform/README.md).


[MIT license](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md)
