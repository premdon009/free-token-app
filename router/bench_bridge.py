"""Bench-only TCP forwarder: Docker bridge address -> the router on 127.0.0.1 (stdlib only).

Benchmark containers can't reach a router bound to the host's 127.0.0.1, so during a bench run
this listens on the Docker bridge address only and forwards to the router
(docs/adr/0008-bench-bridge-listener.md). Started by router/compose.bench.yaml; stop it after the run.

    BENCH_BIND=172.17.0.1 python3 bench_bridge.py

It refuses any address that isn't on a Docker bridge interface (docker0 or br-*) of this host,
so it can't be pointed at 0.0.0.0, the VM's own network or a public interface by mistake.
"""

import asyncio
import fcntl
import ipaddress
import os
import socket
import struct
import sys

BIND = os.environ.get("BENCH_BIND", "172.17.0.1")
PORT = int(os.environ.get("BENCH_PORT", "4000"))
TARGET = ("127.0.0.1", int(os.environ.get("ROUTER_PORT", "4000")))
DOCKER_NETS = ipaddress.ip_network("172.16.0.0/12")


def bridge_addresses() -> dict[str, str]:
    """IPv4 address of each Docker bridge interface on this host (docker0, br-<id>)."""
    found = {}
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        for name in os.listdir("/sys/class/net"):
            if name != "docker0" and not name.startswith("br-"):
                continue
            try:  # SIOCGIFADDR
                raw = fcntl.ioctl(s.fileno(), 0x8915, struct.pack("256s", name[:15].encode()))
            except OSError:
                continue  # no IPv4 address
            found[socket.inet_ntoa(raw[20:24])] = name
    return found


def check_bind(addr: str) -> None:
    ip = ipaddress.ip_address(addr)
    if ip not in DOCKER_NETS:
        sys.exit(f"refusing to listen on {addr}: only Docker bridge addresses in {DOCKER_NETS}")
    bridges = bridge_addresses()
    if addr not in bridges:
        sys.exit(f"refusing to listen on {addr}: not a Docker bridge address here (found: {bridges or 'none'})")


async def pipe(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    try:
        while data := await reader.read(65536):
            writer.write(data)
            await writer.drain()
    except (ConnectionError, asyncio.CancelledError):
        pass
    finally:
        writer.close()


async def handle(client_r: asyncio.StreamReader, client_w: asyncio.StreamWriter) -> None:
    try:
        up_r, up_w = await asyncio.open_connection(*TARGET)
    except OSError:
        client_w.close()
        return
    await asyncio.gather(pipe(client_r, up_w), pipe(up_r, client_w))


async def main() -> None:
    check_bind(BIND)
    server = await asyncio.start_server(handle, BIND, PORT)
    print(f"bench bridge: {BIND}:{PORT} -> {TARGET[0]}:{TARGET[1]}", flush=True)
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
