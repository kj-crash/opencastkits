# Container distribution

This OpenCastKits codebase has no verified public Docker Hub image or installer
profile. The original project's image belongs to a different application and
must not be used as the install command for this repository.

Build this source locally with the portable Compose file:

```sh
docker compose --env-file opencastkits.env -f compose.yaml up -d --build
```

Open `http://YOUR-LAN-IP:8084/settings`. For a Cast receiver, place its
reachable URL in the untracked `opencastkits.env` file as
`PAGE_URL=http://YOUR-LAN-IP:8084/image`, then run
`docker compose --env-file opencastkits.env -f compose.yaml up -d` to recreate the service. The
persistent configuration lives in `./data`.

The Container workflow checks and builds on `main` and version tags. It does
not push images to a registry. A registry release would need a separate,
verified publishing decision after source and history review. See
[README.md](README.md) for current capabilities and the network security
boundary.
