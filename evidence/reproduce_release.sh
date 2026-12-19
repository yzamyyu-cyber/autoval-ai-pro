#!/usr/bin/env bash
# Run from a fresh checkout of the published tag, without a live account or paid API.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
TAG=v1.0.1
COMMIT="$(git rev-parse HEAD)"
if [[ "$(git rev-parse "$TAG^{commit}")" != "$COMMIT" ]]; then
  echo "Checkout $TAG before running this script." >&2
  exit 1
fi
if [[ -n "$(git status --porcelain)" ]]; then
  echo "Use a clean checkout of $TAG; do not overwrite your current development work." >&2
  exit 1
fi
OUT="$ROOT/outputs/release-reproduction"
if [[ -e "$OUT" ]]; then
  echo "Reproduction output already exists. Use a new clone (or move the old output)." >&2
  exit 1
fi
mkdir -p "$OUT"
exec > >(tee "$OUT/reproduction.log") 2>&1
set -x
date -u '+%Y-%m-%dT%H:%M:%SZ'
printf 'tag=%s\ncommit=%s\n' "$TAG" "$COMMIT"
uname -srm
git --version
PYTHON="${PYTHON:-python3}"
"$PYTHON" --version
"$PYTHON" -m venv "$OUT/venv"
PY="$OUT/venv/bin/python"
"$PY" -m pip install -r requirements.txt
"$PY" -m pip check
"$PY" -m pip freeze > "$OUT/dependencies.txt"
"$PY" -c 'import autoval; assert autoval.__version__ == "1.0.1"; print("AutoVal software", autoval.__version__)'
# Prevent account configuration or environment-dependent overrides in offline examples.
unset SEC_USER_AGENT RESTRICTED_IN_SHORT_TERM_USD AUTOVAL_MARKET_MODE AUTOVAL_LLM_API_KEY AUTOVAL_LLM_BASE_URL AUTOVAL_LLM_MODEL
export AUTOVAL_PUBLIC_DEMO=1 AUTOVAL_LLM_USE_RUNTIME_CONFIG=0
"$PY" evidence/offline_run.py run_analysis.py --mode demo --ticker DEMO --output "$OUT/demo"
"$PY" evidence/offline_run.py verify_output.py --analysis "$OUT/demo/analysis.json"
"$PY" evidence/offline_run.py evidence/batch_verify.py
cp evidence/reference_comparison.csv "$OUT/reference_comparison.csv"
"$PY" evidence/offline_run.py -m pytest -o addopts='' -q
git status --short
set +x
echo "CLI reproduction passed. WorkSwarm import/execution is a separate required check."
