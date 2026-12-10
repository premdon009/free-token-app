# Orca

Orca ([stablyai/orca](https://github.com/stablyai/orca), MIT; docs at [orca.dev](https://orca.dev/docs))
runs several CLI coding agents at once, **each in its own git worktree**, and shows their
terminals, diffs and status side by side. It never calls a model itself: every agent it starts
uses its own config, so agents that point at the router (opencode, Claude Code, Codex, Freehand,
aider…) keep doing so. Checked 2026-12-10.

## Three ways to run it

| Setup | Client | Where agents run | Fits an old PC? |
|---|---|---|---|
| **Desktop app + SSH host** ([docs](https://orca.dev/docs/ssh)) | Orca desktop (Electron) on your PC | On the cloud VM: Orca installs its own small server there over SSH | Only if the PC can run an Electron app |
| **Headless server + phone** ([docs](https://orca.dev/docs/remote-servers), [mobile](https://orca.dev/docs/mobile)) | The Orca phone app (Android APK or iOS) | On the cloud VM, under `orca-ide serve` | **Yes**: nothing runs on the PC |
| **No Orca** | `ssh` + `tmux` | One tmux window per worktree on the VM | Yes; least to set up |

### Desktop app over SSH

1. Settings › SSH: add the VM (the same host you `ssh` into) and test it. Git must be installed
   on the VM; the [bootstrap](../cloud/setup.md) does that.
2. Create a worktree and choose the VM under **Run on**. Agents and `git worktree` run on the VM;
   the editor and diffs stay on your PC.
3. The Ports tab can forward ports the VM listens on. You don't need it for the router: agents on
   the VM already reach `127.0.0.1:4000`.

### Headless server and the phone app

```bash
# on the VM (arm64, e.g. Oracle A1; on x86 use orca-server-linux-x64.tar.gz)
curl -fLO https://github.com/stablyai/orca/releases/latest/download/orca-server-linux-arm64.tar.gz
curl -fLO https://github.com/stablyai/orca/releases/latest/download/orca-server-sha256sums.txt
sha256sum --ignore-missing -c orca-server-sha256sums.txt
sudo mkdir -p /opt/orca-server && sudo tar -xzf orca-server-linux-arm64.tar.gz -C /opt/orca-server
/opt/orca-server/bin/orca-ide serve --mobile-pairing   # prints a pairing code (valid 10 minutes)
```

Asset names checked against release v1.4.304 (2026-12-10).

The phone connects through **Orca Relay**: outbound HTTPS from the VM to Orca's relay
(`*.onorca.dev`), so you open **no inbound port**, and keep the VM firewall at port 22 only. It
needs an Orca sign-in, and your session traffic passes through Orca's relay. The alternative is a
private network such as Tailscale on port 6768. Never open 6768 to the internet: Orca's docs say
not to.

Run the server under tmux or a systemd user service so it survives logout.

## Agents and keys

- Orca works with any CLI agent; its [supported list](https://orca.dev/docs/agents/supported) adds
  status and profiles for some (opencode among them). If an agent isn't on `PATH`, set its full
  path under Settings › Agents.
- **Give agents only `LITELLM_MASTER_KEY`.** Put it in Project Settings › Secrets & environment;
  Orca injects it into the agents' terminals and keeps the value in the client's keychain, not in
  a `.env` file. Provider keys stay in `router/.env` on the VM.
- Agent instruction files are the agents' business: each agent reads `AGENTS.md`/`CLAUDE.md` from
  its worktree as usual. Follow the rules for [several agents at once](../AI_WORKFLOW.md#6-several-agents-at-once):
  one agent per worktree, one writer per source file.

## Telemetry

Anonymous usage data is **on by default** (PostHog, run by Stably AI); Orca says it excludes
prompts, files, repo names and hostnames. Turn it off with Settings › Privacy, or
`ORCA_TELEMETRY_DISABLED=1` (or `DO_NOT_TRACK=1`) in the environment of the desktop app and the
server.

## Cloud-VM plugins

Orca's directory lists third-party plugins that start a cloud VM per workspace. They are
unreviewed and not part of this setup; see the [assessment](../cloud/orca-cloud-plugins.md).
