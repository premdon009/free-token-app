# 0004. LiteLLM image pin policy

Date: 2026-11-19. Status: accepted.

## Context

LiteLLM shipped credential-stealing releases on 2026-03-24 (1.82.7, 1.82.8) and 2026-10-21
(1.107.0 and the `latest` / `main-stable` Docker tags). The container holds every provider key.

## Decision

- Pin `router/compose.yaml` by digest to a release at least 7 days old with no known advisory.
  Never `latest`.
- Exception: if that release has a high or critical advisory, pin the oldest fixed release that
  is at least 24 hours old. `scripts/pin_image.py` does this and prints `EXCEPTION`.
- Renovate proposes bumps; a human checks the advisory feed before merging.
- The container gets only provider keys (no cloud credentials, no home mount) and listens on
  `127.0.0.1` only, master key required. The one other listener is the bench-only bridge in
  [0008](0008-bench-bridge-listener.md).

## Consequences

- A compromised release has a week to be noticed before it can reach this repo.
- Fixes for serious advisories can arrive within a day.
- Updates take a human step.
