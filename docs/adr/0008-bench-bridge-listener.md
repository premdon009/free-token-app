# 0008. Bench-only router listener on the Docker bridge

Date: 2026-12-10. Status: accepted (built 2026-12-10, P8).

## Context

Benchmark runners (Harbor) run each agent inside a Docker container. Inside a container,
`127.0.0.1` is the container itself, so a router bound to the host's `127.0.0.1` is unreachable.
Hard rule 5 says the router listens on `127.0.0.1` only.

## Decision

An exception, limited to benchmark runs: `router/compose.bench.yaml` adds a second listener on
the Docker bridge address only (normally `172.17.0.1:4000`). It is a small TCP forwarder
(`router/bench_bridge.py`) in the same pinned image, holding no keys, so LiteLLM itself still binds
`127.0.0.1` only. It is started for a bench run and stopped after it. It refuses any address that
isn't on a Docker bridge interface (`docker0`, `br-*`), so it can't bind `0.0.0.0` or a public
interface. The VM firewall still blocks port 4000 from outside. `pin_image.py --check` fails if the
two compose files pin different images. How to run it: [benchmarks](../bench/index.md).

## Consequences

- Benchmark containers reach the router at `http://172.17.0.1:4000/v1`.
- Any container on that host can reach the router during a run; they still need the master key.
- Rule 5's wording names this exception, so it isn't mistaken for drift.
