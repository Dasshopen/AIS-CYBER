# Operator solution - spoilers

Run `ip route` to understand the audit path. `nmap -sT -Pn -n -p 1-10000 172.28.20.10` uses ordinary TCP connections and disables DNS resolution, so it works without raw-socket privileges or delays from the intentionally filtered DNS path. Expect HTTP on TCP/80; filtered ports are not proof that no service exists elsewhere.

Use `curl -sSI http://172.28.20.10/` to inspect HTTP metadata. The training-only audit header contains `AIS{aegis_perimeter_mapped_with_evidence}`. `server_tokens off` intentionally limits version disclosure; report Nginx only when supported by the observed response, and do not claim a precise version from a guess.

Common errors: using a privileged SYN scan, interpreting filtered as closed, or reporting the host's Docker management ports. Offensive relevance: understand exposed services. Defensive relevance: verify the approved perimeter and reduce unnecessary information exposure.

## Validation limits

Flags are visible to deliberate source readers in this open-source project. They reward learning, not competitive secrecy. Report observed results accurately and preserve evidence.
