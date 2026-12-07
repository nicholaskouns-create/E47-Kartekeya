#!/usr/bin/env python3
"""Grid stability instrument: validator for the frequency-stability bounds.

Applies each bound of Nick Kouns' derivation (1 RoCoF, 2 steady state,
3 kinetic energy, 4 Lyapunov, 5 clearing time, 6/6' N-1 LODF, 7 Heff->Rmax,
8/8' contraction incl. the E47 instance) to real public data and checks it
exactly (fractions / sympy) where possible and numerically otherwise.

Inputs (./fetch_data.sh):
  data/gppd_github.csv  WRI Global Power Plant Database v1.3.0 (CC BY 4.0).
                        Earth Engine id WRI/GPPD/power_plants (EE copy v1.1.0).
  data/case14.m, data/case118.m  MATPOWER test cases (BSD-3-Clause).
Optional hooks (folded in when present, never required):
  frequency/events.json measured grid-frequency events (teammate CERN Spectral)
  formal/               Lean / Coq proofs (teammate HEPData Cert), hashed into
                        SHA256SUMS and recorded in results.json.

Outputs: results.json (PASS/FAIL per bound), aggregates.json (per-country
inertia table used by the HTML interface), SHA256SUMS.

Every modelling constant below is an ASSUMPTION and is listed in
results.json["assumptions"] with its source. Nothing is invented: plant
capacities and generation come from GPPD; network data from MATPOWER.
"""
from __future__ import annotations
import hashlib, json, math, platform, random, re, sys, time, runpy
from fractions import Fraction as Fr
from pathlib import Path

import numpy as np
import pandas as pd
import sympy as sp

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

# ---------------------------------------------------------------- assumptions
# Inertia constants H (s, on machine rating; MW rating used as MVA, pf = 1).
# Kundur, Power System Stability and Control (1994), Table 3.2:
#   thermal 2-pole (3000/3600 rpm) 2.5-6.0 s; thermal 4-pole 4.0-10.0 s;
#   hydraulic 2.0-4.0 s.  Central value = midpoint of the range, except
# nuclear, whose central value is the midpoint of 4.0-4.8 s from
# Ayamolowo et al., J. Electr. Syst. Inf. Technol. 9:11 (2022), Table 4.
H_TABLE = {  # fuel: (low, central, high, source)
    "Coal":         (2.5, 4.25, 6.0, "Kundur T3.2 thermal 2-pole"),
    "Gas":          (2.5, 4.25, 6.0, "Kundur T3.2 thermal 2-pole (gas/CC treated as thermal)"),
    "Oil":          (2.5, 4.25, 6.0, "Kundur T3.2 thermal 2-pole"),
    "Petcoke":      (2.5, 4.25, 6.0, "Kundur T3.2 thermal 2-pole"),
    "Cogeneration": (2.5, 4.25, 6.0, "Kundur T3.2 thermal 2-pole"),
    "Biomass":      (2.5, 4.25, 6.0, "Kundur T3.2 thermal 2-pole"),
    "Waste":        (2.5, 4.25, 6.0, "Kundur T3.2 thermal 2-pole"),
    "Geothermal":   (2.5, 4.25, 6.0, "Kundur T3.2 thermal 2-pole"),
    "Nuclear":      (4.0, 4.4, 10.0, "Ayamolowo 2022 T4 (4.0-4.8) central; Kundur T3.2 4-pole high"),
    "Hydro":        (2.0, 3.0, 4.0, "Kundur T3.2 hydraulic"),
    "Wind":         (0.0, 0.0, 0.0, "inverter-coupled (type 3/4); no synchronous inertia assumed"),
    "Solar":        (0.0, 0.0, 0.0, "inverter-coupled; no synchronous inertia"),
    "Storage":      (0.0, 0.0, 0.0, "GPPD 'Storage' treated as battery (inverter); pumped hydro is mostly under 'Hydro'"),
    "Wave and Tidal": (0.0, 0.0, 0.0, "treated as inverter-coupled"),
    "Other":        (0.0, 0.0, 0.0, "unknown technology: excluded (0)"),
}
IBR_FUELS = {"Wind", "Solar", "Storage", "Wave and Tidal"}
# Mains frequency (Hz) by ISO3, from public mains-frequency listings; all
# other countries 50 Hz. Japan is split (east 50 / west 60): flagged, 60 used.
F60 = set("""USA CAN MEX GTM BLZ SLV HND NIC CRI PAN CUB DOM HTI PRI BHS TTO GUY SUR
VEN COL ECU PER BRA KOR TWN PHL SAU LBR JPN BMU ATG KNA ABW CYM GUM ASM FSM MHL PLW VIR MSR""".split())
MIXED_F = {"JPN": "east 50 Hz / west 60 Hz; 60 Hz used"}
# Synchronous-area aggregates (approximate membership, labelled).
AREAS = {
    "XCE": ("Continental Europe (ENTSO-E RG CE, approx.)",
            "AUT BEL BIH BGR CHE CZE DEU ESP FRA GRC HRV HUN ITA LUX MNE MKD NLD POL PRT ROU SRB SVK SVN ALB TUR UKR MDA".split()),
    "XNO": ("Nordic (NOR+SWE+FIN, Denmark-East omitted)", "NOR SWE FIN".split()),
}
DROOP_R = 0.05          # 5 % governor droop on all dispatched synchronous MW (optimistic)
DFCRIT_FRAC = 0.01      # steady-state limit 1 % of f0 (0.5 Hz at 50 Hz; GB statutory 49.5 Hz)
RMAX_HZ_S = 1.0         # RoCoF limit 1 Hz/s (GB loss-of-mains setting after ALoMCP; ENTSO-E withstand guidance is 2 Hz/s over 500 ms)
H_VIRT = 4.0            # virtual inertia constant of a grid-forming inverter, s (Ayamolowo 2022 T4 ESS 2-4 s, upper)
GEN_COLS = ["generation_gwh_2019", "generation_gwh_2018", "generation_gwh_2017", "estimated_generation_gwh_2017"]

ASSUMPTIONS = {
    "H_per_fuel_s": {k: dict(low=v[0], central=v[1], high=v[2], source=v[3]) for k, v in H_TABLE.items()},
    "mva_equals_mw": "plant MW capacity used as machine MVA rating (pf = 1)",
    "dispatch": "average dispatched MW = first available of " + ", ".join(GEN_COLS) + " (GWh*1000/8760, capped at capacity); plants with no value use the global median capacity factor of their fuel",
    "inertia_bracket": "E_dispatch (H x average MW) and E_installed (H x capacity) bracket online kinetic energy; online MVA lies between average output and installed capacity",
    "country_as_area": "each country treated as one synchronous area (not true for e.g. USA, JPN, DNK, interconnected EU states); see XCE / XNO aggregates",
    "f0": "50 Hz except listed 60 Hz countries; " + "; ".join(f"{k}: {v}" for k, v in MIXED_F.items()),
    "dP_max": "largest single GPPD plant in the area (plant, not unit; conservative N-1 loss proxy)",
    "droop": f"K = dispatched synchronous MW / (R f0), R = {DROOP_R}",
    "df_crit": f"{DFCRIT_FRAC} x f0",
    "R_max_Hz_per_s": RMAX_HZ_S,
    "H_virt_s": H_VIRT,
    "clearing": "SMIB, Pm = 1 pu, Pmax = 2 pu pre/post fault, bolted fault Pe = 0 during fault; dw_crit from the equal-area critical clearing angle",
    "lyapunov": "single-machine forward-Euler swing step, pu, H = 4.25 s, D = 1 pu",
    "nadir_model": "aggregate swing + first-order governor, labelled model, not a measurement",
}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ------------------------------------------------------------- GPPD inertia
def gppd_aggregates():
    df = pd.read_csv(DATA / "gppd_github.csv", low_memory=False)
    df = df[df.capacity_mw > 0].copy()
    gen = df[GEN_COLS[0]]
    for c in GEN_COLS[1:]:
        gen = gen.fillna(df[c])
    df["avg_mw"] = (gen * 1000 / 8760).clip(lower=0)
    df["avg_mw"] = np.minimum(df["avg_mw"], df.capacity_mw)
    cf = (df.avg_mw / df.capacity_mw).groupby(df.primary_fuel).median()
    miss = df.avg_mw.isna()
    df.loc[miss, "avg_mw"] = df.loc[miss, "capacity_mw"] * df.loc[miss, "primary_fuel"].map(cf).fillna(0)
    for k, i in (("low", 0), ("central", 1), ("high", 2)):
        df["H_" + k] = df.primary_fuel.map({f: v[i] for f, v in H_TABLE.items()}).fillna(0.0)
    df["ibr"] = df.primary_fuel.isin(IBR_FUELS)

    def agg(sub, code, name, f0, flag=None):
        sync = sub[~sub.ibr]
        big = sub.loc[sub.capacity_mw.idxmax()]
        r = dict(code=code, name=name, f0=f0, plants=int(len(sub)),
                 cap_mw=round(float(sub.capacity_mw.sum()), 1),
                 sync_cap_mw=round(float(sync.capacity_mw.sum()), 1),
                 ibr_cap_mw=round(float(sub[sub.ibr].capacity_mw.sum()), 1),
                 sync_avg_mw=round(float(sync.avg_mw.sum()), 1),
                 ibr_avg_mw=round(float(sub[sub.ibr].avg_mw.sum()), 1),
                 E_inst_mws=round(float((sub.H_central * sub.capacity_mw).sum()), 1),
                 E_disp_mws=round(float((sub.H_central * sub.avg_mw).sum()), 1),
                 E_low_mws=round(float((sub.H_low * sub.avg_mw).sum()), 1),
                 E_high_mws=round(float((sub.H_high * sub.capacity_mw).sum()), 1),
                 dPmax_mw=round(float(big.capacity_mw), 1),
                 dPmax_plant=str(big["name"]), dPmax_fuel=str(big.primary_fuel),
                 fuel_cap_mw={f: round(float(v), 1) for f, v in sub.groupby("primary_fuel").capacity_mw.sum().items()})
        r["ibr_share_cap"] = round(r["ibr_cap_mw"] / r["cap_mw"], 4) if r["cap_mw"] else 0
        r["ibr_share_energy"] = round(r["ibr_avg_mw"] / (r["ibr_avg_mw"] + r["sync_avg_mw"]), 4) if (r["ibr_avg_mw"] + r["sync_avg_mw"]) else 0
        if flag:
            r["flag"] = flag
        return r

    rows = []
    for (c, name), sub in df.groupby(["country", "country_long"]):
        rows.append(agg(sub, c, name, 60 if c in F60 else 50, MIXED_F.get(c)))
    for code, (name, members) in AREAS.items():
        sub = df[df.country.isin(members)]
        rows.append(agg(sub, code, name, 50, "synchronous-area aggregate; members: " + " ".join(members)))
    rows.sort(key=lambda r: -r["cap_mw"])
    return rows, dict(rows=int(len(df)), countries=int(df.country.nunique()),
                      capacity_mw=round(float(df.capacity_mw.sum()), 1),
                      median_cf_by_fuel={k: round(float(v), 4) for k, v in cf.items()})


# ------------------------------------------------------------ bound checks
def exact_rocof():
    H, f0, dP, dPm, fd = sp.symbols("H f0 dP dPmax fdot", positive=True)
    sol = sp.solve(sp.Eq(2 * H * fd, f0 * dP), fd)[0]
    gap = sp.simplify(f0 * dPm / (2 * H) - sol)          # = f0 (dPmax - dP)/(2H) >= 0
    symbolic_ok = sp.simplify(gap - f0 * (dPm - dP) / (2 * H)) == 0
    rnd = random.Random(47); bad = 0; n = 20000
    for _ in range(n):
        Hq = Fr(rnd.randint(1, 4000), 100); f = Fr(rnd.choice([50, 60])); m = Fr(rnd.randint(0, 5000))
        p = Fr(rnd.randint(-int(m), int(m))) if m else Fr(0)
        fdq = f * p / (2 * Hq)
        bad += abs(fdq) > f * m / (2 * Hq)
    return dict(symbolic_gap="f0*(dPmax-|dP|)/(2H)", symbolic_ok=bool(symbolic_ok), exact_cases=n, exact_violations=bad)


ESO_9AUG = dict(
    event="GB-2019-08-09-155233",
    inertia_prior_mvas=219632, inertia_label="reported: National Grid ESO LFDD 09/08/2019 incident report, appendices Q42, inertia immediately prior to the trip (16:52 BST)",
    inertia_url="https://www.ofgem.gov.uk/sites/default/files/docs/eso_technical_report_-_appendices_-_final.pdf",
    loss_stages=[("initial: 150 MW embedded (vector shift) + 737 MW Hornsea + 244 MW Little Barford steam turbine", 1131),
                 ("+ 350 MW embedded tripped on RoCoF protection (cumulative)", 1481)])
SCHEDULED_HINTS = {"GB-2019-08-11-225959": "probably scheduled change rather than a trip (starts 1 s before 23:00 UTC = 00:00 BST)",
                   "GB-2019-07-14-210031": "starts 31 s after 22:00 BST settlement-period boundary; part of the drop may be scheduled"}
ROCOF_CAVEAT = "NESO data are 1 s samples: measured RoCoF is a 1 s average, so the inertial RoCoF just after a step can be larger. 'Inside the bound' is therefore weaker than a proof."


def check_b1(aggs, events):
    exact = exact_rocof()
    table = []
    for r in aggs:
        if r["E_disp_mws"] > 0 and r["E_inst_mws"] > 0:
            table.append(dict(code=r["code"], f0=r["f0"], dPmax_mw=r["dPmax_mw"],
                              rocof_bound_disp=r["f0"] * r["dPmax_mw"] / (2 * r["E_disp_mws"]),
                              rocof_bound_inst=r["f0"] * r["dPmax_mw"] / (2 * r["E_inst_mws"])))
    gb = next(r for r in aggs if r["code"] == "GBR")
    f0 = gb["f0"]
    E_lo, E_hi = gb["E_disp_mws"], gb["E_inst_mws"]      # GPPD GB kinetic-energy bracket
    dp_gb = gb["dPmax_mw"]                                # largest GB plant (Pembroke), N-1 loss proxy
    rows = []
    for e in events:
        meas_fit = abs(float(e["measured_rocof_hz_per_s"]))
        meas_1s = abs(float(e["rocof_alternatives_hz_per_s"]["steepest_1s_difference_within_5s"]))
        st = e.get("delta_f_inf_status", "")
        row = dict(event=e["event"], timestamp_utc=e["timestamp"],
                   measured_rocof_2s_fit_hz_s=meas_fit, measured_rocof_steepest_1s_hz_s=meas_1s,
                   nadir_hz=e.get("nadir_hz"), delta_f_inf_hz=e.get("delta_f_inf_hz"),
                   delta_f_inf_settled=st.startswith("quasi-steady"),
                   scheduled_flag=SCHEDULED_HINTS.get(e["event"]),
                   two_stage="two-stage" in (e.get("onset_override_note") or ""))
        # GPPD GB envelope: loss <= largest plant, inertia in [E_lo, E_hi]
        b_lo = f0 * dp_gb / (2 * E_lo)   # lower-inertia end -> larger bound
        b_hi = f0 * dp_gb / (2 * E_hi)   # upper-inertia end -> tighter bound
        row["gppd_envelope"] = dict(
            dPmax_mw=dp_gb, dPmax_label=f"largest GB plant in GPPD ({gb['dPmax_plant']})",
            E_mws=[E_lo, E_hi], bound_hz_s=[round(b_hi, 4), round(b_lo, 4)],
            inside_all=meas_1s <= min(b_lo, b_hi), inside_some=(min(b_lo, b_hi) < meas_1s <= max(b_lo, b_hi)),
            implied_min_loss_mw=[round(meas_1s * 2 * E_lo / f0, 1), round(meas_1s * 2 * E_hi / f0, 1)],
            implied_label="loss needed for the measured |RoCoF| to equal the bound, for inertia at each end of the GPPD bracket")
        if e["event"] == ESO_9AUG["event"]:
            E = ESO_9AUG["inertia_prior_mvas"]
            rep = []
            for lab, dp in ESO_9AUG["loss_stages"]:
                b = f0 * dp / (2 * E)
                rep.append(dict(loss_stage=lab, dP_mw=dp, inertia_mvas=E, bound_hz_s=round(b, 4),
                                fit_inside=meas_fit <= b, steepest_1s_inside=meas_1s <= b))
            row["reported_eso"] = dict(label=ESO_9AUG["inertia_label"], url=ESO_9AUG["inertia_url"], cases=rep,
                                       implied_loss_at_reported_inertia_mw=round(meas_1s * 2 * E / f0, 1))
        rows.append(row)
    n = len(rows)
    env_all = sum(r["gppd_envelope"]["inside_all"] for r in rows)
    rep = next((r["reported_eso"] for r in rows if "reported_eso" in r), None)
    ok = exact["symbolic_ok"] and exact["exact_violations"] == 0
    summary = dict(events=n, envelope_inside_all=env_all,
                   envelope_inside_some=sum(r["gppd_envelope"]["inside_some"] for r in rows),
                   envelope_outside_all=n - env_all - sum(r["gppd_envelope"]["inside_some"] for r in rows),
                   reported_9aug=[dict(loss_stage=c["loss_stage"], bound=c["bound_hz_s"], fit_inside=c["fit_inside"],
                                       steepest_1s_inside=c["steepest_1s_inside"]) for c in (rep or {}).get("cases", [])],
                   caveat=ROCOF_CAVEAT,
                   envelope_note="For events other than 9 Aug the infeed loss is not published; the envelope uses GPPD inputs (GB inertia bracket, largest GB plant as loss). It is informative only if the actual loss did not exceed that plant.")
    return dict(status="PASS" if ok else "FAIL", exact=exact, measured_events=rows, measured_summary=summary,
                measured_events_note=None if events else "frequency/events.json not present; measured-RoCoF check not run",
                per_area_count=len(table)), table


def nadir_witness(E_mws, f0, dP, K, Tg=8.0, dt=0.01, T=120.0):
    """Aggregate swing + first-order governor: 2E/f0 d(df)/dt = Pg - dP;
    Tg dPg/dt = -K df - Pg. Returns (df_inf, nadir)."""
    df = 0.0; pg = 0.0; nadir = 0.0
    for _ in range(int(T / dt)):
        ddf = f0 * (pg - dP) / (2 * E_mws)
        dpg = (-K * df - pg) / Tg
        df += dt * ddf; pg += dt * dpg; nadir = min(nadir, df)
    return df, nadir


def check_b2(aggs):
    a, K, L, c = sp.symbols("dfinf K dPloss dfcrit", real=True)
    exact_ok = sp.simplify((-L / K) + c - (K * c - L) / K) == 0     # dfinf + dfcrit = (K dfcrit - dPloss)/K > 0
    rows = []; bad = 0
    for r in aggs:
        if r["sync_avg_mw"] <= 0:
            continue
        Kq = Fr(r["sync_avg_mw"]).limit_denominator(10**6) / (Fr(DROOP_R).limit_denominator() * r["f0"])
        loss = Fr(r["dPmax_mw"]).limit_denominator(10**6); crit = Fr(DFCRIT_FRAC).limit_denominator() * r["f0"]
        dfinf = -loss / Kq
        hyp = loss < Kq * crit
        concl = dfinf > -crit
        bad += hyp and not concl
        rows.append(dict(code=r["code"], K_mw_per_hz=float(Kq), dfinf_hz=float(dfinf), dfcrit_hz=float(crit),
                         hypothesis=bool(hyp), conclusion=bool(concl)))
    gb = next(r for r in aggs if r["code"] == "GBR")
    Kgb = gb["sync_avg_mw"] / (DROOP_R * 50)
    # witness for the caveat: GB's own largest-plant loss (GPPD), same model
    loss_w = gb["dPmax_mw"]
    dfinf_w, nadir_w = nadir_witness(gb["E_disp_mws"], 50, loss_w, Kgb)
    caveat = dict(model="aggregate swing + first-order governor (Tg = 8 s), GBR dispatch-weighted E and K",
                  dP_mw=round(loss_w, 1), dfinf_hz=dfinf_w, nadir_hz=nadir_w, dfcrit_hz=DFCRIT_FRAC * 50,
                  steady_state_within=dfinf_w > -DFCRIT_FRAC * 50, nadir_within=nadir_w > -DFCRIT_FRAC * 50)
    caveat["demonstrates_non_implication"] = caveat["steady_state_within"] and not caveat["nadir_within"]
    ok = exact_ok and bad == 0 and caveat["demonstrates_non_implication"]
    return dict(status="PASS" if ok else "FAIL", symbolic_ok=bool(exact_ok), areas=len(rows),
                areas_meeting_hypothesis=sum(r["hypothesis"] for r in rows), implication_violations=bad,
                nadir_caveat=caveat), rows


def check_b3(aggs):
    # E(w) = E0 (w/w0)^2; with |f| <= f0 + 1 % the bound is E0 (1.01)^2. Exact on every area.
    bad = 0
    for r in aggs:
        E0 = Fr(r["E_inst_mws"]).limit_denominator(10**6); f0 = Fr(r["f0"]); fmax = f0 * Fr(101, 100)
        for f in (f0 * Fr(k, 100) for k in range(-101, 102)):
            E = E0 * (f / f0) ** 2
            bad += not (0 <= E <= E0 * (fmax / f0) ** 2)
    world = sum(r["E_inst_mws"] for r in aggs if r["code"][0] != "X")
    return dict(status="PASS" if bad == 0 else "FAIL", exact_cases=len(aggs) * 203, violations=bad,
                world_installed_kinetic_energy_GWs=round(world / 1000, 1))


def check_b4():
    # forward Euler on M dw/dt = -D w:  w' = w (1 - hD/M);  V = M w^2 / 2
    # V' - V = -(hD) w^2 + r,  r = (hD)^2 w^2 / (2M);  r <= hD w^2  <=>  h <= 2M/D.
    M = Fr(2) * Fr(17, 4); D = Fr(1); hcrit = 2 * M / D
    out = []
    for h in (Fr(1, 10), Fr(1), hcrit, hcrit + Fr(1, 2)):
        w = Fr(1, 100); V = [M * w * w / 2]; hyp = True
        for _ in range(200):
            r = (h * D) ** 2 * w * w / (2 * M)
            hyp &= r <= h * D * w * w
            w = w * (1 - h * D / M); V.append(M * w * w / 2)
        mono = all(V[i + 1] <= V[i] for i in range(len(V) - 1))
        out.append(dict(h=str(h), hypothesis=hyp, monotone=mono, implication_ok=(not hyp) or mono))
    ok = all(o["implication_ok"] for o in out) and out[0]["monotone"] and not out[-1]["hypothesis"] and not out[-1]["monotone"]
    return dict(status="PASS" if ok else "FAIL", h_crit=str(hcrit), cases=out,
                note="hypothesis r_k <= D w_k^2 holds exactly iff h <= 2M/D; past it V grows (control)")


def check_b5():
    d0 = math.asin(0.5); dmax = math.pi - d0
    dcr = math.acos(0.5 * (dmax - d0) + math.cos(dmax))
    rows = []; bad = 0
    for fuel in ("Coal", "Nuclear", "Hydro"):
        H = H_TABLE[fuel][1]; f0 = 50.0; w0 = 2 * math.pi * f0
        tcr = math.sqrt(4 * H * (dcr - d0) / (w0 * 1.0))
        dwcrit = f0 * 1.0 * tcr / (2 * H)
        for tcl in (0.08, 0.10, 0.15, 0.25):
            dw = f0 * 1.0 * tcl / (2 * H)
            hyp = tcl <= tcr; concl = dw <= dwcrit + 1e-15
            bad += hyp and not concl
            rows.append(dict(fuel=fuel, H=H, t_clear=tcl, t_crit=round(tcr, 4), dw_hz=round(dw, 4),
                             dw_crit_hz=round(dwcrit, 4), hypothesis=hyp, conclusion=concl))
    return dict(status="PASS" if bad == 0 else "FAIL", critical_angle_deg=round(math.degrees(dcr), 3),
                implication_violations=bad, cases=rows)


def read_matpower(path):
    txt = path.read_text()
    def block(name):
        m = re.search(r"mpc\.%s\s*=\s*\[(.*?)\];" % name, txt, re.S)
        return [l.split(";")[0].split() for l in m.group(1).strip().splitlines() if l.strip() and not l.strip().startswith("%")]
    bus = block("bus"); gen = block("gen"); br = block("branch")
    return bus, gen, br


def dc_model(path, exact):
    bus, gen, br = read_matpower(path)
    num = (lambda s: Fr(s)) if exact else float
    ids = [int(b[0]) for b in bus]; ix = {b: i for i, b in enumerate(ids)}; n = len(ids)
    slack = next(ix[int(b[0])] for b in bus if int(b[1]) == 3)
    P = [num(0)] * n
    for b in bus:
        P[ix[int(b[0])]] -= num(b[2]) / 100
    for g in gen:
        if int(g[7]) > 0:
            P[ix[int(g[0])]] += num(g[1]) / 100
    lines = []
    for b in br:
        if int(b[10]) == 0:
            continue
        tap = num(b[8]) if num(b[8]) != 0 else num(1)
        lines.append((ix[int(b[0])], ix[int(b[1])], 1 / (num(b[3]) * tap)))
    return n, slack, P, lines


def solve(n, slack, P, lines, exact, skip=None):
    keep = [i for i in range(n) if i != slack]
    if exact:
        Bm = sp.zeros(n, n)
    else:
        Bm = np.zeros((n, n))
    for k, (i, j, b) in enumerate(lines):
        if k == skip:
            continue
        Bm[i, i] += b; Bm[j, j] += b; Bm[i, j] -= b; Bm[j, i] -= b
    if exact:
        Br = Bm.extract(keep, keep)
        if Br.det() == 0:
            return None
        th = Br.LUsolve(sp.Matrix([sp.Rational(P[i].numerator, P[i].denominator) for i in keep]))
        theta = [sp.Integer(0)] * n
        for a, i in enumerate(keep):
            theta[i] = th[a]
    else:
        Br = Bm[np.ix_(keep, keep)]
        if abs(np.linalg.det(Br)) < 1e-9 or np.linalg.matrix_rank(Br) < len(keep):
            return None
        theta = np.zeros(n); theta[keep] = np.linalg.solve(Br, np.array([P[i] for i in keep]))
    return [(theta[i] - theta[j]) * b if k != skip else 0 for k, (i, j, b) in enumerate(lines)]


def check_b6(path, exact):
    n, slack, P, lines = dc_model(path, exact)
    if exact:
        lines = [(i, j, sp.Rational(b.numerator, b.denominator)) for i, j, b in lines]
    F = solve(n, slack, P, lines, exact)
    stats = dict(pairs=0, hyp=0, hyp_fail=0, bridges=0, lodf_identity_err=0.0, v6=0, v6p=0, conclusion_fails_without_hyp=0, max_abs_lodf=0.0)
    for k in range(len(lines)):
        Fk = solve(n, slack, P, lines, exact, skip=k)
        if Fk is None:
            stats["bridges"] += 1
            continue
        i, j, b = lines[k]
        # PTDF of a unit transfer i->j on every line (base topology)
        e = [0] * n; e[i] = 1; e[j] = -1
        if exact:
            e = [sp.Integer(x) for x in e]
        ptdf = solve(n, slack, e, lines, exact)
        Dk = 1 - ptdf[k]
        for l in range(len(lines)):
            if l == k:
                continue
            stats["pairs"] += 1
            Ll = ptdf[l]
            lodf = Ll / Dk
            stats["max_abs_lodf"] = max(stats["max_abs_lodf"], float(abs(lodf)))
            ident = Fk[l] - (F[l] + lodf * F[k])
            stats["lodf_identity_err"] = max(stats["lodf_identity_err"], float(abs(ident)))
            hyp = Dk > 0 and abs(Ll) <= Dk
            # 6': M = |Fpre| + |Fout|;  6: orient Fout >= 0 (flip line k), M = Fpre + Fout
            M6p = abs(F[l]) + abs(F[k])
            sgn = 1 if F[k] >= 0 else -1
            a6, b6, L6 = F[l], sgn * F[k], sgn * Ll
            post6 = a6 + (L6 / Dk) * b6
            if hyp:
                stats["hyp"] += 1
                stats["v6p"] += bool(abs(Fk[l]) > M6p + (0 if exact else 1e-12))
                stats["v6"] += bool(post6 > a6 + b6 + (0 if exact else 1e-12))
            else:
                stats["hyp_fail"] += 1
                stats["conclusion_fails_without_hyp"] += bool(abs(Fk[l]) > M6p + (0 if exact else 1e-12))
    stats["lodf_identity_err"] = float(stats["lodf_identity_err"])
    tol_ok = stats["lodf_identity_err"] == 0 if exact else stats["lodf_identity_err"] < 1e-9
    stats["status"] = "PASS" if (stats["v6"] == 0 and stats["v6p"] == 0 and tol_ok) else "FAIL"
    stats["mode"] = "exact rational DC power flow" if exact else "float64 DC power flow"
    return stats


def check_b7(aggs):
    Hm, Hs, Hv, f0, dP, R, fd = sp.symbols("Hmin Hs Hv f0 dP R fdot", positive=True)
    sym_ok = sp.simplify(f0 * dP / (2 * (Hs + Hv)) - f0 * dP / (2 * Hm) - (f0 * dP * (Hm - Hs - Hv)) / (2 * Hm * (Hs + Hv))) == 0
    rows = []; bad = 0
    for r in aggs:
        if r["E_disp_mws"] <= 0:
            continue
        f0q = Fr(r["f0"]); dp = Fr(r["dPmax_mw"]).limit_denominator(10**6)
        Emin = f0q * dp / (2 * Fr(RMAX_HZ_S))
        Es = Fr(r["E_disp_mws"]).limit_denominator(10**6)
        need_virt = max(Fr(0), Emin - Es)
        Ev = Fr(H_VIRT) * Fr(r["ibr_avg_mw"]).limit_denominator(10**6)  # all IBR grid-forming
        Heff = Es + Ev
        fdot = f0q * dp / (2 * Heff)
        hyp = Heff >= Emin
        bad += hyp and fdot > Fr(RMAX_HZ_S)
        rows.append(dict(code=r["code"], E_sync_mws=float(Es), E_min_mws=float(Emin), E_virt_full_gfm_mws=float(Ev),
                         sync_alone_meets=bool(Es >= Emin), with_gfm_meets=bool(hyp),
                         gfm_virtual_mws_needed=float(need_virt), rocof_hz_s=float(fdot)))
    return dict(status="PASS" if sym_ok and bad == 0 else "FAIL", symbolic_ok=bool(sym_ok), areas=len(rows),
                areas_sync_alone_meet=sum(r["sync_alone_meets"] for r in rows),
                areas_with_gfm_meet=sum(r["with_gfm_meets"] for r in rows), implication_violations=bad), rows


def spin_ops(j):
    m = np.arange(j, -j - 1, -1); d = len(m)
    Jz = np.diag(m); Jp = np.zeros((d, d))
    for k in range(1, d):
        Jp[k - 1, k] = math.sqrt(j * (j + 1) - m[k] * (m[k] + 1))
    Jx = (Jp + Jp.T) / 2; Jy = (Jp - Jp.T) / 2j
    return Jx, Jy, Jz


def check_b8():
    Jx, Jy, Jz = spin_ops(2); I = np.eye(5)
    def tot(A):
        return np.kron(np.kron(A, I), I) + np.kron(np.kron(I, A), I) + np.kron(np.kron(I, I), A)
    C = sum(tot(A) @ tot(A) for A in (Jx, Jy, Jz)).real
    Id = np.eye(125); K = (C - 6 * Id) @ (C - 30 * Id); K2 = K @ K
    w, U = np.linalg.eigh(K2)
    kerdim = int(np.sum(np.abs(w) < 1e-6))
    levels = sorted({int(round(x)) for x in w if abs(x) > 1e-6})
    q_exact = max(abs(1 - Fr(l, 99144)) for l in levels)
    G = Id - K2 / 99144
    P = U[:, np.abs(w) < 1e-6] @ U[:, np.abs(w) < 1e-6].T
    rho = np.random.default_rng(47).standard_normal(125); ratios = []
    e = np.linalg.norm(rho - P @ rho)
    for _ in range(60):
        rho = G @ rho; e1 = np.linalg.norm(rho - P @ rho); ratios.append(e1 / e); e = e1
    strict = all(r < 1 for r in ratios)
    geo = max(ratios) <= float(q_exact) + 1e-12
    ok = kerdim == 47 and q_exact == Fr(15, 17) and strict and geo and q_exact != Fr(47, 125)
    return dict(status="PASS" if ok else "FAIL", dim_E47=kerdim, sigma_K2_nonzero=levels, epsilon="1/99144",
                q_exact=str(q_exact), q_ne_omega_c=q_exact != Fr(47, 125), omega_c="47/125",
                max_step_ratio=max(ratios), last_step_ratio=ratios[-1], strict_decrease_all_steps=strict)


def formal_hook():
    fdir = ROOT / "formal"
    files = sorted(p for p in fdir.glob("*") if p.is_file()) if fdir.exists() else []
    out = dict(present=any(p.suffix in (".lean", ".v") for p in files), files={p.name: sha(p) for p in files})
    sums = fdir / "SHA256SUMS"
    if sums.exists():
        chk = {}
        for line in sums.read_text().splitlines():
            if line.strip():
                h, n = line.split(None, 1); chk[n.strip()] = (fdir / n.strip()).exists() and sha(fdir / n.strip()) == h
        out["sha256sums_ok"] = all(chk.values())
    bridge_sums = fdir / "BRIDGE_SHA256SUMS"
    if bridge_sums.exists():
        entries = [line.split(None, 1) for line in bridge_sums.read_text().splitlines() if line.strip()]
        out["bridge_sha256sums_ok"] = all((fdir / name.strip()).exists() and sha(fdir / name.strip()) == h for h, name in entries)
    return out


def load_events():
    p = ROOT / "frequency" / "events.json"
    if not p.exists():
        return [], None, {}
    d = json.loads(p.read_text())
    ev = d.get("events", d) if isinstance(d, dict) else d
    fdir = ROOT / "frequency"
    files = sorted(str(x.relative_to(ROOT)) for x in fdir.rglob("*") if x.is_file() and "data" not in x.relative_to(fdir).parts)
    meta = dict(files={f: sha(ROOT / f) for f in files}, dataset=d.get("dataset", {}).get("name"),
                licence=d.get("dataset", {}).get("license"),
                attribution="Supported by National Energy SO Open Data",
                raw_data="frequency/data/ (NESO monthly 1 s CSVs, ~270 MB) not committed; see frequency/README.md")
    return (ev if isinstance(ev, list) else []), sha(p), meta


def main():
    t0 = time.time()
    aggs, gsum = gppd_aggregates()
    events, ev_sha, freq_meta = load_events()
    b1, rocof_table = check_b1(aggs, events)
    b2, b2_rows = check_b2(aggs)
    b3 = check_b3(aggs)
    b4 = check_b4()
    b5 = check_b5()
    b6 = check_b6(DATA / "case14.m", exact=True)
    b6_118 = check_b6(DATA / "case118.m", exact=False)
    b7, b7_rows = check_b7(aggs)
    b8 = check_b8()
    b9 = runpy.run_path(str(ROOT / 'formal' / 'validate_nonlinear_bridge.py'))['run']()
    bounds = {"1_rocof": b1, "2_steady_state": b2, "3_kinetic_energy": b3, "4_lyapunov": b4,
              "5_clearing_time": b5, "6_6prime_n_minus_1_case14": b6, "6_6prime_n_minus_1_case118": b6_118,
              "7_heff_rmax": b7, "8_8prime_contraction_e47": b8, "9_nonlinear_casimir_bridge": b9}
    gb = next(r for r in aggs if r["code"] == "GBR")
    res = dict(
        instrument="E47 grid stability instrument", generated=time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        status="PASS" if all(v["status"] == "PASS" for v in bounds.values()) else "FAIL",
        summary={k: v["status"] for k, v in bounds.items()}, bounds=bounds,
        gppd=gsum,
        gbr_consistency=dict(
            reference_inertia_mvas=219632, reference="National Grid ESO, LFDD 09/08/2019 incident report, appendices Q42 (inertia immediately prior to the trip, 16:52 BST)",
            reference_url="https://www.ofgem.gov.uk/sites/default/files/docs/eso_technical_report_-_appendices_-_final.pdf",
            gppd_bracket_mws=[gb["E_disp_mws"], gb["E_inst_mws"]],
            inside_bracket=gb["E_disp_mws"] <= 219632 <= gb["E_inst_mws"],
            note="consistency check of the inertia model, not a proof; ESO figure is itself a model estimate incl. demand-side inertia"),
        gbr_example={k: gb[k] for k in ("E_disp_mws", "E_inst_mws", "E_low_mws", "E_high_mws", "dPmax_mw", "dPmax_plant", "ibr_share_energy")},
        provenance=dict(
            gppd=dict(file="data/gppd_github.csv", sha256=sha(DATA / "gppd_github.csv"), version="1.3.0",
                      url="https://raw.githubusercontent.com/wri/global-power-plant-database/master/output_database/global_power_plant_database.csv",
                      mirror="https://wri-dataportal-prod.s3.amazonaws.com/manual/global_power_plant_database_v_1_3.zip (identical CSV)",
                      earth_engine_id="WRI/GPPD/power_plants", earth_engine_version="1.1.0", licence="CC-BY-4.0",
                      citation="Global Energy Observatory, Google, KTH, University of Groningen, WRI (2018/2021). Global Power Plant Database."),
            matpower={p: dict(sha256=sha(DATA / p), url=f"https://raw.githubusercontent.com/MATPOWER/matpower/master/data/{p}", licence="BSD-3-Clause") for p in ("case14.m", "case118.m")},
            frequency_events=dict(present=bool(events), sha256=ev_sha, path="frequency/events.json", **freq_meta),
            earth_engine_catalog_other_relevant=["BNU/FGS/CCNL/v1 (night lights, demand proxy)", "ECMWF/ERA5/HOURLY (wind/solar resource)", "EDF/OGIM/current (oil and gas infrastructure)"]),
        formal=formal_hook(), assumptions=ASSUMPTIONS,
        environment=dict(python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__, sympy=sp.__version__,
                         validator_sha256=sha(Path(__file__)), runtime_s=None))
    res["environment"]["runtime_s"] = round(time.time() - t0, 2)
    (ROOT / "results.json").write_text(json.dumps(res, indent=2, default=str) + "\n")
    (ROOT / "aggregates.json").write_text(json.dumps(dict(
        source="WRI GPPD v1.3.0 (EE WRI/GPPD/power_plants)", assumptions=ASSUMPTIONS, areas=aggs,
        steady_state=b2_rows, heff=b7_rows, rocof=rocof_table), indent=1) + "\n")
    print(json.dumps(res["summary"], indent=1)); print("overall", res["status"])
    return 0 if res["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
