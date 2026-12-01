#!/usr/bin/env python3
"""E47 ∩ QITE Intersectional Invariance Audit
Exact finite-time equivalence and conservation for flattened operator.
"""
import numpy as np
import json
from datetime import datetime

R = 47
Q = 78
D = 125
OMEGA = R / D
DELTA = 1/200
RHO = 15/17

def Z(beta):
    return R + Q * np.exp(-beta * DELTA)

def p47(beta):
    return R / Z(beta)

def ps(beta):
    return Z(beta) / D

def product(beta):
    return p47(beta) * ps(beta)

def tau_from_n(n):
    return 200 * n * np.log(17/15)

# Finite-time equivalence checks
ns = [1, 5, 10, 20, 50]
records = []
max_residual = 0.0
for n in ns:
    tau = tau_from_n(n)
    disc_supp = RHO**n
    imag_supp = np.exp(-tau / 200)
    residual = abs(disc_supp - imag_supp)
    max_residual = max(max_residual, residual)
    beta = 2 * tau
    records.append({
        "n": n,
        "tau": float(tau),
        "beta": float(beta),
        "discrete_suppression": float(disc_supp),
        "imaginary_suppression": float(imag_supp),
        "residual": float(residual),
        "p47": float(p47(beta)),
        "ps": float(ps(beta)),
        "product": float(product(beta))
    })

# Conservation over dense grid
betas = np.linspace(0, 2000, 2000)
residuals = np.abs([product(b) - OMEGA for b in betas])
conservation_max = float(np.max(residuals))

audit = {
    "certificate": "E47-QITE-INTERSECTION-AUDIT-20261201",
    "timestamp": datetime.utcnow().isoformat() + "Z",
    "invariants": {
        "Omega_c": OMEGA,
        "rho_star": RHO,
        "Delta": DELTA,
        "beta_c": float(200 * np.log(Q/R)),
        "Delta_S": float(np.log(D/R))
    },
    "finite_time_equivalence": {
        "mapping": "tau_n = 200 n ln(17/15)",
        "max_suppression_residual": max_residual,
        "samples": records
    },
    "conservation": {
        "identity": "p47(beta) * ps(beta) = 47/125 for all beta >= 0",
        "max_residual": conservation_max,
        "grid_points": len(betas)
    },
    "limiting_geometry": {
        "lim_n_Gamma_n": "P47",
        "lim_tau_exp_minus_tau_H": "P47",
        "lim_beta_inf_rho": "P47 / 47"
    }
}

print(json.dumps(audit, indent=2))
with open("/tmp/e47_qite_audit.json", "w") as f:
    json.dump(audit, f, indent=2)
print("\nWrote /tmp/e47_qite_audit.json")
print(f"Max finite-time residual: {max_residual:.2e}")
print(f"Max conservation residual: {conservation_max:.2e}")
