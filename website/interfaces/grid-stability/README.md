# Grid stability instrument

Interactive page plus validator that apply Nick Kouns' power-grid frequency-stability
bounds (① RoCoF, ② Δf∞, ③ Eₖᵢₙ, ④ Lyapunov, ⑤ clearing time, ⑥/⑥′ N−1 LODF,
⑦ Hₑff → Rₘₐₓ, ⑧/⑧′ contraction incl. the E₄₇ instance) to public data.

| file | what |
|---|---|
| `index.html` | self-contained interface: area picker (166 countries + Continental Europe + Nordic), sliders for H·S, ΔP, f₀, K, inverter share, grid-forming share, Hᵥᵢᵣₜ, Rₘₐₓ, Δf_crit, clearing time |
| `validate_grid.py` | validator; writes `results.json`, `aggregates.json`, `SHA256SUMS` |
| `build_html.py` | rebuilds `index.html` from the two JSON files |
| `make_certificate.py` | writes `sample_machine_certificates_row.json` (schema-valid; **not inserted**) |
| `fetch_data.sh` | downloads the inputs into `data/` (not committed, ~105 MB) |

Run: `./fetch_data.sh && python3 validate_grid.py && python3 build_html.py && python3 make_certificate.py`

## Result (PASS)

- `1_rocof`: PASS
- `2_steady_state`: PASS
- `3_kinetic_energy`: PASS
- `4_lyapunov`: PASS
- `5_clearing_time`: PASS
- `6_6prime_n_minus_1_case14`: PASS
- `6_6prime_n_minus_1_case118`: PASS
- `7_heff_rmax`: PASS
- `8_8prime_contraction_e47`: PASS

## Data
- WRI Global Power Plant Database v1.3.0, CC BY 4.0 — the dataset Earth Engine hosts as `WRI/GPPD/power_plants` (EE copy v1.1.0). Fetched from the WRI GitHub release (identical to the WRI data-portal zip). sha256 `4b1f93e0fd93664f18684d9b05d0a52ed9658c6a8cf0d21ff2520791379ba7fc`.
- MATPOWER `case14.m`, `case118.m` (BSD-3-Clause) for the N−1 LODF check.
- Reference only: National Grid ESO 9 Aug 2019 incident report, inertia 219,632 MVA·s just before the trip — used as a consistency check of the inertia model (it falls inside the GPPD bracket).
- Hooks: `frequency/events.json` (measured RoCoF events) and `formal/` (Lean/Coq) are picked up automatically when present.

## Assumptions (all also in `results.json`)
- **H_per_fuel_s**: Coal 4.25 s, Gas 4.25 s, Oil 4.25 s, Petcoke 4.25 s, Cogeneration 4.25 s, Biomass 4.25 s, Waste 4.25 s, Geothermal 4.25 s, Nuclear 4.4 s, Hydro 3.0 s, Wind 0.0 s, Solar 0.0 s, Storage 0.0 s, Wave and Tidal 0.0 s, Other 0.0 s
- **mva_equals_mw**: plant MW capacity used as machine MVA rating (pf = 1)
- **dispatch**: average dispatched MW = first available of generation_gwh_2019, generation_gwh_2018, generation_gwh_2017, estimated_generation_gwh_2017 (GWh*1000/8760, capped at capacity); plants with no value use the global median capacity factor of their fuel
- **inertia_bracket**: E_dispatch (H x average MW) and E_installed (H x capacity) bracket online kinetic energy; online MVA lies between average output and installed capacity
- **country_as_area**: each country treated as one synchronous area (not true for e.g. USA, JPN, DNK, interconnected EU states); see XCE / XNO aggregates
- **f0**: 50 Hz except listed 60 Hz countries; JPN: east 50 Hz / west 60 Hz; 60 Hz used
- **dP_max**: largest single GPPD plant in the area (plant, not unit; conservative N-1 loss proxy)
- **droop**: K = dispatched synchronous MW / (R f0), R = 0.05
- **df_crit**: 0.01 x f0
- **R_max_Hz_per_s**: 1.0
- **H_virt_s**: 4.0
- **clearing**: SMIB, Pm = 1 pu, Pmax = 2 pu pre/post fault, bolted fault Pe = 0 during fault; dw_crit from the equal-area critical clearing angle
- **lyapunov**: single-machine forward-Euler swing step, pu, H = 4.25 s, D = 1 pu
- **nadir_model**: aggregate swing + first-order governor, labelled model, not a measurement

Inertia constants: Kundur, *Power System Stability and Control* (1994) Table 3.2; nuclear central value from Ayamolowo et al. (2022) Table 4.
These are bounds under stated hypotheses, not a grid security study. Where a hypothesis fails (e.g. |LODF| > 1 on 64 case118 pairs, or areas whose kinetic energy is below Hₘᵢₙ) the instrument says so.

## Follow-up: measured events and formal proofs

- `frequency/` (CERN Spectral): 16 NESO GB frequency events, Jul–Sep 2019, 1 s resolution (`events.json`, `extract_events.py`, `plots/`). NESO Open Data Licence v1.0 — **Supported by National Energy SO Open Data**. Raw monthly CSVs in `frequency/data/` (~170 MB) are not committed.
- `formal/` (HEPData Cert): `GridBounds.lean` (Lean 4.36 core) and `GridBounds.v` (Coq 8.20 stdlib) with build logs; `README_formal.md` maps each bound to its theorems. Gaps noted there: ④ limit existence only in Coq; operator-level lim Γⁿ = P₄₇ not formalized. (Earlier drafts of the same files, written before the split, are kept locally in `formal-draft-sf/`, not committed.)

Measured RoCoF vs bound ① (`results.json` → `bounds.1_rocof.measured_summary`):
- All 16 events have their steepest 1 s |ḟ| inside the GPPD-based GB envelope (0.204–0.442 Hz/s; GB inertia bracket 123.2–266.8 GW·s, largest GB plant 2,180 MW as loss proxy).
- 9 Aug 2019, ESO reported inputs (inertia 219,632 MVA·s): with the initial 1,131 MW loss the bound is 0.1287 Hz/s — the 2 s-fit 0.1125 is inside, the steepest 1 s 0.151 is outside. With the cumulative 1,481 MW loss (incl. 350 MW tripped on RoCoF protection) the bound is 0.1686 Hz/s — both inside. Implied loss at the reported inertia: 1,327 MW.
- RoCoF from 1 s samples is a 1 s average; sub-second inertial RoCoF can be larger.
- Flags kept: Δf∞ not settled (6 of the other 15, plus 9 Aug null), scheduled-like (14 Jul 21:00:31, 11 Aug 22:59:59 UTC), two-stage (11 Jul 07:53:15 UTC).

`sample_machine_certificates_row-002.json` (MC-GRID-STABILITY-20261207-002) is the follow-up certificate; it has not been inserted into Supabase.

## Bound ⑨ — nonlinear physical-to-Casimir composition

[Formal theorem mapping](formal/README_nonlinear.md), [bridge laboratory](bridge.html), [executed nonlinear witness](formal/nonlinear-python-receipt.json). The composite theorem applies to a calibrated lift satisfying the nonlinear energy balance and physical hypotheses, not automatically to all public telemetry. Original independent checks remain available.
