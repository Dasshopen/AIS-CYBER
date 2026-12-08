FROM kalilinux/kali-rolling

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    iproute2 \
    iputils-ping \
    python3 \
    nmap \
    curl \
    dnsutils \
    tcpdump \
    netcat-openbsd \
    nftables && \
    rm -rf /var/lib/apt/lists/*

RUN useradd -m -s /bin/bash player

COPY nftables.conf /etc/nftables.conf

COPY entrypoint.sh /usr/local/bin/entrypoint.sh

RUN chmod 755 /usr/local/bin/entrypoint.sh

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]

CMD ["sleep", "infinity"]

