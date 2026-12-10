# Roadmap

One card per phase: status, one paragraph, links. Designs live in `docs/design/`, decisions in
`docs/adr/`; cards link to them rather than repeating them (`docs/AI_WORKFLOW.md` §8).

Status: ✅ done · 🟡 built, live test pending · 🔄 in progress · ⬜ not started.
Original plan for P0–P6: [docs/design/original-plan-2026-11.md](docs/design/original-plan-2026-11.md).

## P0 Scaffold ✅

uv project, MkDocs site, `providers.yml` schema, 10 seed providers, catalog generator, link
check, CI and Pages. Commit `ae85488`.

## P1 Full catalog ✅

About 20 providers across permanent, renewable, trial, keyless and local; use-case pages;
`diff_upstream.py` against the mnfst and mvalentsev lists. Commit `ae85488`.

## P2 Router 🟡

Generated LiteLLM config, compose file pinned by digest ([ADR 0004](docs/adr/0004-image-pin-policy.md)),
lanes, cooldowns and `probe_keys.py`. **Pending:** a live run with real keys (P7 live test).

## P3 Coding agents 🟡

Generated configs for Claude Code, Cline, aider, opencode, Codex and Freehand, plus pages for Goose
and Pi.
**Pending:** each agent run once against the live router (P7 live test).

## P4 App examples 🟡

Python and TypeScript examples (chat, streaming, tools, embeddings). **Pending:** a run against
the live router (P7 live test).

## P5 Automation ✅

Weekly workflow (links, keyless probes, upstream diff, pin advisories) into a rolling issue;
Renovate for the image digest and Python deps. First weekly run pending.

## P6 Paid plans and orchestration 🟡

`plans.yml` → `docs/paid/`, the choosing-a-plan report, the orchestration design, Pi and Goose
pages, optional add-ons. Commits `8d858d2`, `a2fc42f`. **Pending:** add-on token measurements on
the live router.

## P7 Cloud and multi-agent 🔄

Development moves to a cloud VM because the home PC is too old ([ADR 0007](docs/adr/0007-cloud-host-and-ssh-tunnel.md));
design: [cloud multi-agent](docs/design/cloud-multi-agent-2026-12.md). Done: docs consolidated to
one canonical `AGENTS.md` ([AI workflow](docs/AI_WORKFLOW.md)); cloud pages, sandboxing, Freehand
and Orca pages, Google AI Pro page, `cloud_bootstrap.sh`, devcontainer, `configs/freehand.sh`.
**Pending:** provisioning the hosts (needs the owner's cloud logins), the Claude subscription
pass-through route ([ADR 0006](docs/adr/0006-subscription-logins.md)), and the live test that
closes P2–P4.

## P8 Benchmarks 🔄

Harness-vs-harness and model-vs-model runs with Harbor on a fixed 20-task TBLite subset, paced
across days to fit free quotas ([benchmarks](docs/bench/index.md)). Done: the bench-only bridge
listener ([ADR 0008](docs/adr/0008-bench-bridge-listener.md)) and the method page. **Pending:**
picking the 20 tasks, the first dry run and real runs on the bench VM. A pacing script and a
generated results page only if manual runs become tedious.
