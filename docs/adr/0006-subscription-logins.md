# 0006. Subscription logins and the router

Date: 2026-12-10. Status: accepted.

## Context

The owner has a Claude subscription and a Google AI Pro subscription (Jio bundle) and asked to
put those logins behind the router, so every agent could use them.

- Anthropic's [legal and compliance page](https://code.claude.com/docs/en/legal-and-compliance)
  says subscription OAuth is for "ordinary use of Claude Code and other native Anthropic
  applications", that developers "may not collect, store, or intermediate Claude.ai credentials",
  and that others may not "route requests through Free, Pro, Max, or Ultra plan credentials".
  Its [LLM gateway page](https://code.claude.com/docs/en/llm-gateway) describes Claude Code
  sending its own login through a gateway, which must forward `Authorization` and the OAuth
  `anthropic-beta` header.
- Google's Gemini CLI terms forbid using its OAuth login from third-party tools; Antigravity,
  which replaced it, carries the same restriction for its subscription login.

## Decision

- **Allowed:** the owner's own, unmodified Claude Code, logged in with the subscription, may send
  its requests through the router on a pass-through route, so one endpoint logs everything. The
  login stays in Claude Code and usage counts against the subscription.
- **Not allowed:** the router storing a Claude or Google subscription token, or serving one to
  other tools (opencode, Freehand, Orca-run agents, apps). Those use API keys or free lanes.
- Antigravity runs as its own agent on its own quota, outside the router.

## Consequences

- Subscription quota only helps in the vendor's own tools. Other agents get free lanes, or a
  paid API key if the owner buys one.
- Avoids a ban on accounts the owner depends on.
