#!/usr/bin/env python3
"""Decrypt E47 AES-256-GCM archival note using an out-of-repository key file."""
from pathlib import Path
import argparse
import base64
import hashlib
import json
import zlib

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

parser = argparse.ArgumentParser(description="Decrypt E47 PQC research note")
parser.add_argument("archive", type=Path, help="Path to encrypted JSON envelope")
parser.add_argument("--key-file", type=Path, required=True, help="Local base64 256-bit key file")
parser.add_argument("--output", type=Path, default=Path("e47-pqc-primitives.md"))
args = parser.parse_args()
doc = json.loads(args.archive.read_text(encoding="utf-8"))
assert doc["cipher"] == "AES-256-GCM"
key = base64.b64decode(args.key_file.read_text(encoding="ascii").strip(), validate=True)
if len(key) != 32:
    raise ValueError("Expected a 256-bit AES key")
nonce = base64.b64decode(doc["nonce_b64"], validate=True)
ciphertext = base64.b64decode(doc["ciphertext_and_tag_b64"], validate=True)
plaintext = AESGCM(key).decrypt(nonce, ciphertext, doc["aad_utf8"].encode("utf-8"))
if doc.get("compression") == "zlib":
    plaintext = zlib.decompress(plaintext)
digest = hashlib.sha256(plaintext).hexdigest()
if digest != doc["plaintext_sha256"]:
    raise ValueError("SHA-256 digest mismatch")
args.output.write_bytes(plaintext)
print(f"Decrypted {len(plaintext)} bytes to {args.output}; SHA-256={digest}")
