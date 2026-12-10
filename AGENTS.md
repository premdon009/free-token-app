# Free Token App — Agent Memory

Canonical vendor-neutral agent memory: edit this, not tool copies (`docs/AI_WORKFLOW.md` §1).
Detail lives in the file each line points to. Status and next work: [ROADMAP.md](ROADMAP.md).

## What this is

A catalog of free AI API services plus a local LiteLLM router that falls back across them, for
coding agents and the owner's own apps. Public repo `premdon009/free-token-app`, site on GitHub
Pages. Decisions and their reasons: `docs/adr/README.md`.

## Hard rules (never violate)

1. **Two sources only.** `providers.yml` (free tiers, router) and `plans.yml` (paid plans).
   Catalog pages, `docs/paid/`, `router/litellm.yaml` and `configs/` are
   generated; never edit them by hand. `plans.yml` never feeds the router (`docs/AI_WORKFLOW.md` §2).
2. **Sourced rows.** Every provider row has `limits_source` (official URL) and `last_verified`;
   every plan row has `pricing_source` and `last_verified`. Check the vendor's own page, never
   another list (`docs/AI_WORKFLOW.md` §2).
3. **One account per provider, within its terms.** No key pools, multi-account rotation, resold
   keys, hosted third-party proxies in the default chain, or subscription logins served to other
   tools (`docs/adr/0003-one-account-per-provider.md`, `docs/adr/0006-subscription-logins.md`).
4. **Keys live only in `router/.env`** (git-ignored, mode 600). Never read, print or commit it
   (`docs/AI_WORKFLOW.md` §4).
5. **LiteLLM pinned by digest**, release ≥ 7 days old with no known advisory; never `latest`.
   High/critical advisory: oldest fixed release ≥ 24 h old (`pin_image.py` prints `EXCEPTION`).
   It gets only provider keys and listens on `127.0.0.1`; the only other listener is the
   bench-only Docker bridge (`docs/adr/0004-image-pin-policy.md`, `docs/adr/0008-bench-bridge-listener.md`).
6. **Record `trains_on_prompts`** for every provider; `free/private` uses only `no`
   (`docs/adr/0005-training-and-private-lane.md`).
7. **Done means** every check in `docs/AI_WORKFLOW.md` §3 passes. Then commit (conventional
   commits) and push `main` only after the owner's go.

## Shell & scratch

- Run output, logs and one-off scripts go to `~/free-token-app-data/scratch/<YYYY-MM-DD>-<unit>/`;
  bench raw output to `~/free-token-app-data/bench/`. Never in `~` or the repo (`docs/AI_WORKFLOW.md` §4).
- Commands: `uv sync`, `uv run mkdocs serve`, `uv run python scripts/<gen_*|check_*>.py`.

## Working rules

- One short branch per unit (`feat/…`, `fix/…`, `docs/…`), merged when §3 passes
  (`docs/AI_WORKFLOW.md` §5).
- Several agents at once: one per worktree, one writer per source file (`docs/AI_WORKFLOW.md` §6).
- Plans hand off through a committed file (`docs/AI_WORKFLOW.md` §7).
- Mention a cleaner approach or follow-up; don't expand scope unasked.

## Keeping docs fresh

Where plans, decisions, designs and ideas go, and what `scripts/check_docs.py` enforces:
`docs/AI_WORKFLOW.md` §8.
