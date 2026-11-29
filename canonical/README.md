# Canonical files and shared bundle

This directory is the hub's record of what is canonical across the E47 repositories. It was set up on 2026-11-28 as the non-destructive part of the repository consolidation: **no file was deleted from any repository**, and nothing here changes a measured value.

Repositories: [E47-Kartekeya](https://github.com/nicholaskouns-create/E47-Kartekeya) (hub), [nicholaskouns-create.github.io](https://github.com/nicholaskouns-create/nicholaskouns-create.github.io), [Identity](https://github.com/nicholaskouns-create/Identity), [tower](https://github.com/nicholaskouns-create/tower), [Time](https://github.com/nicholaskouns-create/Time), [Radar](https://github.com/nicholaskouns-create/Radar), [E47-Electroweak-Identities](https://github.com/nicholaskouns-create/E47-Electroweak-Identities), [E47-Foundry-Lifetime-Intersection](https://github.com/nicholaskouns-create/E47-Foundry-Lifetime-Intersection), [auth-kernel](https://github.com/nicholaskouns-create/auth-kernel), [bi-a7-semimetal-proofs](https://github.com/nicholaskouns-create/bi-a7-semimetal-proofs), [Genesis](https://github.com/nicholaskouns-create/Genesis), [Kiliani](https://github.com/nicholaskouns-create/Kiliani).

## 1. `E47_PHI4_QSP_LCU.md`

Ten repositories carried this file in ten different versions. The canonical version is [`E47_PHI4_QSP_LCU.md`](E47_PHI4_QSP_LCU.md) in this directory.

- **Body:** the "cross-repository packet" wording used by `bi-a7-semimetal-proofs`, `E47-Foundry-Lifetime-Intersection`, `E47-Electroweak-Identities` and `auth-kernel`. It is the most complete: it carries the exact factorization, the postselection caveat, the statement that no native 9-qubit decomposition, device run or speedup is certified, and links to the derivation, certificate script and receipt in [`research/e47/qsp_phi4/`](../research/e47/qsp_phi4/).
- **Date:** "executed November 21, 2026" comes from the Identity and Kiliani versions. It matches the receipt's commit date in this repository.
- **What stays per repository:** the final "Local application boundary" paragraph. Each repository's own boundary sentence is kept word for word in [`local_boundaries.json`](local_boundaries.json). It says what the QSP result does *not* claim in that repository's field (EEG decoding, radar detection, bismuth materials, authorization security, and so on), so it must not be unified.
- **Not changed:** the numbers. Every version carried the same Q₄, P, R, Φ₄ and 225/353 values. Only wording differed.

`python canonical/sync_canonical.py --repos-dir <dir of checkouts> --check` lists any repository whose copy has drifted from canonical body plus its boundary line. `--write` fixes it.

## 2. `CITATION.cff` and `NOTICE`: deliberately not synced

**`CITATION.cff`** exists in four repositories (hub, Identity, Kiliani, E47-Electroweak-Identities). These are four different citations for four different works (the Kartekeya Isolation Lock, the Identity formal layer, the Kiliani hagiography dossier, the electroweak instrument), not drifted copies of one file. Overwriting one with another would make each repository cite the wrong work, so each stays as it is. What they do share is the author block, and it has drifted: affiliation wording and `name-suffix: DO` differ, and an email address appears in only two. That is a choice for the author; it is listed here and not changed.

**`NOTICE`** exists in six repositories (hub, Pages repo, E47-Electroweak-Identities, E47-Foundry-Lifetime-Intersection, auth-kernel, bi-a7-semimetal-proofs). The hub's is the most complete (the others are subsets of it). It was **not** copied around, because it is now out of step with the current [`LICENSE`](../LICENSE):

- `NOTICE` (commit 2026-10-13) says the repository is licensed under CC BY 4.0 and that the legal text is in `LICENSE`.
- `LICENSE` (changed 2026-11-10, identical in all 12 repositories) is "All rights reserved. No new license granted", and the READMEs say the same.

Syncing `NOTICE` would have spread a CC BY 4.0 statement that the current `LICENSE` contradicts. The same applies to `license: "CC-BY-4.0"` in the hub's and E47-Electroweak-Identities' `CITATION.cff` and Kiliani's `license: CC-BY-4.0`. Which statement is right is a licensing decision for the copyright holder, so it is left open.

## 3. Shared template bundle

[`bundle-manifest.json`](bundle-manifest.json) lists every file that is byte-identical at the same path in at least six of the twelve repositories, with its git blob hash, size, the repositories holding an identical copy, and where the hub holds the canonical copy. At the time of writing that is 31 files, 2.93 MB across all copies, 2.58 MB of it redundant. `LICENSE`, `README.md`, `.gitignore`, `.github/`, `CITATION.cff`, `NOTICE` and `E47_PHI4_QSP_LCU.md` are excluded.

The hub is the canonical home. Most of the bundle already lives in the hub (for example `e47-geometry/`, `omega-ba/`, `proofs/kkp-r-heron/`, `e47-harmonic-validation-20261017/`, and `website/e47-spectral-kernel/`). Two files were not in the hub and are added under [`template-bundle/`](template-bundle/): `KKPR_G47_RESEARCH_LINK.md` and `evidence/E47_IDENTITY_CITADEL_BULLETIN_20261023.md`.

Each other repository now has a `CANONICAL_BUNDLE.md` pointing here. **The bundle files have not been removed from those repositories.** Removing them is a separate step that needs a go-ahead, because live Pages sites and relative links in those repositories depend on the local copies.

`python canonical/bundle_manifest.py --repos-dir <dir of checkouts> --check` reports when the manifest is out of date; `--write` regenerates it.

## 4. Certificates

One schema and one index: [`certificates/SCHEMA.md`](../certificates/SCHEMA.md) and [`certificates/INDEX.md`](../certificates/INDEX.md).
