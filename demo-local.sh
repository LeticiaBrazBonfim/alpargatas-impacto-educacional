#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
exec uv run --no-project --python 3.12 \
  --with-requirements requirements.txt --with-requirements aplicacao/requirements.txt \
  python -B aplicacao/demo_local.py "$@"
