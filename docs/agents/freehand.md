# Freehand

Freehand ([microsoft/FreeHand](https://github.com/microsoft/FreeHand), MIT) is a small agent
harness from Microsoft Research. It gives the model one tool, `bash`, and keeps everything else
out of the prompt. Checked against `freehand-ai` 0.1.5 (PyPI, 2026-12-09). It's **alpha** and new
releases came out almost daily in its first week.

!!! danger "No sandbox, no approval prompts"
    Freehand's README: "Freehand has no sandbox: the model's commands run with your permissions
    and nothing asks first." Its [security notes](https://github.com/microsoft/FreeHand/blob/main/docs/security.md)
    say to use a container or VM for code you don't trust. Run it only on the
    [cloud VM](../cloud/index.md), inside a [sandbox](../cloud/sandboxing.md), never on a machine
    that holds keys other than the router's.

## Is it worth it on free models?

The Freehand paper reports lower cost than the vendor harnesses with top models. The same paper
also finds that **vendor harnesses (Claude Code, Codex) do better with lower-tier models**, and
free models are lower-tier. Treat Freehand as one more harness to compare, not an upgrade. The
benchmark plan (P8 on the ROADMAP) runs it side by side with the others through its Harbor
adapter.

## Install

On Linux, macOS or WSL2 (no native Windows yet):

```bash
uv tool install freehand-ai          # or: scripts/cloud_bootstrap.sh --freehand
freehand update                      # later upgrades
```

## Setup

```bash
export LITELLM_MASTER_KEY=sk-...     # same value as in router/.env
source configs/freehand.sh
freehand-free                        # interactive
freehand-free -p "add a test for X"  # headless; --json prints one event per line
```

The generated function:

```bash
--8<-- "configs/freehand.sh"
```

To make it the default instead, put the same values in `~/.freehand/config.json`:

```json
{
  "provider": "openai-chat",
  "api_base": "http://127.0.0.1:4000/v1",
  "api_key_env": "LITELLM_MASTER_KEY",
  "model": "free/coding"
}
```

Use `--model free/private` for code you can't share. Freehand's own "gateway" mode picks the API
by model name (`claude-` names go to the Messages API); the router's lane names don't match those
patterns, so stay with `openai-chat` as above.

## Instruction files

Freehand reads `AGENTS.md` (or `CLAUDE.md`) and project skills **only in a folder you have
trusted**. The first interactive start in a folder asks. Headless runs don't ask, and an untrusted
folder runs without those files, so start it once interactively in each repo.

## Keeping it in check

- No CLI flag limits turns, cost or writable paths. They live in the session config
  (`max_turns`, `max_cost_usd`, `writable_roots`).
- A `pre_bash` hook in `~/.freehand/config.json` can refuse commands. `shell_environment_policy`
  keeps secrets out of the commands' environment; set it so `LITELLM_MASTER_KEY` isn't passed on.
- `freehand web` serves a web UI on `127.0.0.1` only. The URL it prints carries a token, and
  anyone with that URL can run commands as you, so don't share it or forward its port.
