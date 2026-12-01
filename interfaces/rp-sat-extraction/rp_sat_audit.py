#!/usr/bin/env python3
"""R_p — Recursive Spectral Extraction Map on CNF
Exact decision equivalence to SAT via existential elimination.
Explicit truth-table implementation (exponential space).
"""
import numpy as np
import itertools
import json
from datetime import datetime

def eval_clause(clause, assignment):
    """clause = list of (var_index, polarity) where polarity True means positive."""
    for var, pol in clause:
        if assignment[var] == pol:
            return True
    return False

def is_sat(phi, n_vars):
    """phi = list of clauses. Exhaustive check."""
    for bits in itertools.product([False, True], repeat=n_vars):
        if all(eval_clause(c, bits) for c in phi):
            return True
    return False

def truth_table(phi, n_vars):
    """Return array of size 2^n: 1 if satisfying."""
    table = np.zeros(1 << n_vars, dtype=np.float64)
    for i, bits in enumerate(itertools.product([False, True], repeat=n_vars)):
        if all(eval_clause(c, bits) for c in phi):
            table[i] = 1.0
    return table

def existential_elim(table, n_vars, var_idx):
    """Eliminate variable var_idx by OR of the two slices.
    table is indexed with bits in little-endian (var 0 = LSB).
    """
    size = 1 << n_vars
    new_size = size >> 1
    new_table = np.zeros(new_size, dtype=np.float64)
    mask = 1 << var_idx
    for i in range(new_size):
        low = i & (mask - 1)
        high = i & ~(mask - 1)
        idx0 = (high << 1) | low
        idx1 = idx0 | mask
        new_table[i] = max(table[idx0], table[idx1])
    return new_table

def recursive_extract(phi, n_vars):
    """R(Φ) via successive existential elimination."""
    table = truth_table(phi, n_vars)
    for v in range(n_vars):
        table = existential_elim(table, n_vars - v, 0)
    return float(table[0])

rng = np.random.default_rng(47)
results = []
n_instances = 160
max_vars = 8

for k in range(n_instances):
    n = int(rng.integers(3, max_vars + 1))
    m = int(rng.integers(n, 3 * n + 1))
    clauses = []
    for _ in range(m):
        width = int(rng.integers(2, 4))
        vars_ = rng.choice(n, size=width, replace=False)
        pols = rng.choice([False, True], size=width)
        clauses.append(list(zip(vars_.tolist(), pols.tolist())))
    sat_truth = is_sat(clauses, n)
    r_value = recursive_extract(clauses, n)
    correct = (r_value == 1.0) == sat_truth
    results.append({
        "n_vars": n,
        "n_clauses": m,
        "sat": sat_truth,
        "R": r_value,
        "correct": correct
    })

failed = sum(1 for r in results if not r["correct"])
sat_count = sum(1 for r in results if r["sat"])
unsat_count = n_instances - sat_count

audit = {
    "certificate": "RP-SAT-RECURSIVE-EXTRACTION-AUDIT-20261201",
    "timestamp": datetime.utcnow().isoformat() + "Z",
    "instances": n_instances,
    "failed_assertions": failed,
    "sat": sat_count,
    "unsat": unsat_count,
    "max_vars": max_vars,
    "representation": "explicit truth table, size 2^n",
    "decision_identity": "R(Φ) = 1 ⇔ Φ ∈ SAT",
    "complexity_status": "exponential space/time in explicit form; polynomial closure open",
    "numerical_residual_bound": 0.0
}

print(json.dumps({k: v for k, v in audit.items() if k != "instances"}, indent=2))
print(f"\nFailed: {failed}/{n_instances}")
print(f"SAT/UNSAT: {sat_count}/{unsat_count}")
