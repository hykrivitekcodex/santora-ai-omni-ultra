#!/usr/bin/env bash
set -euo pipefail

MODEL_NAME="${1:-santora-omni:7.8.9}"
GGUF_PATH="${2:-models/gguf/santora-omni-7.8.9.Q4_K_M.gguf}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if ! command -v ollama >/dev/null 2>&1; then
  echo "Ollama is not installed. Install it from https://ollama.com/download, then rerun this script." >&2
  exit 1
fi

if [ ! -f "$ROOT/$GGUF_PATH" ]; then
  echo "GGUF not found at $GGUF_PATH. Run fine_tune.py with --save-gguf or place the GGUF there." >&2
  exit 1
fi

TMP_MODELFILE="$(mktemp)"
sed "s|^FROM .*|FROM $ROOT/$GGUF_PATH|" "$ROOT/ollama/Modelfile" > "$TMP_MODELFILE"
ollama create "$MODEL_NAME" -f "$TMP_MODELFILE"
ollama show "$MODEL_NAME"
echo "Run: ollama run $MODEL_NAME"
