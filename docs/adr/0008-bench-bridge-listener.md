# 0008. Bench-only router listener on the Docker bridge

Date: 2026-12-10. Status: accepted (built in P8).

## Context

Benchmark runners (Harbor) run each agent inside a Docker container. Inside a container,
`127.0.0.1` is the container itself, so a router bound to the host's `127.0.0.1` is unreachable.
Hard rule 5 says the router listens on `127.0.0.1` only.

## Decision

An exception, limited to benchmark runs: `router/compose.bench.yaml` adds a second listener on
the Docker bridge address only (normally `172.17.0.1:4000`). It is started for a bench run and
stopped after it. It never binds `0.0.0.0`. The VM firewall still blocks port 4000 from outside,
and the bench script refuses to start if 4000 answers on a public interface.

## Consequences

- Benchmark containers reach the router at `http://172.17.0.1:4000/v1`.
- Any container on that host can reach the router during a run; they still need the master key.
- Rule 5's wording names this exception, so it isn't mistaken for drift.
