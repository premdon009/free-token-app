# Original plan: a catalog of free AI APIs plus a local router

!!! note "Implemented 2026-11-20"
    This was `PLAN.md`, the plan approved on 2026-11-19 for phases P0–P6. All phases are built;
    status now lives in `ROADMAP.md` at the repo root,
    the rules in `AGENTS.md`, and the decisions in [ADRs](../adr/README.md). Kept for the
    reasoning behind each phase. Sections that duplicated live pages now link to them.

## Context
The owner wants to build AI apps and use coding agents without a paid plan, or after a paid
quota runs out. Many providers have free tiers, but their limits, models and terms change
every few weeks, and each one has its own key and endpoint. This repo does two things:

1. **Catalog.** A short, verified list of free AI API services: free type, limits, models,
   whether they train on your prompts, and how to connect. It's published as a site and
   readable on GitHub.
2. **Router.** One local endpoint that both coding agents (Claude Code, Cline, aider, opencode,
   Codex) and the owner's own apps call. It falls back from one free provider to the next
   when a limit is hit, and ends on a local model, so work doesn't stop.

Decisions already made (owner, 2026-11-19):
- Scope is the catalog plus the router. Both coding agents and apps calling the API are in scope.
- New **public** GitHub repo `premdon009/free-token-app`, with the site on **GitHub Pages**.
- Same structure as `cyber-cookbook`: one data file → generated docs → link check → Pages.

## What already exists (researched 2026-11-19)
Moved to [related projects](../related.md), which is kept current.

**What this repo adds:** a smaller list we've verified ourselves (about 20–30 providers, not 100+),
picked for the owner's actual uses (coding agents, app APIs, India-region notes). One data file
generates both the docs **and** the router config. A probe checks the owner's own keys, and a
script flags providers that upstream lists added or removed.

## Router choice (recommendation)
**LiteLLM proxy in Docker, pinned and fenced.** Why it: it has the widest provider coverage,
it serves both the OpenAI API (apps, Cline, aider) and the Anthropic Messages API (Claude Code
via `ANTHROPIC_BASE_URL`) from one process, fallbacks on 429 are built in, and the owner already
uses it in telecom-sentinel's gateway design.

**Security note:** LiteLLM shipped credential-stealing releases twice in 2026 (1.82.7/1.82.8 on
2026-03-24; 1.107.0 and the `latest`/`main-stable` Docker tags on 2026-10-21). So:
- Image pinned **by digest** to a release ≥ 7 days old that has a clean provenance record. Never `latest`.
  Exception: a fix for a high/critical advisory may be pinned once it's ≥ 24 hours old.
- Renovate proposes bumps; a human checks the advisory feed before merging.
- The container gets **only the free-tier provider keys**: no cloud credentials, no other secrets,
  no home directory mount. Bound to `127.0.0.1`, master key required.
- Fallback plan: if LiteLLM fails the P2 checks or has another incident, swap the generated
  config to Bifrost (same `providers.yml`, a second generator).

## Usage rules (never break)
- **One account per provider, within its terms.** No key pools, no multiple accounts to get
  around limits, no "free GPT/Claude key" resellers. The router only falls back across
  *different* providers.
- Every provider row records `trains_on_prompts`. Router lanes marked "private" skip providers
  that train on prompts or whose policy is unknown. Docs warn never to send secrets, client
  data or private code to those.
- No hosted third-party proxy in the default chain. Everything runs on the owner's machine,
  and each key goes only to its own provider.

## Repo layout
Superseded; see [AI workflow §2](../AI_WORKFLOW.md#2-sources-and-generated-files) for what
generates what.

## `providers.yml` schema
```yaml
- id: groq
  name: Groq
  kind: inference            # provider | inference | aggregator | local
  free_type: permanent       # permanent | renewable-credit | trial | keyless
  card_required: false
  phone_required: false
  region_notes: ""           # e.g. blocked regions, India availability
  api: openai                # openai | anthropic | native
  base_url: https://api.groq.com/openai/v1
  signup_url: …
  docs_url: …
  limits_source: …           # URL that proves the limits below (required)
  limits: {rpm: 30, rpd: 1000, tpm: 8000, tpd: 200000}
  trains_on_prompts: no      # yes | no | opt-out | unknown
  commercial_use: yes        # yes | no | unknown
  models:
    - {id: llama-3.3-70b-versatile, context: 131072, tools: true, vision: false}
  router: {include: true, lanes: [fast, coding]}
  last_verified: 2026-11-19
  notes: ""
```
A row isn't merged without `limits_source` and `last_verified`. A row with `last_verified` more than
45 days old is flagged "stale" in the docs.

## Router lanes (model names apps and agents ask for)
See [lanes](../router/lanes.md) (generated) and [router setup](../router/index.md).

## Phases (one session each; a phase ends committed + pushed)
- **P0 Scaffold:** `git init`, uv project, mkdocs, schema + 10 seed providers verified by hand,
  `gen_catalog.py`, `check_links.py`, workflows, README, `related.md`. Create the public GitHub repo,
  push, enable Pages (**owner's go before the repo is created and before the first push**).
- **P1 Full catalog:** about 20–30 providers across all free types plus local tools, a page per use,
  `terms-and-privacy.md`, `diff_upstream.py` and the first diff report.
- **P2 Router:** `gen_router.py`, `router/compose.yaml` (digest-pinned), lanes, cooldowns,
  `probe_keys.py`. Check: an OpenAI SDK call, a streamed call and a tool call through each lane,
  and Claude Code running one small edit through `free/coding`. If LiteLLM can't do this,
  switch to Bifrost here.
- **P3 Coding agents:** generated `configs/` for Claude Code, Cline, aider, opencode, Codex; a
  page per agent with setup, which lane to use, and known failure modes; a comparison with
  claude-code-router and Free-LLM Router.
- **P4 Apps:** Python and TypeScript examples (chat, streaming, tools, embeddings/RAG), retry and
  caching patterns, how to stay within free limits.
- **P5 Automation:** a weekly workflow runs link checks, keyless endpoint probes and the upstream
  diff, and opens an issue with the changes; Renovate for the image digest and Python deps.
- **P6 Paid plans** (added 2026-11-20): `plans.yml` (subscriptions, pay-per-token hosts, coding-tool
  plans) → `gen_plans.py` → `docs/paid/`, never the router; a hand-written `choosing-a-plan.md`
  with cost scenarios; `docs/agents/orchestration.md` (strong model plans and reviews, cheap
  models work; design only); optional add-ons in `docs/addons/`; Pi and Goose agent pages.

## Verification ("done" for every phase)
Now [AI workflow §3](../AI_WORKFLOW.md#3-done-means).
