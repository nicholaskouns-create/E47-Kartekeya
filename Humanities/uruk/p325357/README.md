# CDLI P325357 certificate source

This independent humanities research artifact reconstructs the integer ledger
and the matrix reconciliation. The validator now resolves its inputs from the
checked-in BĀRÛ witness assets in a normal repository checkout, or uses the
original curation layout when all three legacy evidence files are present.
The arithmetic, certificate schema and preserved failed hypothesis are unchanged.

From the repository root, run with Python 3.10 or later (standard library only):

```sh
python3 Humanities/uruk/p325357/p325357_certify.py --output /tmp/P325357-replay.json
```

Omit `--output` to write the original certificate filename beside the script.
The checked-in public certificate is not overwritten by either default or the
example command. Compare the regenerated certificate with
`website/interfaces/baru/data/witnesses/URUK-P325357-AUDIT-002.json`; the
generation timestamp will differ, but the three source hashes, vector, matrices,
results and test entries should reproduce the archived values.

The original evidence bundle layout is retained for standalone use:
`p325357_cases.json` beside the script, and
`../evidence/cdli/P325357_current.atf` and
`../evidence/P325357_Audit_Certificate_URUK-P325357-AUDIT-001.json`.
