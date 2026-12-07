FROM postgres:17-alpine

RUN apk add --no-cache iproute2 nftables setpriv

COPY init/ /docker-entrypoint-initdb.d/

COPY entrypoint.sh /usr/local/bin/ais-entrypoint.sh

RUN chmod 755 /usr/local/bin/ais-entrypoint.sh

ENTRYPOINT ["/usr/local/bin/ais-entrypoint.sh"]

CMD ["postgres"]
