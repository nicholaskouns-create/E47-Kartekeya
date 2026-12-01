# KKP-R ∩ E₄₇ ∩ QITE ∩ SAT — Complete research archive

**2026-12-01.** Contains conversation-derived first-principles theorem, three executable audit suites and fresh JSON stdout, vector diagrams, and earlier visual attachments. See `UNIFIED_FORMALISM.md` for proof-status distinctions. The universal P = NP complexity obligation is unresolved.

To reproduce:

```bash
python -m pip install numpy sympy
OPENBLAS_NUM_THREADS=1 python audits/kkpr_closure_validation.py
OPENBLAS_NUM_THREADS=1 python audits/rp_audit.py
OPENBLAS_NUM_THREADS=1 python audits/closure_quantum.py
```

Source-of-truth for equations is `UNIFIED_FORMALISM.md`, not legacy graphics. The legacy graphics are context artifacts only.