# Benchmarks

How to compare **harnesses** (Claude Code vs opencode vs Freehand…) and **models** (one free model
vs another) on this router, with existing benchmarks instead of home-made ones. Nothing here is a
result yet: the commands below are untested until the first live run (P8 on the ROADMAP).

## The tools

- **[Harbor](https://github.com/harbor-framework/harbor)** (Apache-2.0), pinned at 0.28.0, is the
  runner Terminal-Bench 2.0 uses. It starts each task in a Docker container, installs the agent
  there, runs it and grades the result. Built-in agents include `claude-code`, `codex`,
  `opencode`, `goose`, `aider`, `pi`, `cline-cli`, `mini-swe-agent`, `openhands` and `terminus-2`;
  Freehand ships its own adapter.
- **Task sets** on the [Harbor Hub](https://hub.harborframework.com/explore) (checked 2026-12-10):

| Dataset | Tasks | What it shows | Use |
|---|---|---|---|
| `openthoughts/openthoughts-tblite` | 100, labelled by difficulty | Terminal work; scores track Terminal-Bench 2.0 closely (r = 0.91, per its [card](https://huggingface.co/datasets/open-thoughts/OpenThoughts-TBLite)) | **The main set**, as a fixed 20-task subset |
| `terminal-bench/terminal-bench-2` | 89 | The real Terminal-Bench 2.0 | Too big for free quotas; a final check on a few tasks at most |
| `swe-bench/swe-bench-verified` | 500 | Fixing real GitHub issues in Python repos | Optional: 20 tasks with one harness, to compare models |
| aider polyglot ([adapter](https://github.com/harbor-framework/harbor/tree/main/adapters/aider_polyglot)) | 225 | Code edits in six languages | Optional: compare models with aider |

## Why only a subset

Each task takes tens of model calls, and free tiers allow a limited number a day. Eight harnesses ×
89 tasks × 3 repeats would take weeks of quota. So:

- **20 tasks, 3 repeats (`-k 3`), one at a time (`-n 1`)**, spread over several days.
- With 20 tasks, **a difference under about 15 points is noise**. Report pass rates with their
  spread across the three repeats, and don't rank close results.
- **No dollar figures.** Costs are zero on free tiers, and some adapters print made-up prices.
- Count **infrastructure failures** (429 rate limits, timeouts, provider errors) apart from task
  failures. A harness isn't worse because the provider was out of quota that hour.

## Two comparisons

**Harness vs harness: one fixed model.** Use one provider model by its router name (for example
`cerebras/gpt-oss-120b`), not a lane: a lane falls back across providers, so different runs would
get different models. A model name has no fallback; a 429 shows up as an infrastructure failure.
Pick the model with the largest daily quota.

**Model vs model: one fixed harness.** Use a neutral, simple harness (`terminus-2` or
`mini-swe-agent`) and change only `-m`. aider polyglot is a useful second opinion.

## Running it

Do this on the x86 benchmark VM ([cloud hosts](../cloud/index.md)): most task images are x86, and
the router there needs the bench listener below.

### 1. Let the containers reach the router

Inside a container, `127.0.0.1` is the container, so it can't see the router. For the duration of
a run only, start a forwarder on the Docker bridge address
([ADR 0008](../adr/0008-bench-bridge-listener.md)):

```bash
scripts/cloud_bootstrap.sh --bench          # once: installs Harbor 0.28.0
ip -4 addr show docker0                     # usually 172.17.0.1; else export BENCH_BIND=<that>
docker compose -f router/compose.yaml -f router/compose.bench.yaml up -d
```

The forwarder (`router/bench_bridge.py`) uses the same pinned image as the router, holds no keys,
and refuses any address that isn't a Docker bridge interface on this host. Stop it after the run:

```bash
docker compose -f router/compose.yaml -f router/compose.bench.yaml rm -sf bench-bridge
```

If containers can't connect, a host firewall may drop traffic from Docker networks (Oracle's Ubuntu
images ship strict iptables rules). Allow only port 4000 from Docker interfaces
(`-i docker0` and `-i br-+`), never from the public interface.

### 2. Give Harbor the master key only

```bash
export LITELLM_MASTER_KEY=sk-...    # same value as in router/.env
```

Don't pass `--env-file router/.env`: that would load every provider key into Harbor's
environment. The agents only need the router's key. Task containers run code from public datasets,
so treat the master key as exposed to them for the run; it only works against the router, which
isn't reachable from outside the VM.

### 3. Check the setup, then one small run

```bash
R=http://172.17.0.1:4000
H="--base-url $R/v1 --api-key-name LITELLM_MASTER_KEY --api-format openai_chat_completions"
OUT=~/free-token-app-data/bench/$(date +%F)

# shows the resolved endpoint, key name and API format, without running anything
harbor run --dry-run -d openthoughts/openthoughts-tblite -l 1 -a opencode -m openai/cerebras/gpt-oss-120b $H

# one real task, one try
harbor run -d openthoughts/openthoughts-tblite -l 1 -a opencode -m openai/cerebras/gpt-oss-120b $H -o "$OUT"
```

Claude Code speaks the Anthropic API, so it gets the router root and its own format:

```bash
harbor run ... -a claude-code -m cerebras/gpt-oss-120b \
  --base-url $R --api-key-name LITELLM_MASTER_KEY --api-format anthropic_messages
```

`harbor agent auth <agent>` shows which formats and variables an agent uses. Check the dry run
for each agent before a real run; the exact model-name form (`openai/…` or bare) can differ by
agent.

### 4. The fixed subset

Pick 20 TBLite tasks once (mostly easy and medium; free models rarely solve the hard ones), save
the list as `bench/tblite-20.txt` in the repo, and pass it as repeated `-i <task-name>` flags so
every run uses the same tasks:

```bash
INCLUDE=$(sed 's/^/-i /' bench/tblite-20.txt | tr '\n' ' ')
harbor run -d openthoughts/openthoughts-tblite $INCLUDE -k 3 -n 1 -a opencode -m openai/<model> $H -o "$OUT"
```

Run one harness (or model) a day if quotas are tight; Harbor's job folders keep each run.

### 5. Results

Raw jobs stay outside the repo in `~/free-token-app-data/bench/`. `harbor view` opens them in a
local browser page (it listens on localhost; reach it from your PC through the SSH tunnel). Copy
only a short summary (pass rate ± spread, infra failures, date, Harbor version, model names) into
the ROADMAP or a design note.

## Not built (yet)

A pacing script that spreads runs across days by provider quota, and a generated results page.
Add them only if running by hand becomes tedious.
