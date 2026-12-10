# 0005. Record training on prompts; a private lane

Date: 2026-11-19. Status: accepted.

## Context

Many free tiers are paid for with prompts: the provider trains on them or records them. Owners
need to know which lane is safe for code they can't share.

## Decision

Every provider row records `trains_on_prompts` (`no`, `opt-out`, `yes`, `unknown`). The
`free/private` lane uses only `no` providers, then local Ollama; the generator refuses anything
else in that lane. Other lanes may include providers that train, and the docs say so.

## Consequences

- `free/private` is smaller and weaker than `free/coding`.
- Work is routed by what the data is ([terms and privacy](../terms-and-privacy.md#which-work-goes-where)),
  not by price.
