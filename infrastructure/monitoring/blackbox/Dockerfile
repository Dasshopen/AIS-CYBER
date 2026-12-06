FROM prom/blackbox-exporter:v0.27.0 AS exporter

FROM debian:stable-slim

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    iproute2 \
    nftables \
    util-linux \
    ca-certificates && \
    rm -rf /var/lib/apt/lists/*

COPY --from=exporter /bin/blackbox_exporter /usr/local/bin/blackbox_exporter

RUN useradd --system --no-create-home --shell /usr/sbin/nologin blackbox

COPY blackbox.yml /etc/blackbox/blackbox.yml
COPY entrypoint.sh /usr/local/bin/entrypoint.sh

RUN chmod 755 /usr/local/bin/entrypoint.sh

EXPOSE 9115

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
