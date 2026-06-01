#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
if [ ! -x ".venv/bin/python" ]; then
  bash scripts/install_linux.sh
fi
. .venv/bin/activate
python -m streamlit run streamlit_app.py --server.address 127.0.0.1 --server.port 7860
