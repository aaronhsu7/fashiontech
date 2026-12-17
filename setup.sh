#!/usr/bin/env bash
# Install both halves of the local demo without changing global packages.
set -euo pipefail
cd -- "$(dirname -- "$0")"

fail() {
  printf 'Setup stopped. %s\n' "$1" >&2
  exit 1
}

# Check both projects before changing either environment.
for file in src/backend/{pyproject.toml,uv.lock} src/frontend/{.nvmrc,package.json,package-lock.json}; do
  [[ -f "$file" ]] || fail "Missing $file. Run setup from a complete FashionTech checkout."
done
node_version=$(<src/frontend/.nvmrc)

printf '\n[1/2] Installing backend dependencies…\n'
(
  cd src/backend
  export UV_PROJECT_ENVIRONMENT="$PWD/.venv"
  if [[ -x .venv-tools/bin/uv ]]; then
    uv_bin=.venv-tools/bin/uv
  elif command -v uv >/dev/null; then
    uv_bin=uv
  else
    python_bin=python3.12
    if ! command -v "$python_bin" >/dev/null; then
      python_bin=python3
    fi
    "$python_bin" -c 'import sys; sys.exit(sys.version_info[:2] != (3, 12))' 2>/dev/null ||
      fail "Install Python 3.12 with venv support or install uv, then rerun ./setup.sh."
    "$python_bin" -m venv .venv-tools
    .venv-tools/bin/python -m pip install --disable-pip-version-check uv==0.13.17
    uv_bin=.venv-tools/bin/uv
  fi
  "$uv_bin" sync --locked --python 3.12

  printf '\n[2/2] Installing frontend dependencies in a Node.js environment…\n'
  node_env="$PWD/../frontend/.nodeenv"
  if [[ ! -f "$node_env/bin/activate" || ! -x "$node_env/bin/npm" ||
        "$("$node_env/bin/node" --version 2>/dev/null || true)" != "v$node_version" ]]; then
    # Run nodeenv itself in a disposable environment, outside the API dependencies.
    "$uv_bin" run --no-project --isolated --python .venv/bin/python --with nodeenv==1.12.0 \
      nodeenv --config-file '' --node="$node_version" --isolate-npm --force "$node_env"
  fi
)

(
  cd src/frontend
  source .nodeenv/bin/activate
  [[ "$(command -v node)" == "$PWD/.nodeenv/bin/node" && "$(command -v npm)" == "$PWD/.nodeenv/bin/npm" ]] ||
    fail "Could not activate the local Node.js environment."
  npm ci --include=dev
)

cat <<'EOF'

Setup complete. Open two terminals at the FashionTech repository root.

Terminal 1 — backend
  cd src/backend
  source .venv/bin/activate
  python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log

Terminal 2 — frontend
  cd src/frontend
  source .nodeenv/bin/activate
  npm run dev

Once both services are ready, open http://127.0.0.1:3000
EOF
