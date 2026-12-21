#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
export OPENBLAS_NUM_THREADS=1
python validate.py
lean --version
lean SpectralIdentityTransport.lean
coqc --version
cp SpectralIdentityTransport.v "$work/"
(cd "$work"; coqc -q SpectralIdentityTransport.v)
existing=../exact_projector
if [[ -d "$existing" ]]; then
  python "$existing/validate_exact_projector.py"
  lean "$existing/E47VariationalAndProjector.lean"
  cp "$existing/E47VariationalAndProjector.v" "$work/"
  (cd "$work"; coqc -q E47VariationalAndProjector.v)
fi
