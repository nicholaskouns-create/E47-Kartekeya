"""Does passing the 47/125 occupancy gate go with better decoding?  (Genesis H3 / ledger F-008)
Per recording: accuracy of passing vs failing out-of-fold trials, raw and class-adjusted (the gap computed inside each class, then averaged),
because occupancy can differ by class and then pass/fail would just re-sort the classes. One-sided Wilcoxon across recordings, like Genesis H3."""
import json, numpy as np, pandas as pd
from scipy.stats import wilcoxon
OM = 47 / 125
d = json.load(open("results/viz_data.json"))
rows = []
for u in d["units"]:
    occ, y, ok = map(np.asarray, (u["trial_occupancy"], u["trial_class"], u["trial_correct"]))
    p = np.asarray(u["trial_pass"]).astype(bool)
    raw = ok[p].mean() - ok[~p].mean() if p.any() and (~p).any() else np.nan
    adj = []
    for c in (0, 1):
        a, b = ok[p & (y == c)], ok[~p & (y == c)]
        if len(a) >= 3 and len(b) >= 3:
            adj.append(a.mean() - b.mean())
    mi = 1  # class index 1 = second class in sorted order (motor_imagery / pinch / right_hand)
    rows.append(dict(dataset=u["dataset"], subject=u["subject"], session=u["session"], raw_gap=raw, adj_gap=np.mean(adj) if adj else np.nan,
                     class1_share_pass=y[p].mean() if p.any() else np.nan, class1_share_fail=y[~p].mean() if (~p).any() else np.nan,
                     occ_class0=occ[y == 0].mean(), occ_class1=occ[y == 1].mean()))
df = pd.DataFrame(rows); df.to_csv("results/gate_analysis_units.csv", index=False)
out = []
for ds, g in df.groupby("dataset", sort=False):
    r = dict(dataset=ds, units=len(g))
    for k in ("raw_gap", "adj_gap"):
        v = g[k].dropna().values
        r[k + "_mean"] = v.mean(); r[k + "_pos"] = int((v > 0).sum()); r[k + "_neg"] = int((v < 0).sum())
        try: r[k + "_p_one_sided"] = wilcoxon(v, alternative="greater").pvalue
        except ValueError: r[k + "_p_one_sided"] = np.nan
    r["class1_share_pass"] = g.class1_share_pass.mean(); r["class1_share_fail"] = g.class1_share_fail.mean()
    r["occ_class1_minus_class0"] = (g.occ_class1 - g.occ_class0).mean()
    out.append(r)
t = pd.DataFrame(out); t.to_csv("results/gate_analysis.csv", index=False)
pd.set_option("display.width", 250); print(t.round(4).T.to_string())
