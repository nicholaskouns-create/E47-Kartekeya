# CITY WORLD · Geographic / Spectral / Procedural Observatory

**Browser:** https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/city-world/

**Implementation:** `index.html` (Canvas terrain, radar, profile, browser controls), `spectral-terrain.js` (pure graph diffusion), `spectral-terrain-smoke.mjs`, `browser-smoke.mjs`, `measured-heightfield-example.json`.

**Reused, not rewritten:** `../shared/world-engine/world-engine.js`, `../shared/world-engine/world-binding.js`; independently linked Skyrmion 3D terrain, the E47 radar bridge, GRID Lab and the Quantum Clock in `nicholaskouns-create/nicholaskouns-create.github.io/quantum-clock/engine/clocks.js`.

## Measured geography is separate from simulation

Measured rasters are imported locally as a JSON heightfield with `samples`, `spanM`, `heightsM` (row-major elevations in meters), `origin: {lat,lon}`, `source`, `datum` and `procedural:false`. Rows increase south, columns increase east. Reproject/resample USGS LiDAR/DEM data into this format before import; the browser app does not yet include a GeoTIFF/LAZ decoder or download a one-meter dataset.

The example JSON deliberately contains **synthetic**, not measured, values and is marked `procedural:true`; the import rejects it until actual measured values and provenance replace it. The procedural engine remains explicitly labeled simulation. The Canvas model uses common meter units for terrain axes (no vertical exaggeration), projected isometrically rather than displayed as literal LiDAR point clouds.

## Spectral operator

For a square grid with zero-flux boundaries, `L=D−W` and `r_(k+1)=r_k−0.15Lr_k`. The regional component is `r_k`, the local relief is `h−r_k`, and recomposition is exact to roundoff. This spectral graph analysis does not imply actual topographic prominence without surveying surrounding saddles; it is distinct from the finite-dimensional E47 Casimir operator.

## Clock-linked failure recovery

Source archive: `../../data/city-clock-reconciliation-sources.json` (nine reviewed Google Drive documents, dated July 27 through September 30, 2026, with exact source IDs, historical failures, replacements and remaining obligations). This is **not** an exhaustive Drive inventory.

Runtime: `../../../scripts/city-clock-reconcile.mjs`. Hourly GitHub Actions: `../../../.github/workflows/city-clock-reconciliation.yml`.

The workflow checks out the original Quantum Clock repository, compares `z_(n+1)=z_n² mod 5875` to `modsyncOrbit` (preperiod 2, cycle 220), tests exact algebraic regressions, executes both original clock and terrain/World Engine tests, uploads all logs, and commits a timestamped machine receipt to `../../data/city-clock-reconciliation-latest.json`.

Github cron at minute 17 of each UTC hour **triggers** execution. The modular 220-cycle integer **labels** its phase. Neither is a physical quantum-clock experiment, a new time standard, or evidence of temporal synchronization of physical systems.

No GitHub Actions secret is provisioned for Google Drive; automatic runs retest the persisted source manifest, not fresh Drive contents. Fresh Drive surveys must use an authorized Drive connector. Failed cases and their corrections remain separately preserved, and mathematical credentials do not change automatically.

## Local commands

```sh
node website/interfaces/shared/world-engine/smoke.mjs
node website/interfaces/city-world/spectral-terrain-smoke.mjs
node website/interfaces/city-world/browser-smoke.mjs
node scripts/city-clock-reconcile.mjs --out website/data/city-clock-reconciliation-latest.json
python -m http.server 8000 --directory website
```

**First verified CI run after workflow fix:** https://github.com/nicholaskouns-create/E47-Kartekeya/actions/runs/46758615109 (16/16 exact checks, all four test groups successful). The earlier false failed run #46758077473 is preserved: the final status assertion omitted the TERRAIN environment variable, even though all test groups had succeeded.

## Future additions

Optional adapters: real GeoTIFF/LAZ ingest; 3D terrain via existing Skyrmion Three.js code; true hill saddle/persistence calculation; historical LiDAR time-series; portable offline regional data packs; authorized incremental Drive chronology. No changes to independent operators or evidence classes are required.
