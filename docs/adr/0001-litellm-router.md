# 0001. LiteLLM as the router engine

Date: 2026-11-19. Status: accepted.

## Context

Coding agents and the owner's apps need one local endpoint that speaks both the OpenAI API (apps,
Cline, aider, opencode) and the Anthropic Messages API (Claude Code), and falls back from one free
provider to the next on 429s and errors. Candidates: LiteLLM, Bifrost, claude-code-router,
Free-LLM Router ([related projects](../related.md)).

## Decision

Run the LiteLLM proxy in Docker, configured by a generated `router/litellm.yaml`. Bifrost
(Go, Apache-2.0) is the named fallback: if LiteLLM fails the live checks or has another incident,
write a second generator for Bifrost from the same `providers.yml`.

## Consequences

- Widest provider coverage, both APIs from one process, fallbacks and cooldowns built in.
- LiteLLM shipped credential-stealing releases twice in 2026, so it is fenced: pinned by digest
  ([0004](0004-image-pin-policy.md)), only provider keys, `127.0.0.1` only.
- Switching engines costs one generator, not a rewrite, because the source data is engine-neutral.
