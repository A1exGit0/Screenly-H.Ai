#!/usr/bin/env bash
set -euo pipefail
umask 077
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
python=python3
if [[ -x "$root/.venv/bin/python" ]]; then python="$root/.venv/bin/python"; fi
cd "$root/backend"
exec "$python" -m uvicorn app.main:create_default_app --factory --host 127.0.0.1 --port "${SCREENLY_PORT:-8000}" --no-access-log
