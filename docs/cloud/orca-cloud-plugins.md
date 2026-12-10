# Orca cloud-VM plugins: assessment

[Orca](../agents/orca.md)'s plugin directory lists plugins that create a cloud machine for each
workspace, so agents run there instead of on your own VM. Checked 2026-12-10 against
[orca.dev/plugins](https://orca.dev/plugins).

**Verdict: don't use them for this repo's setup.** Your own VM, reached over SSH or with
`orca-ide serve`, does the same job without a third party in the path. Orca's own docs say its
"Cloud VMs" feature is bring-your-own-provider and that Orca doesn't host a VPS
([ways to run](https://orca.dev/docs/ways-to-run)).

## Why

- **Nobody has reviewed them.** Orca: community plugins "pass Orca's validator and the directory's
  safety checks, but nobody at Orca has reviewed them". The
  [listing policy](https://github.com/stablyai/orca/blob/main/docs/reference/plugin-listing-policy.md)
  removes plugins after reports; there's no review before listing.
- **Your code and keys leave your machine.** The agent runs on the vendor's VM, so the repo, the
  project environment (including `LITELLM_MASTER_KEY` or any key you give agents) and the agents'
  traffic are there too. None of the plugin pages links its own terms or privacy policy.
- **The router doesn't fit.** The router listens on `127.0.0.1` of your VM. An agent on someone
  else's VM can't reach it without opening port 4000, which hard rule 5 forbids. You'd have to put
  provider keys on the vendor's machine instead.
- **No prices shown.** Only one page states how it bills.

## Per plugin

| Plugin | Run by | What it does | Notes | Verdict |
|---|---|---|---|---|
| [Anona Compute](https://orca.dev/plugins/anonalabs/anona-compute-orca) v0.1.0 | Anona Labs | A disposable cloud microVM per workspace | Page says "Source repository unavailable — serving archived release". No price | **No** |
| [Instabox](https://orca.dev/plugins/insforge/orca-instabox-plugin) v0.1.1 | InsForge | A cloud machine per workspace, paused on sleep, deleted with it | No price, no terms link | **No** |
| [Fly.io Sprites](https://orca.dev/plugins/superfly/orca-sprites) v0.6.1 | Fly.io | A persistent Linux VM per workspace | Plugin has "Full access" (reads your files, uses the network, runs programs). Fly.io bills usage | **No** for this setup |
| [Upstash Box](https://orca.dev/plugins/upstash/box-orca-plugin) v0.1.1 | Upstash | A per-workspace box over SSH | Marked experimental | **No** |
| [Runzivo Sandboxes](https://orca.dev/plugins/runzivo/rzv-orca-plugin) | Runzivo | A Firecracker microVM over SSH with short-lived certificates | Billed from Runzivo workspace credits | **No** |

Plugins that run **locally** don't send anything to a third party: Multipass VM recipes, which
Orca maintains, and a community Docker VM plugin (unreviewed, so read its source first). On a machine with KVM they can be a sandbox for agents; see
[sandboxing](sandboxing.md).

## When to look again

If a plugin publishes its terms, prices and source, and you want throwaway machines per task,
use it only with tasks on public code and give its agents a separate, limited key, never the
router's master key or provider keys.
