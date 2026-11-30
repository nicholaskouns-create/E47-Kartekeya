# Claude validation data · 30 November 2026

Ledger entry: [CLAUDE_EXECUTION_SUMMARY_2026-11-30.md](../CLAUDE_EXECUTION_SUMMARY_2026-11-30.md) · companion entry: [GROK_EXECUTION_SUMMARY_2026-11-30.md](../GROK_EXECUTION_SUMMARY_2026-11-30.md) · live page: [Spectral Ledger](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/spectral-ledger/)

| File | What it holds |
| --- | --- |
| [`independent_validation.py`](independent_validation.py) | The independent reconstruction of E₄₇ and the AES census: 24 checks, Python standard library plus numpy for the AES part |
| [`results.json`](results.json) | Its machine-readable record: every check, both spectra, the AES census in the listed basis and in six other bases, and the comparison with Binomial(39, ½) |
| [`validation_log_2026-11-30.txt`](validation_log_2026-11-30.txt) | The SHA-256 hashes of every input, the re-runs of `validate.py`, `verify_sbox_graph.py` and `aes_spectrum.py`, and the independent run |
| [`MANIFEST.sha256`](MANIFEST.sha256) | SHA-256 of every file here and of every input they read |

## Re-run

From the repository root:

```sh
python3 validation/claude-2026-11-30/independent_validation.py \
        research/e47/formalism-2026-11-29/aes-spectrum/aes_sbox_mq.txt --json results.json
python3 research/e47-quantum-energy/validate.py
cd research/e47/formalism-2026-11-29/aes-spectrum && python3 verify_sbox_graph.py && python3 aes_spectrum.py
```

The first command should end `24/24 checks passed`, and its `results.json` should match the one here. Key generation is not involved, so every number reproduces exactly, including the seeded random bases.
