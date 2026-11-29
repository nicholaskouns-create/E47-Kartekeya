# Encrypted E₄₇ / AES-256-GCM / PQC research archive

**Contents:** `e47-pqc-primitives.aes256gcm.json` is AES-256-GCM ciphertext of a zlib-compressed Unicode Markdown monograph, with NIST primitives, mathematical E₄₇ formalism, a proposed integration, and an evidence-boundary ledger. The file also contains a public nonce, AAD, and plaintext SHA-256 checksum. **No decryption key is committed.**

**Security boundary:** This is an encrypted archival document, not a private GitHub directory. The branch and ciphertext remain readable on public GitHub. The 256-bit random key was generated separately and must be retained privately. Do not put the key in GitHub, Actions logs, Pages, issues, or pull requests.

Decrypt locally:

```bash
python -m pip install cryptography
python secure-artifacts/decrypt_e47_note.py secure-artifacts/e47-pqc-primitives.aes256gcm.json --key-file /private/location/e47-pqc-primitives.key --output e47-pqc-primitives.md
```

The key file contains one base64-encoded 32-byte random AES key. Verify the resulting plaintext SHA-256 against the envelope. The standardized security claim attaches to ML-KEM / HKDF / AES-256-GCM / ML-DSA in properly designed implementations; public E₄₇ spectral invariants do not establish PQ security by themselves.

**Branch:** `encrypted/e47-pqc-primitives-20261128`. This branch is separate from the deployed GitHub Pages default branch and has not been merged.
