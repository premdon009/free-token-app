#!/usr/bin/env bash
# Set up a Debian/Ubuntu machine (amd64 or arm64) to run the router and coding agents.
# Safe to run again; it skips what is already done. Run it from a clone of this repo:
#
#   scripts/cloud_bootstrap.sh                  # git, Docker + compose, uv, uv sync, router/.env
#   scripts/cloud_bootstrap.sh --freehand       # also Microsoft Freehand (no sandbox: VM only)
#   scripts/cloud_bootstrap.sh --microsandbox   # also microsandbox, only if /dev/kvm exists
#   scripts/cloud_bootstrap.sh --bench          # also Harbor, for benchmarks (docs/bench/index.md)
#
# It never prints router/.env. It fills LITELLM_MASTER_KEY with a random value if empty and
# leaves every provider key for you to paste. Docs: docs/cloud/setup.md
set -euo pipefail

UV_VERSION="0.13.13"
FREEHAND_VERSION="${FREEHAND_VERSION:-}"     # empty = latest; pin once tested
HARBOR_VERSION="0.28.0"

want_freehand=0 want_msb=0 want_bench=0
for arg in "$@"; do
  case "$arg" in
    --freehand) want_freehand=1 ;;
    --microsandbox) want_msb=1 ;;
    --bench) want_bench=1 ;;
    -h|--help) sed -n '2,12p' "$0"; exit 0 ;;
    *) echo "unknown option: $arg" >&2; exit 2 ;;
  esac
done

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
say() { printf '\n== %s\n' "$*"; }
SUDO=""; [ "$(id -u)" -eq 0 ] || SUDO="sudo"

# --- OS check --------------------------------------------------------------
# shellcheck disable=SC1091
. /etc/os-release
case "${ID:-}" in
  ubuntu|debian) ;;
  *) echo "Only Ubuntu and Debian are supported (found ${ID:-unknown})." >&2; exit 1 ;;
esac
ARCH="$(dpkg --print-architecture)"
say "System: $PRETTY_NAME ($ARCH)"

# --- Base packages ---------------------------------------------------------
say "Base packages"
$SUDO apt-get update -qq
$SUDO apt-get install -y -qq git curl ca-certificates gnupg iproute2 >/dev/null

# --- Docker (official apt repo) -------------------------------------------
if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
  say "Docker: already installed ($(docker --version))"
else
  say "Docker: installing from download.docker.com"
  $SUDO install -m 0755 -d /etc/apt/keyrings
  curl -fsSL "https://download.docker.com/linux/${ID}/gpg" | $SUDO gpg --dearmor --yes -o /etc/apt/keyrings/docker.gpg
  $SUDO chmod a+r /etc/apt/keyrings/docker.gpg
  echo "deb [arch=${ARCH} signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/${ID} ${VERSION_CODENAME} stable" \
    | $SUDO tee /etc/apt/sources.list.d/docker.list >/dev/null
  $SUDO apt-get update -qq
  $SUDO apt-get install -y -qq docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin >/dev/null
  if [ -n "$SUDO" ] && ! id -nG | grep -qw docker; then
    $SUDO usermod -aG docker "$USER"
    echo "Added $USER to the docker group: log out and back in before using docker without sudo."
  fi
fi

# --- uv --------------------------------------------------------------------
export PATH="$HOME/.local/bin:$PATH"
if command -v uv >/dev/null 2>&1; then
  say "uv: already installed ($(uv --version))"
else
  say "uv: installing $UV_VERSION"
  curl -LsSf "https://astral.sh/uv/${UV_VERSION}/install.sh" | sh
fi

# --- Repo deps -------------------------------------------------------------
say "Python deps (uv sync --locked)"
(cd "$REPO" && uv sync --locked)

# --- router/.env -----------------------------------------------------------
ENV_FILE="$REPO/router/.env"
if [ ! -f "$ENV_FILE" ]; then
  say "router/.env: creating from .env.example"
  (umask 077 && cp "$REPO/router/.env.example" "$ENV_FILE")
fi
chmod 600 "$ENV_FILE"
if grep -q '^LITELLM_MASTER_KEY=$' "$ENV_FILE"; then
  key="sk-$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
  sed -i "s|^LITELLM_MASTER_KEY=$|LITELLM_MASTER_KEY=${key}|" "$ENV_FILE"
  unset key
  echo "Filled LITELLM_MASTER_KEY with a random value (not shown)."
fi
echo "router/.env is mode $(stat -c %a "$ENV_FILE"). Paste provider keys into it yourself."

# --- Port 4000 must not be public -------------------------------------------
if ss -ltnH 2>/dev/null | awk '{print $4}' | grep -Eq '^(0\.0\.0\.0|\*|\[::\]):4000$'; then
  echo "WARNING: something listens on port 4000 on all interfaces. The router must bind 127.0.0.1 only." >&2
fi

# --- Optional: Freehand ----------------------------------------------------
if [ "$want_freehand" -eq 1 ]; then
  say "Freehand"
  spec="freehand-ai${FREEHAND_VERSION:+==$FREEHAND_VERSION}"
  uv tool install --upgrade "$spec"
  echo "Freehand has no sandbox: run it only on this VM or in a container (docs/agents/freehand.md)."
fi

# --- Optional: microsandbox ------------------------------------------------
if [ "$want_msb" -eq 1 ]; then
  say "microsandbox"
  if [ -e /dev/kvm ]; then
    curl -fsSL https://install.microsandbox.dev | sh
    if ! [ -r /dev/kvm ] || ! [ -w /dev/kvm ]; then
      $SUDO usermod -aG kvm "$USER"
      echo "Added $USER to the kvm group: log out and back in."
    fi
  else
    echo "Skipped: /dev/kvm is missing, so this machine can't run microVMs. Use the VM itself or"
    echo "Docker as the sandbox (docs/cloud/sandboxing.md)."
  fi
fi

# --- Optional: Harbor (benchmarks) -----------------------------------------
if [ "$want_bench" -eq 1 ]; then
  say "Harbor $HARBOR_VERSION"
  uv tool install --upgrade "harbor==${HARBOR_VERSION}"
fi

say "Next steps"
cat <<EOF
1. Paste your provider keys into router/.env (one account per provider).
2. Start the router:   docker compose -f router/compose.yaml up -d
3. Check it:          uv run --env-file router/.env python scripts/probe_keys.py --router
4. From your PC:      ssh -N -L 4000:127.0.0.1:4000 <user>@<this-vm>   (never open port 4000)
EOF
