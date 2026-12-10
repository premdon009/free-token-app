# 0003. One account per provider, within its terms

Date: 2026-11-19. Status: accepted.

## Context

Free quotas are small. Popular tricks multiply them: many accounts per provider, key pools,
rotating keys, resold "free GPT/Claude keys", hosted third-party proxies. Most break provider
terms, can get every account banned, and resold keys are often stolen.

## Decision

One account per provider, used within its terms. The router falls back across *different*
providers; it never rotates keys within one. No resold keys. No hosted third-party proxy in the
default chain: each key goes from the owner's machine straight to its own provider.

## Consequences

- Total free capacity is the sum of one account per provider, and no more.
- The catalog lists gateway services, but the router leaves out those that forward to unnamed hosts.
- Subscription logins follow the same principle ([0006](0006-subscription-logins.md)).
