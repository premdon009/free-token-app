# Sandboxing agents

Coding agents run shell commands that a model wrote. Some ask before each command (Claude Code,
Codex, Cline by default); some never ask ([Freehand](../agents/freehand.md), and any agent in a
"yolo" or auto-approve mode). Run the second kind only inside one of the layers below, never on a
machine with keys or logins you care about.

## Layers, from simplest

| Layer | What it isolates | Needs | Use for |
|---|---|---|---|
| **A dedicated cloud VM** | Everything on your PC | A [cloud machine](index.md) | The baseline: the VM holds only `router/.env` and the repo |
| **A container** (Docker, devcontainer) | The VM's files and other processes; shares the VM's kernel | Docker (the bootstrap installs it) | Running an auto-approve agent on one repo |
| **A microVM** (Microsandbox) | Its own kernel per sandbox | `/dev/kvm` on the machine | Running untrusted code an agent wrote or downloaded |

Whichever you use, the agent inside reaches the router at `127.0.0.1:4000` only if it shares the
VM's network (`docker run --network host`). Don't pass `router/.env` into the sandbox; give the
agent `LITELLM_MASTER_KEY` and nothing else.

## Microsandbox

[Microsandbox](https://github.com/superradcompany/microsandbox) runs each sandbox as a small
libkrun virtual machine with its own kernel. It's **beta** (v0.8.4, 2026-11-30).

**It needs KVM.** Check first:

```bash
ls -l /dev/kvm        # missing = this machine can't run microVMs
```

Where KVM is available (checked 2026-12-10):

| Machine | `/dev/kvm` | Source |
|---|---|---|
| Oracle Always Free ARM (A1.Flex) | No: Ampere VMs don't support nested virtualization | [Oracle Linux blog](https://blogs.oracle.com/linux/post/kvm-nested-virtualization-in-oci) |
| Google Cloud E2 (including spot) | No: E2 and Arm VMs are excluded | [GCE nested virtualization](https://docs.cloud.google.com/compute/docs/instances/nested-virtualization/overview) |
| Google Cloud Intel N-series, created with `--enable-nested-virtualization` | Yes | Same page |
| GitHub Codespaces | Unknown: reports differ by image | Run `ls -l /dev/kvm` in the codespace |
| Your own Linux PC with VT-x/AMD-V | Usually yes | |

So on the recommended Oracle ARM VM, use containers; use Microsandbox on a GCP Intel VM with
nested virtualization when you need it.

Install (or `scripts/cloud_bootstrap.sh --microsandbox`, which skips it when KVM is missing):

```bash
curl -fsSL https://install.microsandbox.dev | sh
msb run python -- python3 -c "print('hello from a microVM')"
```

Give agents a sandbox tool through its MCP server. For Claude Code:

```bash
claude mcp add --transport stdio microsandbox -- npx -y microsandbox-mcp
```

Other MCP clients use the same command, `npx -y microsandbox-mcp`, as a stdio server. The agent
then runs code in a sandbox **through the tool**; its own shell commands still run on the host. To
confine the agent itself, run the agent inside a container or microVM instead.
