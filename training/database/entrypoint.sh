#!/bin/sh
set -eu
umask 077
mkdir -p /run/private
chown postgres:postgres /run/private
chmod 700 /run/private
# No admin password in Compose environment, files mounted for the player, or Docker exec environment.
for name in admin player; do
    od -An -N32 -tx1 /dev/urandom | tr -d ' \n' > "/run/private/$name"
    printf '\n' >> "/run/private/$name"
    chown postgres:postgres "/run/private/$name"
    chmod 400 "/run/private/$name"
done
printf '*:5432:aegis_training:training_reader:%s\n' "$(cat /run/private/player)" > /home/player/.pgpass
chown player:player /home/player/.pgpass
chmod 600 /home/player/.pgpass
export POSTGRES_PASSWORD_FILE=/run/private/admin
export TRAINING_PASSWORD_FILE=/run/private/player
exec /usr/local/bin/docker-entrypoint.sh "$@"
