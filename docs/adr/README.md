# Architecture decision records

One short file per decision that should keep its reason: `NNNN-short-title.md`, numbered in
order. Each has the same three sections:

- **Context**: the situation that forced a decision.
- **Decision**: what was decided.
- **Consequences**: what follows, good and bad.

Write one when the decision is made, so it isn't argued again or lost. A later ADR that changes
an earlier one says "Supersedes NNNN", and the earlier one gets "Superseded by NNNN" at the top.

## Index

- [0001-litellm-router.md](0001-litellm-router.md): LiteLLM in Docker as the router engine, with
  Bifrost as the named fallback.
- [0002-two-yaml-sources.md](0002-two-yaml-sources.md): `providers.yml` and `plans.yml` are the
  only sources; every page, config and router file is generated from them.
- [0003-one-account-per-provider.md](0003-one-account-per-provider.md): one account per
  provider within its terms; fall back across providers, never rotate keys.
- [0004-image-pin-policy.md](0004-image-pin-policy.md): LiteLLM pinned by digest to a release
  at least 7 days old, with a 24-hour exception for high/critical fixes.
- [0005-training-and-private-lane.md](0005-training-and-private-lane.md): record
  `trains_on_prompts` for every provider; `free/private` uses only `no`.
- [0006-subscription-logins.md](0006-subscription-logins.md): Claude Code may pass its own
  subscription login through the router; the router never holds or serves a subscription login.
- [0007-cloud-host-and-ssh-tunnel.md](0007-cloud-host-and-ssh-tunnel.md): development runs on a
  cloud VM; the router stays on `127.0.0.1` and is reached over an SSH tunnel.
- [0008-bench-bridge-listener.md](0008-bench-bridge-listener.md): during benchmark runs only, a
  second router listener on the Docker bridge address so benchmark containers can reach it.
