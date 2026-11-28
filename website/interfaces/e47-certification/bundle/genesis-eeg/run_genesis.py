#!/usr/bin/env python
"""Genesis EEG: run the Genesis occupancy / fractal-signature scoring on public motor-imagery EEG.

Definitions are NOT invented here. They come from Nick's Genesis repo
(https://github.com/nicholaskouns-create/Genesis, vendored read-only in ./Genesis_upstream):
  * fractal intent signature = genesis.fractal.FractalIntentSignature (Higuchi/Katz/Petrosian/DFA per channel in
    mu 8-13, beta 13-30, broad 8-32 Hz + Grassberger-Procaccia D2 on broad band)
  * standardize -> genesis.coherence.CoherenceProjection(fraction=47/125, criterion='fisher')
  * occupancy(x) = |Px|^2/|x|^2 ; gate passes when occupancy >= OMEGA_C = 47/125 = 0.376

Datasets (all public, downloaded on demand into ./data):
  BNCI2014_001  MOABB loader (BCI Competition IV 2a, left/right hand MI; MOABB fetches it from NEMAR nm000139)
  ds005342      OpenNeuro, sit-to-stand motor imagery vs idle (openneuro-py)
  nm000309      NEMAR, PardoGarcia2026 chronic MCA stroke, pinch vs fist imagery (NEMAR public S3, sha256-verified)
  synthetic     MOABB FakeDataset noise. SYNTHETIC, plumbing / chance-baseline only.

Examples:
  python run_genesis.py --dataset BNCI2014_001 --subjects 1 2 3
  python run_genesis.py --dataset ds005342 --subjects 1 2
  python run_genesis.py --dataset nm000309 --subjects 1 11
  python run_genesis.py --dataset synthetic
  python run_genesis.py --aggregate          # rebuild results.csv / summary.png / viz_data.json from results/*.json
"""
from __future__ import annotations

import argparse, hashlib, json, os, platform, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "Genesis_upstream"))
os.environ.setdefault("MNE_DATA", str(HERE / "data" / "mne_data"))

import numpy as np
import pandas as pd

OUT = HERE / "results"
DATA = HERE / "data"
SFREQ = 128.0
FMIN, FMAX = 8.0, 32.0
SEED = 47
NEMAR_S3 = "https://nemar.s3.us-east-2.amazonaws.com/nm000309/objects"   # publicurl + fileprefix from the dataset's git-annex remote.log
NEMAR_RAW = "https://raw.githubusercontent.com/nemarDatasets/nm000309/main"


# ----------------------------------------------------------------------------- loaders
def _unit(dataset, subject, session, X, y, ch_names, **extra):
    return dict(dataset=dataset, subject=str(subject), session=str(session), X=np.asarray(X, float), y=np.asarray(y),
                ch_names=list(ch_names), sfreq=SFREQ, **extra)


def load_moabb(code, subjects):
    import moabb.datasets as mds
    from moabb.paradigms import LeftRightImagery
    ds = getattr(mds, code)()
    par = LeftRightImagery(fmin=FMIN, fmax=FMAX, resample=SFREQ)
    units = []
    for s in subjects:
        X, y, meta = par.get_data(ds, subjects=[s])
        ch = par.get_data(ds, subjects=[s], return_epochs=True)[0].ch_names if False else None
        epochs, _, _ = par.get_data(ds, subjects=[s], return_epochs=True)
        ch = epochs.ch_names
        for sess in meta.session.unique():
            idx = np.flatnonzero(meta.session.values == sess)
            units.append(_unit(code, s, sess, X[idx], y[idx], ch, group="healthy", label=f"MOABB {code}",
                               source=f"MOABB {getattr(ds, 'code', code)}"))
    return units


def load_synthetic(subjects):
    from moabb.datasets.fake import FakeDataset
    from moabb.paradigms import LeftRightImagery
    ds = FakeDataset(event_list=("left_hand", "right_hand"), n_sessions=1, n_runs=1, n_subjects=3,
                     channels=("FC3", "C3", "CP3", "Cz", "FC4", "C4", "CP4", "Pz"), sfreq=128, n_events=40, seed=SEED)
    par = LeftRightImagery(fmin=FMIN, fmax=FMAX, resample=SFREQ)
    units = []
    for s in (subjects or ds.subject_list):
        epochs, y, meta = par.get_data(ds, subjects=[s], return_epochs=True)
        X = epochs.get_data()
        for sess in meta.session.unique():
            idx = np.flatnonzero(meta.session.values == sess)
            units.append(_unit("synthetic", s, sess, X[idx], y[idx], epochs.ch_names, group="SYNTHETIC",
                               label="SYNTHETIC noise (MOABB FakeDataset)", source="moabb.datasets.fake.FakeDataset seed=47"))
    return units


def _epoch_continuous(raw, onsets_samples, labels, tmax_s):
    """Band-pass 8-32 Hz, resample to 128 Hz, cut [0, tmax_s) after each onset sample (given at raw's rate)."""
    import mne
    raw.filter(FMIN, FMAX, verbose=False)
    ev = np.column_stack([onsets_samples, np.zeros(len(onsets_samples), int), np.arange(len(onsets_samples)) + 1]).astype(int)
    ep = mne.Epochs(raw, ev, tmin=0.0, tmax=tmax_s - 1.0 / raw.info["sfreq"], baseline=None, preload=True, verbose=False)
    ep.resample(SFREQ, verbose=False)
    X = ep.get_data()
    keep = ep.selection
    n = int(round(tmax_s * SFREQ))
    return X[:, :, :n], np.asarray(labels)[keep], ep.ch_names


def load_ds005342(subjects):
    import mne, openneuro
    target = DATA / "ds005342"
    inc = ["dataset_description.json", "participants.tsv", "README"]
    for s in subjects:
        inc.append(f"sub-{s:03d}/eeg/*")
    openneuro.download(dataset="ds005342", target_dir=str(target), include=inc, max_concurrent_downloads=4)
    units = []
    for s in subjects:
        f = target / f"sub-{s:03d}" / "eeg" / f"sub-{s:03d}_task-sitstand_eeg.set"
        raw = mne.io.read_raw_eeglab(f, preload=True, verbose=False)
        ev, eid = mne.events_from_annotations(raw, verbose=False)
        inv = {v: k for k, v in eid.items()}
        # cue markers 1..4 open the 4 s imagery/idle block; 1,3 = MotorImagery (sit-to-stand / stand-to-sit), 2,4 = Idle
        cues = [(e[0], inv[e[2]]) for e in ev if inv[e[2]] in ("1", "2", "3", "4")]
        samples = [c[0] for c in cues]
        labels = ["motor_imagery" if c[1] in ("1", "3") else "idle" for c in cues]
        X, y, ch = _epoch_continuous(raw, samples, labels, 4.0)
        units.append(_unit("ds005342", s, "offline+online", X, y, ch, group="healthy", label="OpenNeuro ds005342 (sit-to-stand MI vs idle)",
                           source="OpenNeuroDatasets/ds005342 v1.0.3, doi:10.18112/openneuro.ds005342.v1.0.3"))
    return units


def _http(url, dest=None):
    req = urllib.request.Request(url, headers={"User-Agent": "genesis-eeg/0.1"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read() if dest is None else None
        if dest is not None:
            with open(dest, "wb") as fh:
                while chunk := r.read(1 << 20):
                    fh.write(chunk)
        return data


def fetch_nemar_edf(sub, ses):
    """git-annex pointer -> key -> public S3 object, verified against the SHA256 embedded in the key."""
    stem = f"sub-{sub}/ses-{ses}/eeg/sub-{sub}_ses-{ses}_task-imagery_run-0"
    ptr = _http(f"{NEMAR_RAW}/{stem}_eeg.edf").decode().strip()
    key = ptr.split("/")[-1]                       # SHA256E-s<size>--<sha256>.edf
    size, sha = key.split("-s")[1].split("--")[0], key.split("--")[1].split(".")[0]
    dest = DATA / "nm000309" / f"sub-{sub}_ses-{ses}.edf"
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists() or dest.stat().st_size != int(size):
        print(f"[nm000309] downloading {key} ({int(size) / 1e6:.0f} MB)")
        _http(f"{NEMAR_S3}/{key}", dest)
    h = hashlib.sha256()
    with open(dest, "rb") as fh:
        while chunk := fh.read(1 << 22):
            h.update(chunk)
    if h.hexdigest() != sha:
        raise RuntimeError(f"sha256 mismatch for {dest}: {h.hexdigest()} != {sha}")
    ev = pd.read_csv(__import__("io").StringIO(_http(f"{NEMAR_RAW}/{stem}_events.tsv").decode()), sep="\t")
    return dest, ev


def load_nm000309(subjects, session="0pre"):
    import mne
    parts = pd.read_csv(__import__("io").StringIO(_http(f"{NEMAR_RAW}/participants.tsv").decode()), sep="\t")
    units = []
    for s in subjects:
        edf, ev = fetch_nemar_edf(s, session)
        raw = mne.io.read_raw_edf(edf, preload=True, verbose=False)
        raw.pick("eeg") if "eeg" in raw.get_channel_types() else None
        samples = np.round(ev["onset"].values * raw.info["sfreq"]).astype(int)
        X, y, ch = _epoch_continuous(raw, samples, ev["trial_type"].values, 1.5)
        grp = parts.loc[parts.participant_id == f"sub-{s}", "group"].iloc[0] if (parts.participant_id == f"sub-{s}").any() else "n/a"
        readme_grp = "chronic MCA stroke" if s in (1, 3, 4, 5, 6, 7, 8, 9, 10) else "healthy control" if s >= 11 else "chronic MCA stroke (lost to follow-up)"
        units.append(_unit("nm000309", s, session, X, y, ch, group=readme_grp, participants_tsv_group=grp,
                           label="NEMAR nm000309 PardoGarcia2026 (pinch vs fist MI)",
                           source="nemarDatasets/nm000309 v1.0.1, doi:10.82901/nemar.nm000309"))
    return units


# ----------------------------------------------------------------------------- scoring
def _signatures(X, n_jobs):
    from genesis import FractalIntentSignature
    return FractalIntentSignature(sfreq=SFREQ, n_jobs=n_jobs).transform(X)


def _windows(X, win_s, step_s):
    w, st = int(round(win_s * SFREQ)), int(round(step_s * SFREQ))
    starts = list(range(0, X.shape[2] - w + 1, st))
    Xw = np.stack([X[:, :, s:s + w] for s in starts], axis=1)             # trials x windows x ch x w
    return Xw, [round((s + w / 2) / SFREQ, 3) for s in starts]


def _fit(Ftr, ytr):
    from genesis import CoherenceProjection
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.preprocessing import StandardScaler
    sc = StandardScaler().fit(Ftr)
    Z = sc.transform(Ftr)
    pr = CoherenceProjection(fraction=47 / 125, criterion="fisher").fit(Z, ytr)
    lda = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto").fit(pr.transform(Z), ytr)
    return sc, pr, lda


def score_unit(u, n_jobs=-1):
    from genesis import OMEGA_C
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import StratifiedKFold
    X, y = u["X"], u["y"]
    classes = sorted(np.unique(y))
    yb = (y == classes[1]).astype(int)
    T = X.shape[2] / SFREQ
    F = _signatures(X, n_jobs)
    win_s = min(1.0, T / 2)
    Xw, centers = _windows(X, win_s, win_s / 2)
    nt, nw = Xw.shape[:2]
    Fw = _signatures(Xw.reshape(nt * nw, *Xw.shape[2:]), n_jobs).reshape(nt, nw, -1)
    n_splits = int(min(5, np.bincount(yb).min()))
    skf = StratifiedKFold(n_splits, shuffle=True, random_state=SEED)
    occ, pred, proba = np.zeros(nt), np.zeros(nt, int), np.zeros(nt)
    occ_t = np.zeros((nt, nw))
    rng = np.random.default_rng(SEED)
    ysh = rng.permutation(yb)
    occ_sh = np.zeros(nt)
    for tr, te in skf.split(F, yb):
        sc, pr, lda = _fit(F[tr], yb[tr])
        Z = sc.transform(F[te])
        occ[te] = pr.occupancy(Z)
        proba[te] = lda.predict_proba(pr.transform(Z))[:, 1]
        pred[te] = lda.predict(pr.transform(Z))
        # time-resolved: scaler+projection fitted on the training trials' windows, occupancy on test windows
        ytr_w = np.repeat(yb[tr], nw)
        sc_w, pr_w, _ = _fit(Fw[tr].reshape(-1, Fw.shape[2]), ytr_w)
        occ_t[te] = pr_w.occupancy(sc_w.transform(Fw[te].reshape(-1, Fw.shape[2]))).reshape(len(te), nw)
    for tr, te in StratifiedKFold(n_splits, shuffle=True, random_state=SEED + 1).split(F, ysh):   # label-shuffled control
        sc, pr, _ = _fit(F[tr], ysh[tr])
        occ_sh[te] = pr.occupancy(sc.transform(F[te]))
    passed = occ >= OMEGA_C
    correct = pred == yb
    # descriptive (in-sample) channel view: which channels' features sit in the 47/125 subspace
    sc, pr, _ = _fit(F, yb)
    d, nch = F.shape[1], len(u["ch_names"])
    kept = np.zeros(d)
    kept[np.argmax(pr.basis_, axis=0)] = 1.0
    nblock = d // nch
    keep_by_ch = kept.reshape(nblock, nch).mean(axis=0)
    # channel-level fractal dimensions, per class, from the signature layout (band-major, measure, channel)
    layout = [(b, m) for b in ("mu", "beta", "broad") for m in ("higuchi", "katz", "petrosian", "dfa")] + [("broad", "correlation")]
    ch_fd = {}
    for bi, (b, m) in enumerate(layout):
        blk = F[:, bi * nch:(bi + 1) * nch]
        ch_fd[f"{m}|{b}"] = {str(c): np.round(blk[yb == ci].mean(axis=0), 4).tolist() for ci, c in enumerate(classes)}
    auc = float(roc_auc_score(yb, proba)) if len(np.unique(yb)) == 2 else float("nan")
    return dict(
        dataset=u["dataset"], subject=u["subject"], session=u["session"], label=u["label"], group=u.get("group"),
        participants_tsv_group=u.get("participants_tsv_group"), source=u["source"], classes=classes,
        n_trials=int(nt), n_channels=nch, trial_sec=round(T, 3), n_signature_features=int(d), subspace_dim=int(pr.k_),
        threshold=OMEGA_C, mean_occupancy=float(occ.mean()), median_occupancy=float(np.median(occ)),
        pass_rate=float(passed.mean()), passes_threshold_on_mean=bool(occ.mean() >= OMEGA_C),
        acc_when_pass=float(correct[passed].mean()) if passed.any() else float("nan"),
        acc_when_fail=float(correct[~passed].mean()) if (~passed).any() else float("nan"),
        auc_oof=auc, acc_oof=float(correct.mean()),
        mean_occupancy_shuffled_labels=float(occ_sh.mean()), pass_rate_shuffled_labels=float((occ_sh >= OMEGA_C).mean()),
        mean_occupancy_by_class={str(c): float(occ[yb == i].mean()) for i, c in enumerate(classes)},
        n_cv_splits=n_splits,
        trial_occupancy=np.round(occ, 4).tolist(), trial_class=yb.tolist(),
        time_centers_s=centers, window_s=win_s,
        time_occupancy_by_class={str(c): np.round(occ_t[yb == i].mean(axis=0), 4).tolist() for i, c in enumerate(classes)},
        time_occupancy_all=np.round(occ_t.mean(axis=0), 4).tolist(),
        ch_names=u["ch_names"], channel_fractal=ch_fd, channel_subspace_share=np.round(keep_by_ch, 3).tolist(),
    )


# ----------------------------------------------------------------------------- aggregate / plot
def aggregate():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    OUT.mkdir(exist_ok=True)
    runs = []
    for f in sorted((OUT / "runs").glob("*.json")):
        runs += json.loads(f.read_text())["units"]
    if not runs:
        print("no runs yet"); return
    scalar = [k for k, v in runs[0].items() if not isinstance(v, (list, dict))]
    df = pd.DataFrame([{k: r[k] for k in scalar} for r in runs])
    df.to_csv(OUT / "results.csv", index=False)
    (OUT / "viz_data.json").write_text(json.dumps({"threshold": 47 / 125, "units": runs}))
    colors = {"BNCI2014_001": "#3b82f6", "ds005342": "#10b981", "nm000309": "#f59e0b", "synthetic": "#9ca3af"}
    fig, ax = plt.subplots(1, 2, figsize=(14, 5.5), gridspec_kw={"width_ratios": [1.5, 1]})
    for i, r in enumerate(runs):
        c = colors.get(r["dataset"], "k")
        occ = np.asarray(r["trial_occupancy"])
        ax[0].scatter(np.full(occ.size, i) + np.random.default_rng(i).uniform(-.25, .25, occ.size), occ, s=5, alpha=.25, color=c)
        ax[0].plot([i - .35, i + .35], [r["mean_occupancy"]] * 2, color=c, lw=3)
        ax[0].plot([i], [r["mean_occupancy_shuffled_labels"]], "kx", ms=6)
    ax[0].axhline(47 / 125, color="r", ls="--", label="47/125 = 0.376")
    ax[0].set_xticks(range(len(runs)))
    short = {"BNCI2014_001": "BNCI", "ds005342": "ds005342", "nm000309": "nm000309", "synthetic": "SYNTH"}
    ax[0].set_xticklabels([f"{short.get(r['dataset'], r['dataset'])}\nS{r['subject']}\n{str(r['session'])[:6]}" for r in runs], fontsize=7)
    ax[0].set_ylabel("out-of-fold occupancy |Px|²/|x|²"); ax[0].set_title("Per-trial occupancy (dots), mean (bar), label-shuffled mean (x)")
    ax[0].legend(handles=[plt.Line2D([], [], color=c, lw=3, label=k) for k, c in colors.items()] + [plt.Line2D([], [], color="r", ls="--", label="47/125")], fontsize=8)
    for r in runs:
        ax[1].plot(r["time_centers_s"], r["time_occupancy_all"], color=colors.get(r["dataset"], "k"), alpha=.8)
    ax[1].axhline(47 / 125, color="r", ls="--"); ax[1].set_xlabel("window centre in trial (s)"); ax[1].set_title("Time-resolved occupancy"); ax[1].set_ylabel("occupancy")
    fig.suptitle("Genesis EEG: occupancy vs 47/125 gate (synthetic = pure noise baseline)")
    fig.tight_layout(); fig.savefig(OUT / "summary.png", dpi=140)
    print(df[["dataset", "subject", "session", "n_trials", "mean_occupancy", "pass_rate", "auc_oof", "mean_occupancy_shuffled_labels"]].to_string())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dataset", choices=["BNCI2014_001", "ds005342", "nm000309", "synthetic", "PhysionetMI"])
    ap.add_argument("--subjects", type=int, nargs="*", default=[1])
    ap.add_argument("--session", default="0pre", help="nm000309 only: 0pre or 1post")
    ap.add_argument("--n-jobs", type=int, default=-1)
    ap.add_argument("--aggregate", action="store_true")
    a = ap.parse_args()
    if a.dataset:
        t0 = time.time()
        if a.dataset == "synthetic":
            units = load_synthetic(a.subjects if a.subjects != [1] else None)
        elif a.dataset == "ds005342":
            units = load_ds005342(a.subjects)
        elif a.dataset == "nm000309":
            units = load_nm000309(a.subjects, a.session)
        else:
            units = load_moabb(a.dataset, a.subjects)
        res = [score_unit(u, a.n_jobs) for u in units]
        import mne, moabb
        meta = dict(dataset=a.dataset, subjects=a.subjects, run_at=time.strftime("%Y-%m-%d %H:%M %Z"), seconds=round(time.time() - t0, 1),
                    python=platform.python_version(), moabb=moabb.__version__, mne=mne.__version__, threshold="47/125=0.376")
        (OUT / "runs").mkdir(parents=True, exist_ok=True)
        (OUT / "runs" / f"{a.dataset}.json").write_text(json.dumps({"meta": meta, "units": res}))
        print(f"{a.dataset}: scored {len(res)} unit(s) in {meta['seconds']}s")
    aggregate()


if __name__ == "__main__":
    main()
