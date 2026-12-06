FROM debian:stable-slim

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    nftables \
    iproute2 \
    iputils-ping \
    tcpdump \
    ulogd2 && \
    rm -rf /var/lib/apt/lists/*

COPY nftables.conf /etc/nftables.conf
COPY ulogd.conf /etc/ulogd.conf
COPY entrypoint.sh /usr/local/bin/entrypoint.sh

RUN chmod 755 /usr/local/bin/entrypoint.sh

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
