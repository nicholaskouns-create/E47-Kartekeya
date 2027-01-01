#!/usr/bin/env bash
# Rebuild the Python, Coq and Lean receipts for Alpha from Omega (grammar sentence).
# Needs python3 with numpy, sympy, mpmath; coqc 8.18; lean 4.19 (core only, no Mathlib).
set -euo pipefail
cd "$(dirname "$0")"; here=$PWD
python3 alpha_from_omega.py > alpha_from_omega_receipt.txt
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cp ../../../website/interfaces/invariant-grammar/{InvariantGrammar,QuinaryPiLimit,Sentences}.v AlphaFromOmega.v "$tmp"/
if grep -nE '\b(Admitted|admit|Axiom|Parameter|Hypothesis)\b' AlphaFromOmega.v; then echo "unproved statement" >&2; exit 1; fi
if grep -nE '\b(sorry|axiom|native_decide)\b' AlphaFromOmegaCore.lean; then echo "unproved statement" >&2; exit 1; fi
( cd "$tmp"; for f in InvariantGrammar QuinaryPiLimit Sentences; do coqc -q $f.v >/dev/null; done; coqc -q AlphaFromOmega.v > coq.log )
lean AlphaFromOmegaCore.lean > "$tmp/lean.log"
{
  echo "Alpha from Omega · Coq and Lean receipt"; echo "generated (UTC): $(date -u +%Y-%m-%dT%H:%M:%SZ)"; echo
  coqc --version | head -1
  echo "sha256: $(sha256sum AlphaFromOmega.v | cut -d' ' -f1)  AlphaFromOmega.v"
  echo "results: $(grep -cE '^(Theorem|Lemma|Corollary) ' AlphaFromOmega.v), none admitted"
  echo "axioms used:"; grep -oE '^[A-Za-z_.]*(sig_[a-z_]+|functional_extensionality_dep|classic)' "$tmp/coq.log" | sort -u | sed 's/^/  /'; echo
  lean --version
  echo "sha256: $(sha256sum AlphaFromOmegaCore.lean | cut -d' ' -f1)  AlphaFromOmegaCore.lean"
  echo "results: $(grep -cE '^theorem ' AlphaFromOmegaCore.lean), none left open"; cat "$tmp/lean.log"
} > alpha_from_omega_proof_receipt.txt
echo "receipts written in $here"
