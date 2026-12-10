# AI-assisted development workflow

How agents (Claude Code, Antigravity, opencode, Codex, Freehand, anything run from Orca) work on
this repo. `AGENTS.md` holds the short rules and points at the numbered sections here; keep the
numbers stable, because those pointers depend on them.

## 1. One canonical memory, thin pointers

Keep one source of instructions and point every tool at it. Separate copies drift.

| Tool | File it reads | Content |
|---|---|---|
| Any agent that reads `AGENTS.md` (Codex, opencode, Pi, Goose, Freehand, Orca-run agents) | `AGENTS.md` | the canonical file |
| Claude Code | `CLAUDE.md` | one line: `@AGENTS.md` |
| Antigravity, Gemini-based tools | `GEMINI.md` | symlink → `AGENTS.md` |
| Cursor | `.cursor/rules/agents.md` | two lines pointing at `AGENTS.md` |

Edit `AGENTS.md` once and every tool gets the change. `scripts/check_docs.py` fails if
`CLAUDE.md` or `GEMINI.md` drift, or if `AGENTS.md` grows past 60 lines. When it gets long, move
detail into a numbered section here or an ADR and leave a pointer, keeping rule numbers and
headings so existing pointers still resolve.

## 2. Sources and generated files

| Source | Generator | Generated |
|---|---|---|
| `providers.yml` | `scripts/gen_catalog.py` | `docs/catalog/*.md` |
| `providers.yml` | `scripts/gen_router.py` | `router/litellm.yaml`, `router/.env.example`, `configs/*`, `docs/router/lanes.md` |
| `plans.yml` | `scripts/gen_plans.py` | `docs/paid/*.md` |

- Never edit a generated file. Change the source and rerun the generator; every generator has
  `--check`, which CI runs.
- `plans.yml` never feeds the router: paid plans are reference data, not lanes.
- A provider row needs `limits_source` (the provider's own page) and `last_verified`. A plan row
  needs `pricing_source` and `last_verified`. Don't copy numbers from another list; diff against
  them with `scripts/diff_upstream.py` and then check the source.
- A row more than 45 days past `last_verified` shows as stale in the catalog.

## 3. Done means

All of these pass, run locally, before a unit is called done:

```bash
uv run python scripts/gen_catalog.py --check
uv run python scripts/gen_router.py --check
uv run python scripts/gen_plans.py --check
uv run python scripts/check_docs.py
uv run python scripts/check_links.py        # 0 FAIL
uv run mkdocs build --strict
uv lock --check
```

Router or agent changes also need a live check on a machine with keys: `docker compose -f
router/compose.yaml up -d`, then `probe_keys.py --router`. A page that describes something not
yet run live says **untested** plainly.

## 4. Keys, scratch and run data

- Provider keys live only in `router/.env`, mode 600, git-ignored. No agent reads, prints or
  commits it; scripts load it with `uv run --env-file router/.env` and never echo values.
  `probe_keys.py` reports status codes, not keys.
- On a cloud VM the same rule holds. The owner pastes keys into `router/.env` over SSH; agents
  never see them.
- Run output (logs, tee'd checks, one-off scripts) goes to
  `~/free-token-app-data/scratch/<YYYY-MM-DD>-<unit>/`. Raw benchmark jobs go to
  `~/free-token-app-data/bench/`. Neither belongs in `~` or the repo.

## 5. Commits and branches

- Conventional commits (`feat:`, `fix:`, `docs:`, `refactor:`, `chore:`, `ci:`).
- One short branch per unit, named by kind: `feat/cloud-agents`, `fix/router-…`, `docs/…`.
  Merge into `main` once §3 passes, then delete the branch.
- Push and merge only after the owner's go.

## 6. Several agents at once

Running several agents in parallel (for example from [Orca](agents/orca.md)) needs a few rules,
because they share the same source files:

1. **One agent per git worktree and branch.** Never two agents in one checkout.
2. **One writer per source file.** Only one agent at a time edits `providers.yml` or `plans.yml`.
   Others may read them.
3. **Generated files are never merged by hand.** After a merge, rerun the generators and commit
   the output. If two branches both regenerated, take either side and regenerate.
4. **Choose the lane by the data**, not the price ([terms and privacy](terms-and-privacy.md#which-work-goes-where)).
   This repo is public, so any lane is fine for work on it.
5. **Agents with no sandbox** (Freehand, any "yolo" or auto-approve mode) run only inside a VM,
   devcontainer or sandbox ([sandboxing](cloud/sandboxing.md)).
6. **Pace in batches.** Plan a batch, run it, review it, stop. Long unattended loops burn free
   quotas and pile up errors ([orchestration](agents/orchestration.md#pacing)).

## 7. Plan → implement hand-off

No tool replays another session's plan. The hand-off is a committed file:

1. A planning session (strong model) writes the plan to `docs/design/<slug>.md`. A session-only
   plan can stay in the tool's plan file, but anything worth keeping is committed.
2. An implementation session (any agent, possibly a cheaper model) is pointed at that file and
   needs no shared history.
3. `AGENTS.md` carries the rules every session must follow.

Anything meant to outlive one machine or be shared between agents goes in a committed file, not
a tool's local memory.

## 8. Where things go

| Material | Goes in | Linked from |
|---|---|---|
| Phase or unit status | `ROADMAP.md` card: one paragraph and links | — |
| A decision whose reason should survive | `docs/adr/NNNN-<slug>.md` (Context / Decision / Consequences) | `docs/adr/README.md` index |
| A design or plan too long for a card | `docs/design/<slug>.md`; date-suffix audits (`-2026-12`) | its `ROADMAP.md` card |
| User-facing how-to | the relevant page under `docs/` | `docs/.nav.yml` (via its folder) |
| Generated pages | never by hand (§2) | — |

Rules:

1. A behaviour change updates the page users read in the same change.
2. A finished design stays in `docs/design/`, marked **Implemented YYYY-MM-DD** at the top.
3. A rename or a superseding decision sweeps `README.md`, `AGENTS.md` and `docs/` in the same change.
4. A page describing something planned or untested says so at the top.

`scripts/check_docs.py` enforces: every `docs/design/*.md` and `docs/adr/*.md` is linked from
another tracked markdown file; every `(docs/<file>.md §N)` pointer in `AGENTS.md` resolves to a
file and a `## N.` heading; `CLAUDE.md` and `GEMINI.md` point at `AGENTS.md`; `AGENTS.md` stays
at 60 lines or fewer.
