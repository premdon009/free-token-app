# 0002. Two YAML sources; everything else is generated

Date: 2026-11-19 (plans.yml added 2026-11-20). Status: accepted.

## Context

Free-tier limits, models and terms change every few weeks. The same facts appear in the catalog
pages, the router config, agent configs and the lanes page. Hand-kept copies drift.

## Decision

`providers.yml` (free tiers and the router) and `plans.yml` (paid plans) are the only sources.
Generators write every catalog page, `docs/paid/`, `router/litellm.yaml`, `router/.env.example`,
`configs/*` and `docs/router/lanes.md`. Each generator has `--check`, run in CI. `plans.yml` never
feeds the router. Every provider row needs `limits_source` and `last_verified`; every plan row
needs `pricing_source` and `last_verified`.

## Consequences

- One edit updates the docs, the router and the agent configs together.
- Generated files can't be fixed by hand; a wrong page means a wrong row or a wrong generator.
- Merges of generated files are resolved by regenerating, not by hand
  ([AI workflow §6](../AI_WORKFLOW.md#6-several-agents-at-once)).
