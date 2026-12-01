#!/usr/bin/env python3
"""Optional, unexecuted gate-level transpilation experiment.
Requires numpy, qiskit; potentially expensive 8-qubit dense-unitary synthesis.
Execute: python qiskit_transpile.py > qiskit_run.json
"""
import json
from qiskit import QuantumCircuit,transpile
from qiskit.quantum_info import Operator
from e47_sector_synthesis_validation import U,Uperp
out={}
for label,mat in (("U_256",U),("U_Pi_256",Uperp)):
    qc=QuantumCircuit(8)
    qc.unitary(Operator(mat),list(range(8)),label=label)
    decomposed=transpile(qc,basis_gates=["cx","u3"],optimization_level=3)
    out[label]={"depth":decomposed.depth(),"gate_counts":dict(decomposed.count_ops())}
print(json.dumps(out,indent=2,sort_keys=True))
