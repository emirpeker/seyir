#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
if [[ ! -x .venv/bin/python ]]; then
  python3 -m venv .venv
fi
if ! .venv/bin/python -c 'import streamlit, onnxruntime, numpy, PIL' 2>/dev/null; then
  .venv/bin/python -m pip install -r requirements.txt
fi
if curl --silent --fail --max-time 2 http://127.0.0.1:8511/_stcore/health >/dev/null; then
  open 'http://127.0.0.1:8511'
else
  exec .venv/bin/python -m streamlit run app.py --server.headless=false --server.address=127.0.0.1 --server.port=8511
fi
