#!/bin/sh
# A bind-mounted /config (e.g. Unraid appdata) arrives owned by the host, usually
# root, which the unprivileged OCK user can't write. Fix it, then drop privileges.
chown -R ock:ock /config 2>/dev/null || true
exec su-exec ock "$@"
