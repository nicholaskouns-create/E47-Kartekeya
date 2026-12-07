#!/usr/bin/env python3
"""
Measured grid-frequency events from NESO (GB) 1-second historic system frequency data.

Pipeline
  1. download  : fetch the monthly NESO CSVs for 2019-07, 2019-08, 2019-09 into ./data
                 (August is reused from ../data/neso_f-2019-8.csv via symlink if present).
  2. load      : parse timestamps (they carry an explicit +0100/+0000 offset) -> UTC; check 1 s continuity.
  3. artefacts : flag isolated single-sample values of exactly 50 Hz that jump >30 mHz away from both
                 neighbours (written as "50" in the raw CSV) and treat them as missing.
  4. detect    : onset candidates = 1 s steps <= -15 mHz, walked back to the start of the contiguous
                 run of 1 s steps <= -10 mHz; keep those where frequency falls >= 120 mHz within 5 s
                 after the onset sample; merge candidates within 900 s (multi-stage events).
  5. metrics   : pre-event mean, initial RoCoF (2 s least-squares fit from onset; plus 1 s alternatives),
                 nadir (min in [onset, onset+120 s]), steady-state window mean [nadir+20 s, nadir+60 s].
  6. outputs   : events.json, SHA256SUMS, plots/events_overview.png

Measured values only. Reported (official) power losses are added only where a TSO/regulator report
gives them, in a separate field labelled "reported, not measured".
"""
from __future__ import annotations

import hashlib
import io
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
PLOTS = HERE / "plots"

NESO_PORTAL = "https://www.neso.energy/data-portal/system-frequency-data"
SOURCES = {
    "2019-07": {
        "file": "f-2019-7.csv",
        "url": "https://api.neso.energy/dataset/cb1cc925-ecd8-4406-b021-3a3f368196e1/resource/da48b1fe-8e54-48fc-87b9-f6b0362422e2/download/f-2019-7.csv",
        "zip_member": None,
    },
    "2019-08": {
        "file": "f-2019-8.csv",
        "url": "https://api.neso.energy/dataset/cb1cc925-ecd8-4406-b021-3a3f368196e1/resource/819a0821-cc6d-4909-a1ea-7dba5cab0c33/download/f-2019-8.csv",
        "zip_member": None,
        "reuse": HERE.parent / "data" / "neso_f-2019-8.csv",
    },
    "2019-09": {
        "file": "f-2019-9.csv",
        "url": "https://api.neso.energy/dataset/cb1cc925-ecd8-4406-b021-3a3f368196e1/resource/9ffafdfb-cf42-46b3-802f-a6d9a45794aa/download/f-2019-9.zip",
        "zip_member": "f 2019 9.csv",
    },
}

# ---- detection parameters -------------------------------------------------------------------
STEP_TRIGGER_HZ = -0.015     # a 1 s step this negative starts an onset search
WALKBACK_HZ = -0.010         # walk the onset back while preceding 1 s steps are <= this
DROP_WINDOW_S = 5            # "within tens of seconds" -> 5 s
DROP_THRESHOLD_HZ = -0.120   # fall of at least 120 mHz below the onset sample within DROP_WINDOW_S
MERGE_S = 900                # candidates within 15 min -> one (multi-stage) event
SPIKE_NEIGHBOUR_HZ = 0.030   # isolated exact-50 Hz sample deviating > 30 mHz from both neighbours

# ---- metric parameters ----------------------------------------------------------------------
PRE_WINDOW_S = 60            # pre-event mean over [onset-60 s, onset-1 s]
ROCOF_FIT_S = 2              # primary RoCoF: least-squares slope over samples onset .. onset+2 s
NADIR_SEARCH_S = 120         # nadir = minimum over [onset, onset+120 s]
SS_START_S, SS_END_S = 20, 60 # steady-state window [nadir+20 s, nadir+60 s] (inclusive)
SETTLED_STD_HZ = 0.020       # window judged "settled" if std <= 20 mHz ...
SETTLED_SLOPE_MHZ_S = 1.0     # ... and |linear trend| <= 1 mHz/s

# Per-event overrides.
ONSET_OVERRIDES = {
    # 11 Jul 2019 is two-stage: a first step at 07:53:15 UTC (1 s steps -22/-25/-28 mHz) whose 5 s fall
    # (-105 mHz below the onset sample) is just under the 120 mHz detection threshold, then a second,
    # steeper step at 07:53:29 UTC which the detector finds. Use the first step as the event onset so the
    # pre-event window precedes both steps.
    "2019-07-11T07:53:29Z": {"onset_utc": "2019-07-11T07:53:15Z",
                            "note": "two-stage event; detector onset was the second step at 2019-07-11T07:53:29Z; "
                                    "onset set to the first step at 2019-07-11T07:53:15Z"},
}

EVENT_OVERRIDES = {
    "2019-08-09T15:52:33Z": {
        "nadir_search_s": 180,
        "delta_f_inf_null_reason": (
            "Multi-stage event: after the first arrest (~49.1 Hz) further generation trips drove frequency "
            "to 48.787 Hz and Low Frequency Demand Disconnection (LFDD, ~1 GW demand) acted; the post-nadir "
            "window is a restoration ramp driven by demand disconnection and operator action, not a "
            "quasi-steady settling after primary response. Window statistics are given for transparency."
        ),
    }
}

REPORTED_NOT_MEASURED = {
    "2019-08-09T15:52:33Z": {
        "label": "reported, not measured (from official post-event reports)",
        "reported_infeed_losses_mw": [
            {"stage": "embedded generation, vector-shift protection, coincident with lightning strike", "mw": 150},
            {"stage": "Hornsea offshore wind farm deload (799 -> 62 MW)", "mw": 737},
            {"stage": "Little Barford steam turbine trip", "mw": 244},
            {"stage": "embedded generation, RoCoF protection (cumulative 1,481 MW)", "mw": 350},
            {"stage": "Little Barford gas turbine trip (cumulative 1,691 MW)", "mw": 210},
            {"stage": "Little Barford second gas turbine, after LFDD initiation (total 1,878 MW)", "mw": 187},
        ],
        "reported_demand_disconnected_by_lfdd": "approximately 1 GW (ESO); Ofgem gives 892 MW net demand disconnected in total from distribution networks",
        "reported_rocof": "Ofgem: power loss caused RoCoF 'above 0.125 Hz/s'",
        "reported_frequency_points": "fall arrested 25 s after the fault at 49.1 Hz; plateau after 45 s at 49.2 Hz; later fell to 48.8 Hz, triggering LFDD (Ofgem)",
        "sources": [
            "National Grid ESO, 'Technical Report on the events of 9 August 2019', https://www.ofgem.gov.uk/sites/default/files/docs/eso_technical_report_-_final.pdf (also https://www.neso.energy/document/152346/download)",
            "Ofgem, '9 August 2019 power outage report', https://www.ofgem.gov.uk/sites/default/files/docs/9_august_2019_power_outage_report.pdf",
        ],
    }
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download() -> dict:
    DATA.mkdir(parents=True, exist_ok=True)
    info = {}
    for month, src in SOURCES.items():
        dest = DATA / src["file"]
        if not dest.exists():
            reuse = src.get("reuse")
            if reuse is not None and reuse.exists():
                dest.symlink_to(Path("..") / ".." / reuse.parent.name / reuse.name)
            else:
                print(f"downloading {month} ...", file=sys.stderr)
                raw = urllib.request.urlopen(src["url"], timeout=300).read()
                if src["zip_member"]:
                    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
                        raw = zf.read(src["zip_member"])
                dest.write_bytes(raw)
        info[month] = {"path": str(dest.relative_to(HERE)), "url": src["url"], "sha256": sha256(dest),
                       "bytes": dest.stat().st_size,
                       "symlink_to": str(dest.readlink()) if dest.is_symlink() else None}
    return info


def load(files: dict) -> tuple[pd.Series, dict]:
    parts, checks = [], {}
    for month, meta in files.items():
        df = pd.read_csv(DATA / meta["path"].split("/")[-1])
        offsets = sorted(df["dtm"].str[-5:].unique().tolist())
        t = pd.to_datetime(df["dtm"], utc=True, format="mixed")
        s = pd.Series(df["f"].astype(float).values, index=pd.DatetimeIndex(t))
        steps = s.index.to_series().diff().dt.total_seconds().value_counts().to_dict()
        checks[month] = {
            "rows": int(len(s)),
            "first_utc": s.index[0].isoformat(),
            "last_utc": s.index[-1].isoformat(),
            "timestamp_offsets_in_file": offsets,
            "step_seconds_counts": {str(k): int(v) for k, v in steps.items()},
            "duplicate_timestamps": int(s.index.duplicated().sum()),
            "nan_values": int(s.isna().sum()),
        }
        parts.append(s)
    s = pd.concat(parts).sort_index()
    s = s[~s.index.duplicated()]
    full = pd.date_range(s.index[0], s.index[-1], freq="1s")
    checks["combined"] = {"rows": int(len(s)), "expected_1s_rows": int(len(full)),
                          "missing_seconds": int(len(full.difference(s.index)))}
    return s, checks


def flag_spikes(s: pd.Series) -> list[pd.Timestamp]:
    v = s.values
    out = []
    for i in range(1, len(v) - 1):
        if v[i] == 50.0 and abs(v[i - 1] - 50.0) > SPIKE_NEIGHBOUR_HZ and abs(v[i + 1] - 50.0) > SPIKE_NEIGHBOUR_HZ:
            out.append(s.index[i])
    return out


def iso(ts: pd.Timestamp) -> str:
    return ts.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")


def lsq_slope(y: np.ndarray) -> float:
    x = np.arange(len(y), dtype=float)
    return float(np.polyfit(x, y, 1)[0])


def detect(f: np.ndarray) -> list[list[int]]:
    n = len(f)
    d1 = np.r_[np.diff(f), np.nan]
    onsets = []
    i = 0
    while i < n:
        if not np.isnan(d1[i]) and d1[i] <= STEP_TRIGGER_HZ:
            b = i
            while b - 1 >= 0 and not np.isnan(d1[b - 1]) and d1[b - 1] <= WALKBACK_HZ:
                b -= 1
            seg_min = np.nanmin(f[b:b + DROP_WINDOW_S + 1])
            if seg_min - f[b] <= DROP_THRESHOLD_HZ:
                onsets.append(b)
            j = i
            while j + 1 < n and not np.isnan(d1[j + 1]) and d1[j + 1] <= WALKBACK_HZ:
                j += 1
            i = j + 1
        else:
            i += 1
    clusters: list[list[int]] = []
    for b in onsets:
        if clusters and b - clusters[-1][-1] <= MERGE_S:
            clusters[-1].append(b)
        else:
            clusters.append([b])
    return clusters


def window(s: pd.Series, a: pd.Timestamp, b: pd.Timestamp) -> pd.Series:
    return s[a:b]


def metrics(s: pd.Series, onset_i: int, later_onsets: list[int]) -> dict:
    t = s.index
    v = s.values
    onset = t[onset_i]
    key = iso(onset)
    ov = EVENT_OVERRIDES.get(key, {})

    pre = s[onset - pd.Timedelta(seconds=PRE_WINDOW_S): onset - pd.Timedelta(seconds=1)]
    pre_mean = float(pre.mean())
    pre_slope = lsq_slope(pre.values) * 1000.0

    # RoCoF estimators from the onset sample
    y = v[onset_i: onset_i + 7]
    d1 = np.diff(y)
    rocof_fit2 = lsq_slope(y[: ROCOF_FIT_S + 1])
    rocof_fit3 = lsq_slope(y[:4])
    first_1s = float(d1[0])
    k = int(np.nanargmin(d1[:5]))
    steepest_1s = float(d1[k])

    # first turning point after onset: first local minimum (v[j] <= v[j-1], v[j] < v[j+1]) that is
    # followed by a rebound of >= 10 mHz within 60 s.  = nadir of the initial fall.
    j = onset_i + 1
    while True:
        if v[j] <= v[j - 1] and v[j] < v[j + 1]:
            reb = float(np.nanmax(v[j + 1: j + 61]) - v[j])
            if reb >= 0.010:
                break
        j += 1
    ftp_i, ftp_reb = j, reb

    nadir_search = ov.get("nadir_search_s", NADIR_SEARCH_S)
    seg = s[onset: onset + pd.Timedelta(seconds=nadir_search)]
    nadir = float(seg.min())
    nadir_t = seg.idxmin()

    w = s[nadir_t + pd.Timedelta(seconds=SS_START_S): nadir_t + pd.Timedelta(seconds=SS_END_S)]
    x = (w.index - nadir_t).total_seconds().values.astype(float)
    w_slope = float(np.polyfit(x, w.values, 1)[0]) * 1000.0
    w_mean = float(w.mean())
    w_std = float(w.std())
    settled = (w_std <= SETTLED_STD_HZ) and (abs(w_slope) <= SETTLED_SLOPE_MHZ_S)

    # secondary onsets / stages after the first nadir
    secondary = []
    for b in later_onsets:
        yb = v[b: b + ROCOF_FIT_S + 1]
        secondary.append({"time_utc": iso(t[b]), "seconds_after_onset": float((t[b] - onset).total_seconds()),
                          "first_1s_step_hz": round(float(v[b + 1] - v[b]), 4),
                          "rocof_2s_lsq_fit_from_stage_hz_per_s": round(lsq_slope(yb), 4)})

    out = {
        "timestamp": key,
        "onset_local_gb": onset.tz_convert("Europe/London").strftime("%Y-%m-%d %H:%M:%S %Z"),
        "pre_event_hz": round(pre_mean, 4),
        "pre_event_std_mhz": round(float(pre.std()) * 1000, 1),
        "pre_event_trend_mhz_per_s": round(pre_slope, 2),
        "measured_rocof_hz_per_s": round(rocof_fit2, 4),
        "rocof_alternatives_hz_per_s": {
            "first_1s_difference_from_onset": round(first_1s, 4),
            "steepest_1s_difference_within_5s": round(steepest_1s, 4),
            "steepest_1s_difference_interval_s_after_onset": [k, k + 1],
            "lsq_fit_3s_from_onset": round(rocof_fit3, 4),
        },
        "nadir_hz": round(nadir, 3),
        "nadir_timestamp": iso(nadir_t),
        "nadir_seconds_after_onset": float((nadir_t - onset).total_seconds()),
        "nadir_minus_pre_event_hz": round(nadir - pre_mean, 4),
        "steady_state_window_mean_hz": round(w_mean, 4),
        "steady_state_window_std_mhz": round(w_std * 1000, 1),
        "steady_state_window_slope_mhz_per_s": round(w_slope, 2),
        "steady_state_window_utc": [iso(w.index[0]), iso(w.index[-1])],
        "additional_detector_hits_within_900s": secondary,
        "first_turning_point_hz": round(float(v[ftp_i]), 3),
        "first_turning_point_timestamp": iso(t[ftp_i]),
        "first_turning_point_seconds_after_onset": float((t[ftp_i] - onset).total_seconds()),
        "first_turning_point_rebound_mhz": round(ftp_reb * 1000, 1),
    }
    if nadir < float(v[ftp_i]) - 1e-9:
        out["nadir_note"] = ("a lower minimum occurs after the first turning point (later stage or later drift); "
                             "see first_turning_point_* for the nadir of the initial fall")
    if "delta_f_inf_null_reason" in ov:
        out["delta_f_inf_hz"] = None
        out["delta_f_inf_status"] = "null: " + ov["delta_f_inf_null_reason"]
    else:
        out["delta_f_inf_hz"] = round(w_mean - pre_mean, 4)
        out["delta_f_inf_status"] = (
            "quasi-steady (window std <= 20 mHz and |trend| <= 1 mHz/s)" if settled else
            "not settled: the [nadir+20 s, nadir+60 s] window is still trending/varying (window std > 20 mHz "
            "or |trend| > 1 mHz/s), so this is a window mean, not a demonstrated steady state; secondary/"
            "tertiary restoration or further imbalance may be acting")
    return out


def make_plot(s: pd.Series, events: list[dict], path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    n = len(events)
    cols = 4
    rows = int(np.ceil(n / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(4.2 * cols, 2.9 * rows), sharex=True)
    axes = np.atleast_1d(axes).ravel()
    for ax, e in zip(axes, events):
        onset = pd.Timestamp(e["timestamp"])
        seg = s[onset - pd.Timedelta(seconds=60): onset + pd.Timedelta(seconds=240)]
        x = (seg.index - onset).total_seconds()
        ax.plot(x, seg.values, lw=0.8, color="#1f3b73")
        ax.axhline(e["pre_event_hz"], color="grey", ls=":", lw=0.8)
        ax.axvline(0, color="k", ls="--", lw=0.6)
        nt = (pd.Timestamp(e["nadir_timestamp"]) - onset).total_seconds()
        ax.plot([nt], [e["nadir_hz"]], "v", color="#c0392b", ms=5)
        w0, w1 = [(pd.Timestamp(z) - onset).total_seconds() for z in e["steady_state_window_utc"]]
        ax.axvspan(w0, w1, color="#f1c40f", alpha=0.25, lw=0)
        rocof = e["measured_rocof_hz_per_s"]
        dfi = e["delta_f_inf_hz"]
        ax.set_title(f"{e['event']}  onset {onset.strftime('%H:%M:%S')}Z\n"
                     f"RoCoF {rocof:+.3f} Hz/s  nadir {e['nadir_hz']:.3f} Hz  "
                     f"df_inf {'null' if dfi is None else f'{dfi*1000:+.0f} mHz'}", fontsize=8)
        ax.tick_params(labelsize=7)
        ax.grid(alpha=0.2)
    for ax in axes[n:]:
        ax.axis("off")
    for ax in axes[-cols:]:
        ax.set_xlabel("seconds from onset", fontsize=8)
    fig.suptitle("NESO GB 1 s frequency: detected rapid drops, Jul-Sep 2019 (dotted = pre-event mean, "
                 "red = nadir, shaded = steady-state window [nadir+20 s, nadir+60 s])", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=110)
    plt.close(fig)


EVENT_NOTES = {
    "2019-07-11T07:53:15Z": "Two-stage: first step at 07:53:15Z (2 s-fit RoCoF -0.0235 Hz/s), second steeper step at 07:53:29Z (2 s-fit -0.0605 Hz/s). Onset set to the first step (see onset_override_note).",
    "2019-07-14T21:00:31Z": "Onset is 31 s after a GB settlement-period boundary (22:00 BST); pre-event frequency was already drifting down (pre-event trend -1.85 mHz/s), so part of the drop may be scheduled.",
    "2019-08-09T15:52:33Z": "Documented GB power cut of 9 Aug 2019 (lightning fault 16:52:33 BST, Hornsea + Little Barford losses, LFDD). Multi-stage; the trace oscillates strongly (sample-to-sample swings up to ~60 mHz) after the initial fall. delta_f_inf set to null (see delta_f_inf_status). Official reported losses are in reported_not_measured.",
    "2019-08-11T22:59:59Z": "Onset 1 s before 23:00 UTC = 00:00 BST (start of the GB settlement day). The initial dip (bottom 49.937 Hz at 23:00:05Z) recovered to ~50.0 Hz within ~20 s; the 120 s minimum (49.927 Hz at 23:01:53Z) is a later slow decline. Likely a scheduled change rather than a generation trip; kept because it meets the detection rule.",
}


def event_method_notes(e: dict) -> str:
    parts = [
        "RoCoF: least-squares slope over onset, +1 s, +2 s (1 s sampling; see rocof_alternatives_hz_per_s).",
        "Nadir: minimum in [onset, onset+120 s]" + (" (180 s for this event)" if e["timestamp"] in EVENT_OVERRIDES and "nadir_search_s" in EVENT_OVERRIDES[e["timestamp"]] else "") + ".",
        "delta_f_inf: mean over [nadir+20 s, nadir+60 s] minus pre-event mean (pre-event = mean over [onset-60 s, onset-1 s]).",
    ]
    if e["timestamp"] in EVENT_NOTES:
        parts.append(EVENT_NOTES[e["timestamp"]])
    return " ".join(parts)


def main() -> None:
    files = download()
    s_raw, checks = load(files)
    spikes = flag_spikes(s_raw)
    s = s_raw.copy()
    s[spikes] = np.nan

    clusters = detect(s.values)
    events = []
    for c in clusters:
        det_key = iso(s.index[c[0]])
        if det_key in ONSET_OVERRIDES:
            new_i = int(s.index.get_loc(pd.Timestamp(ONSET_OVERRIDES[det_key]["onset_utc"])))
            c = [new_i] + c  # keep the detector onset as a later stage
        m = metrics(s, c[0], c[1:])
        if det_key in ONSET_OVERRIDES:
            m["onset_override_note"] = ONSET_OVERRIDES[det_key]["note"]
        m["grid"] = "Great Britain (NESO synchronous area)"
        month = pd.Timestamp(m["timestamp"]).strftime("%Y-%m")
        m["source_url"] = SOURCES[month]["url"]
        m["source_file"] = files[month]["path"]
        key = m["timestamp"]
        if key in REPORTED_NOT_MEASURED:
            m["reported_not_measured"] = REPORTED_NOT_MEASURED[key]
        events.append(m)
    events.sort(key=lambda e: e["timestamp"])
    for i, e in enumerate(events, 1):
        e["event"] = f"GB-{e['timestamp'][:10]}-{e['timestamp'][11:19].replace(':', '')}"
        e["method_notes"] = event_method_notes(e)
    # reorder keys
    order = ["event", "timestamp", "onset_local_gb", "grid", "measured_rocof_hz_per_s",
             "rocof_alternatives_hz_per_s", "nadir_hz", "nadir_timestamp", "nadir_seconds_after_onset",
             "nadir_minus_pre_event_hz", "delta_f_inf_hz", "delta_f_inf_status", "pre_event_hz",
             "pre_event_std_mhz", "pre_event_trend_mhz_per_s", "steady_state_window_mean_hz",
             "steady_state_window_std_mhz", "steady_state_window_slope_mhz_per_s", "steady_state_window_utc",
             "additional_detector_hits_within_900s", "first_turning_point_hz", "first_turning_point_timestamp",
             "first_turning_point_seconds_after_onset", "first_turning_point_rebound_mhz", "nadir_note",
             "onset_override_note", "method_notes", "source_url", "source_file", "reported_not_measured"]
    events = [{k: e[k] for k in order if k in e} for e in events]

    doc = {
        "title": "Measured GB frequency events (rapid drops), NESO 1 s historic frequency, Jul-Sep 2019",
        "produced_by": "CERN Spectral (executor) for Spectral Fabric's grid stability instrument",
        "dataset": {
            "name": "NESO Data Portal - System Frequency (historic frequency data, Great Britain, 1 second resolution)",
            "publisher": "National Energy System Operator (NESO), formerly National Grid ESO",
            "portal_url": NESO_PORTAL,
            "license": "NESO Open Data Licence v1.0 (attribution required: 'Supported by National Energy SO Open Data')",
            "license_url": "https://www.neso.energy/data-portal/neso-open-licence",
            "resolution": "1 s",
            "value_quantisation": "0.001 Hz",
            "timestamp_note": ("2019 monthly files carry an explicit '+0100' offset (British Summer Time); all "
                               "timestamps here are converted to UTC. Cross-check: the 9 Aug 2019 onset is "
                               "15:52:33 UTC = 16:52:33 BST, matching the ESO/Ofgem timeline."),
            "files": files,
            "continuity_checks": checks,
            "artefact_spikes_exact_50hz_isolated": [iso(x) for x in spikes],
        },
        "methods": {
            "detection": {
                "onset_trigger": f"1 s step <= {STEP_TRIGGER_HZ*1000:.0f} mHz",
                "onset_walkback": f"onset moved back to the start of the contiguous run of 1 s steps <= {WALKBACK_HZ*1000:.0f} mHz",
                "onset_definition": "onset sample = last sample before the rapid descent begins; the disturbance lies in the 1 s interval after it",
                "drop_criterion": f"min f over [onset, onset+{DROP_WINDOW_S} s] - f(onset) <= {DROP_THRESHOLD_HZ*1000:.0f} mHz",
                "merge": f"candidates within {MERGE_S} s are one event; later candidates are listed as additional_detector_hits_within_900s (same event; on 9 Aug 2019 these hits fall in the strongly oscillating part of the trace and are not interpreted as separate physical stages)",
                "artefacts": f"isolated single-sample values of exactly 50 Hz deviating > {SPIKE_NEIGHBOUR_HZ*1000:.0f} mHz from both neighbours are treated as missing",
            },
            "pre_event_hz": f"mean of samples in [onset-{PRE_WINDOW_S} s, onset-1 s]",
            "measured_rocof_hz_per_s": (f"ordinary least-squares slope of f over the {ROCOF_FIT_S+1} samples onset, onset+1 s, onset+2 s "
                                        "(2 s window from onset). Alternatives: first 1 s difference, steepest 1 s difference within 5 s, 3 s fit."),
            "rocof_limitation": ("At 1 s resolution the initial (inertial) RoCoF cannot be resolved below 1 s; if the disturbance starts "
                                 "mid-interval the first 1 s difference is diluted, and primary response within 1-2 s reduces the slope. "
                                 "Treat values as 1 s-averaged estimates; sub-second RoCoF can be larger in magnitude."),
            "nadir": f"minimum sample in [onset, onset+{NADIR_SEARCH_S} s]; earliest occurrence if tied (9 Aug 2019: 180 s)",
            "delta_f_inf_hz": (f"mean of f over [nadir+{SS_START_S} s, nadir+{SS_END_S} s] minus pre_event_hz; "
                               f"window judged settled if std <= {SETTLED_STD_HZ*1000:.0f} mHz and |trend| <= {SETTLED_SLOPE_MHZ_S} mHz/s"),
        },
        "n_events": len(events),
        "events": events,
    }
    out = HERE / "events.json"
    out.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
    make_plot(s, events, PLOTS / "events_overview.png")
    print(f"wrote {out} with {len(events)} events")
    for e in events:
        dfi = e["delta_f_inf_hz"]
        print(e["event"], e["timestamp"], f"rocof={e['measured_rocof_hz_per_s']:+.4f}",
              f"nadir={e['nadir_hz']:.3f}", e["nadir_timestamp"], f"pre={e['pre_event_hz']:.4f}",
              f"dinf={'null' if dfi is None else f'{dfi:+.4f}'}", "|", e["delta_f_inf_status"][:40])


if __name__ == "__main__":
    main()
