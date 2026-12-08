# E47 finite-memory extension

Run `python validate.py` (NumPy, SymPy); `python empirical.py` (NumPy, scikit-learn); `node sensor-test.cjs`. The exact matrix recurrence and sharpness example are synthetic. The historical benchmark tests the fidelity of the finite-memory representation to a fitted 125-lag predictor, not an intrinsic accuracy advantage. The sensor HTML supports prospective physical acquisition; its software-only test is not physical validation. The sensor page requires a browser with motion sensor permission and may require HTTPS.

Dual-prover evidence: https://github.com/nicholaskouns-create/E47-Kartekeya/actions/runs/47987273941 (Lean 4.35.0 and Coq 8.18.0 passed). Proof scope: linear readout commutes with polynomial evaluation; annihilator transfers to the memory sequence, and scalar reflection identity. Cayley–Hamilton existence, full forced recurrence and sharpness are mathematical derivations and exact tests, not compiler-formalized in this run.
