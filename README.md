# demo-repo

A small app for testing labctl deployments: one Compose service, one secret.

- `compose.yaml`: a Python web server (`python:3.13-alpine`), its code mounted read-only
  from `app/`, published on `127.0.0.1:8088` only, running as `nobody` with a read-only
  filesystem and no capabilities.
- `app/server.py`: `/healthz` answers `ok`; `/` asks for user `demo` and the password in
  `DEMO_PASSWORD`. Without that variable the app refuses to start, so a running app
  proves the secret was delivered. It never prints the value.

## Deploying with labctl

1. The agent requests the secret: `secret.request` for `secret:app/demo/password`.
2. You set it on the control plane (`labctl-launch run secret-set … --ref secret:app/demo/password`).
3. The agent clones this repository at a commit into `/srv/apps/demo/src` with `host.git`,
   then runs `compose.app.deploy` with `"name": "demo"` and
   `"secrets": {"DEMO_PASSWORD": "secret:app/demo/password"}`.
4. Check: `compose.app.status` shows `web` healthy, and on the host
   `curl -u demo http://127.0.0.1:8088/` opens the page with your password.

Expect one finding if `python` is not among your admitted image sources.

## uptime-kuma-config

An OpenTofu module that configures Uptime Kuma through labctl (`tofu.apply`), with the
provider `registry.opentofu.org/breml/uptimekuma` 0.7.0. `.terraform.lock.hcl` holds the
provider's checksums for `linux_amd64`, as `tofu providers lock` wrote them; labctl
writes its own lock file from the admitted provider and does not read this one.
