# Cryptographic audit repair — 2026-12-07

- AMNESTY deduplicates by canonical declaration and public-key fingerprint, not signature bytes. Legacy records remain intact; new digests use a domain-separated statement identity and the existing unique constraint. Concurrent identical new submissions use conflict-ignore and return 409.
- CIRP consent keys migrate from localStorage to non-extractable IndexedDB keys. Both sensitive pages load local scripts only and use a restrictive CSP. The shared GitHub Pages origin remains a trust boundary: another same-origin script may still invoke a stored CryptoKey; prior exposure cannot be revoked by migration. Rotate previously exposed keys through an authorized re-enrollment process if needed.
- Expanded live predicate: Candidate ∧ G_syn ∧ X ∧ K, where X is MAC binding and freshness; K is the declarant's execution signature. Historical three-factor proofs are preserved as abstractions; the new checker enumerates the expanded Boolean predicate.
- No historical records are deleted, no secrets changed, and no other permissions expanded.
