#!/usr/bin/env bash
# Rebuild AlphaVariational.v and write coqc_receipt.txt next to it.
# Usage: bash coq_receipt.sh   (needs coqc 8.18 or later on PATH)
set -euo pipefail
cd "$(dirname "$0")"

if grep -nE '\b(Admitted|admit|Axiom|Parameter|Hypothesis)\b' AlphaVariational.v; then
  echo "AlphaVariational.v contains an unproved statement" >&2
  exit 1
fi

start=$(date +%s.%N)
log=$(coqc -q AlphaVariational.v 2>&1)
end=$(date +%s.%N)

expected='ClassicalDedekindReals.sig_forall_dec
ClassicalDedekindReals.sig_not_dec
Classical_Prop.classic
FunctionalExtensionality.functional_extensionality_dep'
found=$(printf '%s\n' "$log" | grep -oE '^[A-Za-z_]+\.[A-Za-z_.]+' | sort -u)
if [ "$found" != "$expected" ]; then
  echo "unexpected axiom set:" >&2
  printf '%s\n' "$found" >&2
  exit 1
fi

{
  echo "AlphaVariational.v · Coq receipt"
  echo "generated (UTC): $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  coqc --version
  echo "sha256: $(sha256sum AlphaVariational.v | cut -d' ' -f1)  AlphaVariational.v"
  echo "command: coqc -q AlphaVariational.v"
  echo "exit status: 0"
  printf 'elapsed: %.2f s\n' "$(echo "$end - $start" | bc)"
  echo
  echo "Results checked: $(grep -cE '^(Theorem|Lemma|Corollary) ' AlphaVariational.v); none admitted, no axioms declared in the file."
  grep -E '^(Theorem|Lemma|Corollary) ' AlphaVariational.v | sed -E 's/^(Theorem|Lemma|Corollary) ([A-Za-z0-9_]+).*/  \1 \2/'
  echo
  echo "Axioms used by the headline results (the standard axioms of Coq's"
  echo "classical real numbers; nothing specific to this development):"
  printf '%s\n' "$found" | sed 's/^/  /'
  echo
  echo "Full Print Assumptions output:"
  printf '%s\n' "$log"
} > coqc_receipt.txt

rm -f AlphaVariational.glob AlphaVariational.vo AlphaVariational.vok AlphaVariational.vos \
      .AlphaVariational.aux .lia.cache .nia.cache .nra.cache
echo "wrote coqc_receipt.txt"
