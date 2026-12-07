FROM postgres:17-alpine
RUN addgroup -g 1000 player && adduser -D -u 1000 -G player player
COPY entrypoint.sh /usr/local/bin/training-entrypoint.sh
COPY init.sh /docker-entrypoint-initdb.d/10-training.sh
RUN chmod 755 /usr/local/bin/training-entrypoint.sh /docker-entrypoint-initdb.d/10-training.sh
ENTRYPOINT ["/usr/local/bin/training-entrypoint.sh"]
CMD ["postgres"]
