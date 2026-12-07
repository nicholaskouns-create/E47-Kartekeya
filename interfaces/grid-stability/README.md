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
