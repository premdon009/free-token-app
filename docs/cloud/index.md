# Cloud development

If your own PC is too old or too small for Docker and several agents, move the work to a cloud
machine. One VM runs the router and the agents; your PC or phone only connects to it over SSH
([ADR 0007](../adr/0007-cloud-host-and-ssh-tunnel.md)). Agents need little CPU, because the
models run at the providers, so a small VM is enough.

- [Set up a machine](setup.md): the bootstrap script, keys, the SSH tunnel.
- [Sandboxing](sandboxing.md): where agents with no approval prompts may run.
- [Google AI Pro](google-ai-pro.md): what the subscription adds, including Cloud credit.
- [Orca](../agents/orca.md) to run several agents in parallel worktrees, and its
  [cloud-VM plugins](orca-cloud-plugins.md) (not recommended).

## Hosts compared

Checked 2026-12-10. Free limits change; check the source before you rely on one.

| Host | Size | Always on? | Arch | KVM | Cost | Catch | Source |
|---|---|---|---|---|---|---|---|
| **Oracle Cloud Always Free, A1 Ampere** | 2 OCPU, 12 GB RAM (1,500 OCPU-hours and 9,000 GB-hours a month), 200 GB block storage | Yes | arm64 | No | ₹0 | Card check at sign-up (no prepaid, virtual or PIN debit cards; RuPay often fails). Home region only. "Out of host capacity" errors are common. **Idle VMs are reclaimed**: 95th-percentile CPU, network and memory all under 20% over 7 days | [Oracle Always Free resources](https://docs.oracle.com/en-us/iaas/Content/FreeTier/resourceref.htm) |
| **Google Cloud spot VM** (e2-standard-4) paid from the AI Pro credit | 4 vCPU, 16 GB | No: spot VMs can be stopped at any time | x86 | No (E2) | About $0.10/h in asia-south1 (third-party figure), so roughly 100 h a month from $10 | Needs a billing account; start it only for benchmark runs | [AI Pro credit](https://developers.google.com/profile/help/benefits), [prices (third party)](https://www.devzero.io/instances/gcp/regions/asia-south1) |
| Google Cloud Always Free e2-micro | 2 shared vCPU, 1 GB | Yes | x86 | No | ₹0 | 1 GB RAM is too little for LiteLLM plus agents. US regions only | [GCP free features](https://docs.cloud.google.com/free/docs/free-cloud-features) |
| **GitHub Codespaces** (Free plan) | 2-core: 8 GB | No: stops when idle | x86 | Unknown | ₹0 for 120 core-hours (60 h on 2 cores) and 15 GB a month | Hours run out mid-month with daily use | [Codespaces billing](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces) |
| Google Cloud Shell | Small VM, 5 GB `$HOME` | No: ends after 40 min idle, 12 h max | x86 | No | ₹0, 50 h a week | A shell for quick jobs, not an agent host | [Cloud Shell limits](https://docs.cloud.google.com/shell/docs/limitations) |
| Colab (200 compute units with AI Pro) | GPU notebook | No | x86 | No | Included in AI Pro | Notebooks, not a dev box; useful for trying a local model on a GPU | [Google One help](https://support.google.com/googleone/answer/14534406) |

## Recommended setup

1. **Oracle A1 as the home.** It's free and always on, and the pinned LiteLLM image runs on
   arm64. 2 OCPU and 12 GB are plenty for the router plus a few CLI agents. Watch the idle rule:
   a VM that only waits on remote models can look idle. Reports say upgrading the account to Pay As
   You Go (still free within the Always Free limits) stops the reclaiming; check Oracle's page
   before you do.
2. **A Google Cloud spot VM for benchmarks**, created when a run starts and deleted after, paid from
   the AI Pro credit while the subscription lasts. Most benchmark task images are x86. For
   Microsandbox, use an Intel N-series VM with nested virtualization instead of E2.
3. **Codespaces as the backup** when the Oracle VM is unavailable: the repo's devcontainer runs the
   bootstrap.

Whatever the host, the router stays on `127.0.0.1` and the firewall allows port 22 only.
