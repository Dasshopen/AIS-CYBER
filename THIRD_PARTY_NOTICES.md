# Third-party components

The repository's original source and documentation use the MIT License.
Referenced container images, packages and libraries remain governed by their
own licenses. The project does not relicense or claim ownership of them.

| Component used by AIS | Version/reference | Upstream license |
|---|---|---|
| PostgreSQL image/server | 17 Alpine | PostgreSQL License |
| Nginx image/server | stable Alpine | 2-clause BSD |
| Python image/runtime | 3.12 slim | PSF and bundled component licenses |
| Flask | 3.1.3 | BSD-3-Clause |
| Gunicorn | 27.0.1 | MIT |
| psycopg2-binary | 2.9.13 | LGPL-3.0-or-later with stated exception |
| Prometheus | 3.5.0 | Apache-2.0 |
| Blackbox Exporter | 0.27.0 | Apache-2.0 |
| Grafana | 12.1.0 | AGPL-3.0-only |
| Loki | 3.5.0 | AGPL-3.0-only with upstream exceptions |
| Grafana Alloy | 1.10.0 | Apache-2.0 |
| Kali Linux image | rolling | Multiple upstream licenses |
| Debian / Alpine packages | image-dependent | Multiple upstream licenses |
| nftables / ulogd2 | distribution packages | Upstream GPL-family terms |

Authoritative license information:

- PostgreSQL: https://www.postgresql.org/about/licence/
- Nginx: https://nginx.org/LICENSE
- Python: https://docs.python.org/3/license.html
- Flask: https://github.com/pallets/flask/blob/3.1.3/LICENSE.txt
- Gunicorn: https://github.com/benoitc/gunicorn/blob/27.0.1/LICENSE
- Psycopg: https://www.psycopg.org/docs/license.html
- Prometheus: https://github.com/prometheus/prometheus/blob/v3.5.0/LICENSE
- Blackbox Exporter:
  https://github.com/prometheus/blackbox_exporter/blob/v0.27.0/LICENSE
- Grafana: https://github.com/grafana/grafana/blob/v12.1.0/LICENSE
- Loki: https://github.com/grafana/loki/blob/v3.5.0/LICENSING.md
- Alloy: https://github.com/grafana/alloy/blob/v1.10.0/LICENSE

This inventory covers direct components known at the time of writing. Container
images include transitive packages. Before publishing a release that
redistributes images or binaries, generate and review image SBOMs and preserve
all required notices. The first GitHub release is intended to distribute
source files and Docker build references, not prebuilt images.
