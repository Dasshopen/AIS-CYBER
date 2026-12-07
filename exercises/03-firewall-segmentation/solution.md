# Operator solution - spoilers

The operator arms a session with `python3 tool/training.py start-03`. As player, read `cat /opt/ais-results/03.json`. Use its session identifier and the three assigned source ports in the listed destination order.

Send `curl 'http://172.28.20.10/?ais_session=SESSION&phase=start'`, replacing SESSION. This successful request anchors the window to the actual audit source.

Test `curl --local-port PORT1 --connect-timeout 2 --max-time 3 http://172.28.30.10:5000/`, then the database with `curl --local-port PORT2 --connect-timeout 2 --max-time 3 telnet://172.28.30.20:5432`, then Prometheus using PORT3 and `http://172.28.40.10:9090/`. Replace each PORT value with the assigned value. These tests are expected to time out; a timeout alone is not proof of filtering.

Finish with `curl 'http://172.28.20.10/?ais_session=SESSION&phase=end'`. The operator executes `python3 tool/training.py validate-03`. Only real successful markers plus the three matching NFLOG denials release `AIS{aegis_zones_enforced_in_practice}` into the read-only result file.

If no event arrives, investigate collector health or rate limiting. Rotation, truncation or expiration produces an inconclusive result, not a fabricated success. Reset only session metadata using `reset-session --apply`; never clear actual logs.

Limits: one player at a time; an operator controls Docker and the source. Same-subnet application/database traffic is outside the interzone firewall path. Offensive relevance: map access constraints. Defensive relevance: demonstrate effective policy with corroborating evidence.

## Validation limits

Flags are visible to deliberate source readers in this open-source project. They reward learning, not competitive secrecy. Report observed results accurately and preserve evidence.
