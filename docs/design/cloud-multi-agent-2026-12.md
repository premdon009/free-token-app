# Cloud multi-agent development and benchmarks (2026-12)

Status: in progress (P7, P8 on the ROADMAP). Planned 2026-12-10.

## Goal

The home PC is too old for agent work, so development moves to a cloud VM that runs the router and
several agents at once. The owner also wants:

- to use the router with **Orca** (runs many agents, one per worktree),
  **Freehand** (a minimal harness) and **Microsandbox** (microVM sandboxes);
- to use the **Google AI Pro** subscription (Jio bundle) while it lasts;
- a host that is actually provisioned, not just documented;
- the pending live tests of P2–P4 done;
- a way to **benchmark** harness against harness and model against model on free quotas.

## Parts

| Part | What | Branch | Status |
|---|---|---|---|
| A | One canonical `AGENTS.md`, `ROADMAP.md`, `docs/AI_WORKFLOW.md`, ADRs, `check_docs.py` | `refactor/docs-consolidation` | done |
| B | `docs/cloud/`, Freehand and Orca pages, `cloud_bootstrap.sh`, devcontainer, `configs/freehand.sh`, `plans.yml` Google AI update | `feat/cloud-agents` | in progress |
| C | Provision an Oracle Always Free ARM VM (24/7) and a GCP spot x86 VM for benchmarks; firewall port 22 only | `feat/cloud-agents` | needs the owner's cloud logins |
| D | Live test: router, `probe_keys.py`, each agent, Orca with two worktrees, example apps, add-on measurements | — | needs keys on the VM |
| E | Benchmarks with Harbor (slim): bench bridge listener, method page with Harbor commands, a fixed TBLite subset. Own-repo tasks, pacing script and results page dropped unless needed | `feat/bench` | tooling done; runs pending |

## Key decisions

- **Host:** Oracle ARM VM as the always-on home; a GCP spot VM paid from the AI Pro Cloud credit,
  started only for benchmarks; Codespaces as the backup
  ([ADR 0007](../adr/0007-cloud-host-and-ssh-tunnel.md)). The pinned LiteLLM image is multi-arch.
- **Access:** router on `127.0.0.1` only, SSH tunnel from the PC, firewall port 22 only.
- **Subscriptions:** your own Claude Code may pass its own login through the router; the router
  never stores or serves a subscription login to other tools
  ([ADR 0006](../adr/0006-subscription-logins.md)). The pass-through route waits for the live
  test (model-name matching is unverified).
- **Sandboxing:** Freehand has no sandbox, so it runs only on the VM or in a container.
  Microsandbox needs `/dev/kvm`, which the Oracle ARM VM and GCP E2 don't have.
- **Benchmarks:** the router gets a second listener on the Docker bridge only while a bench runs
  ([ADR 0008](../adr/0008-bench-bridge-listener.md)). 20–30 tasks × 3 repeats, paced across days;
  differences under ~15 points are noise; no dollar figures.

## Open questions

- The exact AI Pro end date (Google One shows it), to plan the switch of benchmark hosting.
- Whether Oracle's idle-reclaim rule hits a router VM that mostly waits on remote models (A1 is now 2 OCPU / 12 GB).
- Whether LiteLLM's `anthropic/*` route matches Claude Code's model names.
