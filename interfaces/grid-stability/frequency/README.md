# Measured GB grid-frequency events: NESO 1 s historic frequency, July–September 2019

Prepared by CERN Spectral for Spectral Fabric's grid-stability instrument. Measured values only.
Nothing was committed, pushed, or written to Supabase.

## Dataset and citation

**NESO Data Portal: System Frequency (historic frequency data for Great Britain, 1 second resolution).**
National Energy System Operator (NESO, formerly National Grid ESO).
Portal: <https://www.neso.energy/data-portal/system-frequency-data>

- **Licence:** NESO Open Data Licence v1.0 (<https://www.neso.energy/data-portal/neso-open-licence>).
  Required attribution: *"Supported by National Energy SO Open Data"*. No NESO endorsement is implied.
- **Resolution:** 1 s; values quantised to 0.001 Hz.
- **Timestamps:** the 2019 monthly files carry an explicit `+0100` offset (British Summer Time). All
  timestamps in `events.json` are converted to **UTC**, and `onset_local_gb` keeps the GB local time.
  Cross-check: the detected onset of the 9 Aug 2019 event is 15:52:33 UTC = 16:52:33 BST, which matches
  the lightning-fault time in the ESO and Ofgem reports.
- **Continuity:** each month is complete at 1 s (July 2,678,400 rows, August 2,678,400, September 2,592,000),
  with no gaps, duplicates or NaNs. That is 7,948,800 samples in total.

| Month | File in `data/` | Download URL | sha256 | bytes |
|---|---|---|---|---|
| 2019-07 | `data/f-2019-7.csv` | https://api.neso.energy/dataset/cb1cc925-ecd8-4406-b021-3a3f368196e1/resource/da48b1fe-8e54-48fc-87b9-f6b0362422e2/download/f-2019-7.csv | `8e6c865ea6148ea832dd958d49c3667d03c33ad3109ec3596f16069157a54800` | 90752632 |
| 2019-08 | `data/f-2019-8.csv` (symlink to `../../data/neso_f-2019-8.csv`, already present in the instrument folder) | https://api.neso.energy/dataset/cb1cc925-ecd8-4406-b021-3a3f368196e1/resource/819a0821-cc6d-4909-a1ea-7dba5cab0c33/download/f-2019-8.csv | `8a519e06951d52438f5a5d178e3ca40ddb1c40d2c6b235835efa6e667d7be6b1` | 90749154 |
| 2019-09 | `data/f-2019-9.csv` | https://api.neso.energy/dataset/cb1cc925-ecd8-4406-b021-3a3f368196e1/resource/9ffafdfb-cf42-46b3-802f-a6d9a45794aa/download/f-2019-9.zip | `710615de0a5195ddc3ec9a82c8bba765287f75f2f5ee02e313824f802a178e7c` | 87830542 |

Why this dataset: it is the TSO's own published 1 s record, it is openly licensed and complete, and it covers the
documented GB 9 August 2019 event. We also considered Kruse et al. 2021, "Pre-processed power grid frequency time
series" (Zenodo, DOI [10.5281/zenodo.5105820](https://doi.org/10.5281/zenodo.5105820)). Its GB part is itself
derived from National Grid ESO data, its timestamps are naive local time, and its Continental Europe
(TransnetBW) part is not openly licensed, so we preferred the primary NESO source. The 8 Jan 2021
Continental Europe split does not appear in GB data as a GB event, so it was not used.

## Files

- `extract_events.py`: download, artefact screening, event detection, metrics and plot. Re-runnable with
  `python3 extract_events.py`; it downloads only missing months.
- `events.json`: 16 events with the requested fields (`event`, `timestamp`, `measured_rocof_hz_per_s`,
  `nadir_hz`, `nadir_timestamp`, `delta_f_inf_hz`, `pre_event_hz`, `grid`, `method_notes`, `source_url`). It also has
  supporting fields: RoCoF alternatives, steady-state window statistics and settled flag, first turning point,
  additional detector hits, and the official figures for 9 Aug 2019, labelled reported-not-measured.
- `plots/events_overview.png`: one panel per event, showing onset, pre-event mean, nadir and steady-state window.
- `data/`: the three monthly CSVs. August is a symlink to the instrument's existing copy.
- `SHA256SUMS`: checksums of scripts, outputs and data.

## Event detection

1. **Artefacts.** Isolated single-sample values written as exactly `50` that differ from both neighbours by
   more than 30 mHz are treated as missing: 2019-07-26T15:13:27Z, 2019-08-09T12:44:13Z, 2019-09-04T14:29:07Z, 2019-09-04T15:27:50Z, 2019-09-20T12:53:05Z. None of them lies inside an event window.
2. **Onset candidates.** A 1 s step ≤ −15 mHz starts a search. The onset is walked back to the start of the
   contiguous run of 1 s steps ≤ −10 mHz. The *onset sample* is the last sample before the rapid descent.
3. **Size test.** Keep a candidate if min f over [onset, onset+5 s] − f(onset) ≤ −120 mHz.
4. **Merging.** Candidates within 900 s are one event. Later ones are listed in
   `additional_detector_hits_within_900s`. For 9 Aug 2019 those hits fall in the strongly oscillating part of the
   trace and are not read as separate physical stages.
5. **One manual onset choice.** 11 Jul 2019 is two-stage. Its first step, at 07:53:15 UTC, falls 105 mHz in 5 s,
   just under the 120 mHz test. A second, steeper step follows at 07:53:29 UTC, and that is the one the detector
   finds. The onset is set to the first step so that the pre-event window precedes both. The RoCoF of each stage
   is recorded.

Result: **16 events** in July–September 2019.

## Metric definitions

| Quantity | Definition |
|---|---|
| `pre_event_hz` | mean of f over [onset − 60 s, onset − 1 s] |
| `measured_rocof_hz_per_s` | ordinary least-squares slope of f over the three samples onset, onset+1 s, onset+2 s (a 2 s window from onset) |
| `rocof_alternatives_hz_per_s` | first 1 s difference from onset; steepest 1 s difference within 5 s after onset (with its interval); 3 s least-squares fit from onset |
| `nadir_hz`, `nadir_timestamp` | minimum sample in [onset, onset+120 s] (180 s for 9 Aug 2019); earliest occurrence if tied |
| `first_turning_point_*` | first local minimum after onset that is followed by a rebound ≥ 10 mHz within 60 s (the bottom of the initial fall); differs from the nadir only for multi-stage events or later drifts |
| `delta_f_inf_hz` | mean of f over [nadir+20 s, nadir+60 s] minus `pre_event_hz` |
| settled flag (`delta_f_inf_status`) | the steady-state window counts as settled if its std ≤ 20 mHz **and** its linear trend ≤ 1 mHz/s in magnitude |

## Results

| # | Event | Onset (UTC) | Onset (GB local) | Pre-event (Hz) | RoCoF, 2 s fit (Hz/s) | Steepest 1 s diff. (Hz/s) | Nadir (Hz) @ UTC | First turning point (Hz) @ UTC | Δf∞ (mHz) | Steady-state window settled? |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | GB-2019-07-01-072734 | 2019-07-01 07:27:34 | 08:27:34 BST | 49.968 | -0.1035 | -0.118 | 49.620 @ 07:27:40 (+6 s) | 49.620 @ 07:27:40 | -178 | yes |
| 2 | GB-2019-07-03-061509 | 2019-07-03 06:15:09 | 07:15:09 BST | 50.047 | -0.0535 | -0.080 | 49.633 @ 06:15:21 (+12 s) | 49.633 @ 06:15:21 | -351 | no |
| 3 | GB-2019-07-04-111609 | 2019-07-04 11:16:09 | 12:16:09 BST | 49.991 | -0.0380 | -0.057 | 49.700 @ 11:16:33 (+24 s) | 49.704 @ 11:16:29 | -205 | no |
| 4 | GB-2019-07-11-075315 | 2019-07-11 07:53:15 | 08:53:15 BST | 50.007 | -0.0235 | -0.028 | 49.587 @ 07:53:40 (+25 s) | 49.589 @ 07:53:36 | -238 | no |
| 5 | GB-2019-07-14-152015 | 2019-07-14 15:20:15 | 16:20:15 BST | 49.953 | -0.0320 | -0.032 | 49.801 @ 15:20:25 (+10 s) | 49.801 @ 15:20:25 | -75 | no |
| 6 | GB-2019-07-14-210031 | 2019-07-14 21:00:31 | 22:00:31 BST | 50.034 | -0.0330 | -0.034 | 49.794 @ 21:01:01 (+30 s) | 49.806 @ 21:00:39 | -172 | yes |
| 7 | GB-2019-07-26-112229 | 2019-07-26 11:22:29 | 12:22:29 BST | 49.864 | -0.0350 | -0.041 | 49.704 @ 11:22:37 (+8 s) | 49.704 @ 11:22:37 | -59 | no |
| 8 | GB-2019-08-08-162229 | 2019-08-08 16:22:29 | 17:22:29 BST | 49.989 | -0.0485 | -0.054 | 49.714 @ 16:23:10 (+41 s) | 49.719 @ 16:22:42 | -202 | yes |
| 9 | GB-2019-08-09-155233 | 2019-08-09 15:52:33 | 16:52:33 BST | 50.031 | -0.1125 | -0.151 | 48.787 @ 15:53:49 (+76 s) | 49.126 @ 15:52:52 | null | null |
| 10 | GB-2019-08-11-225959 | 2019-08-11 22:59:59 | 23:59:59 BST | 50.137 | -0.0355 | -0.043 | 49.927 @ 23:01:53 (+114 s) | 49.937 @ 23:00:05 | -184 | yes |
| 11 | GB-2019-08-12-080729 | 2019-08-12 08:07:29 | 09:07:29 BST | 50.014 | -0.0350 | -0.055 | 49.787 @ 08:08:25 (+56 s) | 49.792 @ 08:07:39 | -184 | no |
| 12 | GB-2019-08-12-204211 | 2019-08-12 20:42:11 | 21:42:11 BST | 49.960 | -0.0455 | -0.050 | 49.694 @ 20:42:20 (+9 s) | 49.694 @ 20:42:20 | -150 | no |
| 13 | GB-2019-08-13-181303 | 2019-08-13 18:13:03 | 19:13:03 BST | 49.913 | -0.0200 | -0.032 | 49.716 @ 18:13:14 (+11 s) | 49.716 @ 18:13:15 | -163 | yes |
| 14 | GB-2019-08-30-134738 | 2019-08-30 13:47:38 | 14:47:38 BST | 49.935 | -0.0335 | -0.116 | 49.660 @ 13:47:44 (+6 s) | 49.660 @ 13:47:44 | -56 | yes |
| 15 | GB-2019-09-07-230753 | 2019-09-07 23:07:53 | 00:07:53 BST | 50.040 | -0.0245 | -0.035 | 49.862 @ 23:08:01 (+8 s) | 49.862 @ 23:08:01 | -129 | yes |
| 16 | GB-2019-09-15-143106 | 2019-09-15 14:31:06 | 15:31:06 BST | 50.013 | -0.0380 | -0.040 | 49.852 @ 14:31:14 (+8 s) | 49.852 @ 14:31:14 | -136 | yes |

Notes on individual events:
- **GB-2019-08-09-155233** is the documented GB power cut. The official timeline puts the lightning fault at
  16:52:33 BST = 15:52:33 UTC, the same second as our onset. Measured values: 2 s-fit RoCoF −0.1125 Hz/s,
  steepest 1 s difference −0.151 Hz/s, 3 s fit −0.1237 Hz/s. Ofgem reports that the power loss caused a RoCoF
  "above 0.125 Hz/s". The first turning point is 49.126 Hz at +19 s; the reports say the fall was arrested 25 s
  after the fault at 49.1 Hz. The nadir is 48.787 Hz at +76 s; the reports say 48.8 Hz, where LFDD triggered.
  **`delta_f_inf_hz` is null.** The event is multi-stage, and the post-nadir window is a restoration ramp driven
  by LFDD (about 1 GW of demand disconnected) and operator action. The window statistics are kept for
  transparency.
  The ESO report gives these infeed losses, reported and not measured: ~150 MW embedded (vector shift) + 737 MW
  Hornsea + 244 MW Little Barford steam turbine = 1,131 MW; + ~350 MW embedded on RoCoF protection = 1,481 MW;
  + 210 MW Little Barford GT = 1,691 MW; + 187 MW second GT after LFDD = 1,878 MW. No ΔPmax or H was inferred.
- **GB-2019-07-11-075315** is two-stage. The first-step 2 s-fit RoCoF is −0.0235 Hz/s, and the second-step
  (07:53:29 UTC) 2 s-fit RoCoF is −0.0605 Hz/s.
- **GB-2019-08-11-225959** starts 1 s before 23:00 UTC = 00:00 BST. The initial dip bottomed at 49.937 Hz at +6 s
  and recovered to about 50.0 Hz within ~20 s. The 120 s minimum, 49.927 Hz at +114 s, is a later slow decline.
  It is probably a scheduled change rather than a trip. It is kept because it meets the detection rule, and it
  is flagged.
- **GB-2019-07-14-210031** starts 31 s after 22:00 BST, a settlement-period boundary, and its pre-event trend is
  −1.85 mHz/s, so part of the drop may be scheduled.

## Limitations

- **1 s resolution limits RoCoF.** The inertial RoCoF right after a step cannot be resolved below 1 s. If the
  disturbance begins mid-interval, the first 1 s difference is diluted: for 9 Aug 2019 the first 1 s difference
  is −0.074 Hz/s, while the next is −0.151 Hz/s. Primary response acting within 1–2 s also reduces the slope.
  The 2 s fit from onset is a compromise. For events with a slow first second it reads smaller in magnitude
  than the steepest 1 s difference (e.g. 30 Aug: −0.0335 vs −0.116 Hz/s). Treat all RoCoF values as
  1 s-averaged estimates.
- **Δf∞ is a window mean and not always a steady state.** Secondary and tertiary restoration brings frequency
  back towards 50 Hz within minutes. Of the 15 events with a Δf∞ value, 7 have a
  [nadir+20 s, nadir+60 s] window that is still trending or varying beyond the settled criteria (see the table).
  9 Aug 2019 is null.
- **Detection thresholds are choices.** The rule (a fall of at least 120 mHz within 5 s after an onset defined by
  1 s steps) picks out rapid, step-like drops. Slower ramps, such as schedule-driven changes around settlement
  boundaries, are excluded by design. Looser thresholds give many more candidates: 43 at the same 120 mHz when
  the fall is measured from the pre-event mean rather than the onset sample.
- **Causes are not identified** for the events other than 9 Aug 2019. No official cause was looked up for them.
- **No ΔPmax or H** is estimated or assumed anywhere.
- NESO notes that 2019 data were updated on 14 Feb 2020 to correct errors. The August file here
  (sha256 `8a519e06…`) is byte-identical to a fresh download from the NESO API on 7 Dec 2026.

## Reproducing

```bash
cd /workspace/grid-stability/frequency
python3 extract_events.py      # needs pandas, numpy, matplotlib
sha256sum -c SHA256SUMS
```
