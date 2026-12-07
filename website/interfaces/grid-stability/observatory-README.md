# Observed Dynamics — Grid × Radar × E47

Open [the original scenario instrument](./index.html) or [Observed Dynamics](./observatory.html). The original mathematical validator, formal modules and benchmark assumptions are preserved; the new numerical layer is independently executable.

## Modes and evidence

- **Historical replay**: 16 measured NESO Great Britain events (July–September 2019), 241 one-second samples per event from onset through +240 s. The compact archive is `frequency/replay-windows.json`. `frequency/build_replay.py` retrieves the three original monthly sources or uses local copies, verifies each CSV SHA-256 against `frequency/events.json`, then rejects gaps or duplicate seconds before generating the archive. Supported by National Energy SO Open Data; no endorsement implied.
- **Live observation**: the existing Identity `grid/live/pulse.js` ERCOT relay, with a read-only 10-second polling loop, stale/duplicate rejection, and explicit stop. The existing `grid/engine/disturbance.js` detector can select an observed disturbance window. No generation-loss magnitude or droop is inferred from a sampled frequency step; both require independent inputs for a scenario.
- **Physical model**: exact analytic response of the aggregate swing equation and first-order governor with positive inertia, droop and time constant. The comparison is at observed sample times; baseline frequency is explicit. Unknown event loss and inertia are scenario assumptions, not measured values.
- **Fit**: bounded grid search on positive K and T, holding E and scenario loss fixed. First 70% of samples are the training interval; the last 30% are the same-event temporal holdout. This is not cross-event generalization, and the fit may worsen holdout performance.
- **Environmental context**: imports the two existing Grid/Radar JSON schemas or a user-initiated same-origin local-storage handoff. Source timestamps and export timestamps are compared with the electrical event time. A map view does not establish a synchronous-area association. No hazard causality, line trip, plant damage or reliability prediction is inferred.
- **E47**: the existing Identity Casimir construction is applied to a 125-feature experimental encoding (five signals × five consecutive windows × five statistics). The feature basis and normalization are displayed in the instrument. Projector occupancy and complementary residual are distinct quantities. Exact geometric contraction does not demonstrate physical classification or empirical prediction.
- **Archive**: browser-local last ten receipts, plus downloadable JSON; SHA-256 covers the UTF-8 JSON.stringify(payload) bytes. Not a signature or external timestamp. Parameter changes invalidate evaluated model and spectral results.

## Reproduction

1. From the instrument directory, run `python3 frequency/build_replay.py` (downloads are only needed when the original CSV files are absent).
2. Serve the parent website directory using a static HTTP server, then open `interfaces/grid-stability/observatory.html`.
3. Select an event. Compare, fit, inspect the holdout, and optionally run spectral analysis.
4. `frequency/observatory-validation.json` records the independently executed published computational functions for all 16 event windows, with the tested source Git blob hashes. It preserves failures: 11 holdouts improved, 5 did not; all 16 experimental E47 residual curves satisfied the geometric envelope at the tested tolerance.
5. The repository workflow `grid-observed-dynamics.yml` checks JavaScript syntax, numerical invariants and extractor fixtures, and produces the compact source-verified archive. A separate browser workflow exercises the interface and public relay probe.

## Boundaries

The original nine-group stability validation and existing Lean/Coq sources are separate from this empirical extension. A successful numerical check, a satisfied conditional inequality, a measured frequency excursion, a fitted model, and an environmental observation are independent evidence. The 1 s NESO and approximately 10 s ERCOT sample rates cannot resolve sub-second initial RoCoF. Public relay availability and deployed browser behavior depend on upstream services. No operational control or safety certification is claimed.

## Conditional nonlinear recovery envelope

The [bridge laboratory](bridge.html) and [formal mapping](formal/README_nonlinear.md) give the composed bound. Measured-event fitting and spectral feature contraction remain distinct from physical recovery certification. No frequency-only or environmental observation establishes the required physical-to-Casimir lift.
