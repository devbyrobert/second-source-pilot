#!/bin/sh
# Repeats the score of every saved answer. No model call, no key, no cost.
set -eu
cd "$(dirname "$0")"
VENV="${VENV:-.venv}"
if [ ! -x "$VENV/bin/python" ]; then
  if command -v uv >/dev/null; then uv venv -q --python 3.12 "$VENV"; else python3.12 -m venv "$VENV"; fi
fi
if command -v uv >/dev/null; then
  uv pip install -q --python "$VENV/bin/python" --only-binary=:all: --index-url https://pypi.org/simple -r harness/requirements.txt
else
  "$VENV/bin/python" -m pip install -q --only-binary=:all: -r harness/requirements.txt
fi
for t in replay test_api_run test_paired; do
  env -i PATH="$PATH" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
    "$VENV/bin/python" -B "harness/$t.py"
done
env -i PATH="$PATH" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
  "$VENV/bin/python" -B run2/repeat.py
echo "REPEAT OK"
