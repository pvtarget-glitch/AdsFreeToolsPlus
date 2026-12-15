#!/bin/sh
set -eu
umask 077
DATA_DIR="${DATA_DIR:-/app/data}"
export DATA_DIR
if [ "$(id -u)" -eq 0 ]; then
  test ! -L "$DATA_DIR"
  for path in "$DATA_DIR/downloads" "$DATA_DIR/config" "$DATA_DIR/downloads/.work"; do
    if [ -L "$path" ]; then
      echo "Refusing symbolic data directory" >&2
      exit 1
    fi
    mkdir -p "$path"
    chown 10001:10001 "$path"
    chmod 0700 "$path"
  done
  exec setpriv --reuid=10001 --regid=10001 --clear-groups --no-new-privs \
    uvicorn backend.app.main:app --host 0.0.0.0 --port "${PORT:-8080}" --no-proxy-headers --no-access-log --ws-max-size 4096
fi
exec uvicorn backend.app.main:app --host 0.0.0.0 --port "${PORT:-8080}" --no-proxy-headers --no-access-log --ws-max-size 4096
