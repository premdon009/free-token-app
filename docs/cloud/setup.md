# Set up a cloud machine

This turns a fresh Ubuntu or Debian VM (amd64 or arm64) into the place where the router and the
coding agents run. Your own PC or phone only connects to it. Pick the machine first:
[cloud development](index.md).

## 1. Bootstrap

```bash
git clone https://github.com/premdon009/free-token-app.git
cd free-token-app
scripts/cloud_bootstrap.sh              # add --freehand, --microsandbox, --bench as needed
```

The script is safe to run again. It:

- installs git, Docker with the compose plugin (from Docker's own apt repository) and a pinned uv,
  then runs `uv sync --locked`;
- creates `router/.env` from the template at mode 600 and fills `LITELLM_MASTER_KEY` with a random
  value. It never prints the file;
- warns if anything already listens on port 4000 on all interfaces;
- with `--freehand`, installs [Freehand](../agents/freehand.md); with `--microsandbox`, installs
  [Microsandbox](sandboxing.md) only if `/dev/kvm` exists; with `--bench`, installs Harbor at a
  pinned version.

Log out and back in afterwards so the `docker` (and `kvm`) group membership takes effect.

The pinned LiteLLM image is published for both amd64 and arm64, so the same
`router/compose.yaml` runs on an Oracle ARM VM and on x86.

## 2. Keys

Open `router/.env` in an editor on the VM and paste your provider keys: one account per provider
([terms and privacy](../terms-and-privacy.md)). Keep the file at mode 600 and never copy it into a
repo, a chat or an agent's context. Then:

```bash
docker compose -f router/compose.yaml up -d
uv run --env-file router/.env python scripts/probe_keys.py --router
```

## 3. Reach it from your PC: an SSH tunnel, never an open port

The router listens on `127.0.0.1:4000` only, and the VM's firewall should allow **port 22 only**.
To use the router from your PC (for example a desktop agent), tunnel it:

```bash
ssh -N -L 4000:127.0.0.1:4000 <user>@<vm-address>
```

Now `http://127.0.0.1:4000` on your PC is the router on the VM. Never add a firewall rule or
security-list entry for port 4000: anyone who reached it could spend your free quotas with your
keys, and some providers would treat that as a terms breach.

Most of the time you don't need the tunnel at all: run the agents **on the VM**, over SSH, in tmux,
or through [Orca](../agents/orca.md), which drives agents on an SSH host.

## 4. Codespaces

The repo has a `.devcontainer/devcontainer.json` (Ubuntu 24.04 with Docker-in-Docker) that runs
the bootstrap with `--freehand` when the codespace is created. Port 4000 is set not to
auto-forward. It hasn't been tested in a real codespace yet. A codespace stops when idle, so it's a
backup, not the always-on home for the router.

## 5. Check before you rely on it

```bash
curl -fsS http://127.0.0.1:4000/health/liveliness     # on the VM: should answer
ss -ltn | grep ':4000'                                # should show 127.0.0.1:4000 only
```

From your PC, without the tunnel, `curl http://<vm-address>:4000` must fail to connect.
