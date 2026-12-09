FROM nginx:stable-alpine

RUN apk add --no-cache iproute2 iputils nftables setpriv

RUN mkdir -p /etc/nginx/ais-training

COPY index.html /usr/share/nginx/html/index.html
COPY styles.css /usr/share/nginx/html/styles.css
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY nftables.conf /etc/nftables.conf

COPY entrypoint.sh /usr/local/bin/ais-entrypoint.sh

RUN chmod 755 /usr/local/bin/ais-entrypoint.sh

ENTRYPOINT ["/usr/local/bin/ais-entrypoint.sh"]

CMD ["nginx", "-g", "daemon off;"]
