# 0007. Cloud development host, reached over SSH

Date: 2026-12-10. Status: accepted.

## Context

The owner's home PC is too old to run agents, Docker and the router. Development has to happen
on a cloud machine, with the PC or a phone only connecting to it. Several free or credit-funded
hosts exist (compared in [cloud development](../cloud/index.md)).

## Decision

- One cloud VM runs the router and the agents. The default is an Oracle Always Free ARM VM
  (on all the time, no cost). Benchmarks run on a short-lived x86 VM paid from the Google AI Pro
  Cloud credit. Codespaces is the no-setup backup.
- The router still listens on `127.0.0.1` only. The VM firewall allows SSH (22) inbound and
  nothing else. The owner reaches the router, Orca's agents and any web UI through
  `ssh -L` tunnels.
- Keys live in `router/.env` on the VM, mode 600, pasted by the owner.

## Consequences

- Nothing listens publicly, so a leaked master key alone isn't enough to use the router.
- The VM is also the sandbox for agents with no sandbox of their own.
- Free hosts change their limits; the cloud page records a source and date for each.
