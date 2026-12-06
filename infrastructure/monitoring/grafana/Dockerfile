FROM grafana/grafana:12.1.0

USER root

RUN apk add --no-cache nftables setpriv

COPY nftables.conf /etc/grafana-egress.conf
COPY entrypoint.sh /usr/local/bin/ais-entrypoint.sh

RUN chmod 755 /usr/local/bin/ais-entrypoint.sh

ENTRYPOINT ["/usr/local/bin/ais-entrypoint.sh"]
