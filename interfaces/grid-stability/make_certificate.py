#!/usr/bin/env python3
"""Write sample certificate rows from results.json (nothing is inserted anywhere).

  sample_machine_certificates_row.json      -001 (as merged in PR #205; written only if missing)
  sample_machine_certificates_row-002.json  -002 follow-up: adds measured NESO GB events and formal/ hashes
and rewrites SHA256SUMS over every deliverable (excluding raw bulk data in data/ and frequency/data/).
"""
import json, hashlib, sys
from pathlib import Path
R = Path(__file__).resolve().parent


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


res = json.loads((R / "results.json").read_text()); b = res["bounds"]
b1 = b["1_rocof"]; fe = res["provenance"].get("frequency_events", {})
commit = sys.argv[1] if len(sys.argv) > 1 else None
env = {**res["environment"], "method": "validate_grid.py: exact Fraction/sympy checks + float64 DC power flow; measured RoCoF from frequency/events.json",
       "source": "E47-Kartekeya website/interfaces/grid-stability/",
       "data": {"gppd_sha256": res["provenance"]["gppd"]["sha256"], "earth_engine_id": "WRI/GPPD/power_plants",
                "matpower": {k: v["sha256"] for k, v in res["provenance"]["matpower"].items()},
                "neso_events_sha256": fe.get("sha256"),
                "neso_attribution": "Supported by National Energy SO Open Data"},
       "results_sha256": sha(R / "results.json")}
residuals = {"rocof_exact_violations": b1["exact"]["exact_violations"],
             "steady_state_implication_violations": b["2_steady_state"]["implication_violations"],
             "kinetic_violations": b["3_kinetic_energy"]["violations"],
             "clearing_implication_violations": b["5_clearing_time"]["implication_violations"],
             "lodf_identity_err_case14": b["6_6prime_n_minus_1_case14"]["lodf_identity_err"],
             "lodf_identity_err_case118": b["6_6prime_n_minus_1_case118"]["lodf_identity_err"],
             "n1_violations_case14": b["6_6prime_n_minus_1_case14"]["v6p"] + b["6_6prime_n_minus_1_case14"]["v6"],
             "n1_violations_case118": b["6_6prime_n_minus_1_case118"]["v6p"] + b["6_6prime_n_minus_1_case118"]["v6"],
             "heff_implication_violations": b["7_heff_rmax"]["implication_violations"],
             "e47_max_step_ratio_minus_q": b["8_8prime_contraction_e47"]["max_step_ratio"] - 15/17}
base = {"commit_sha": commit, "environment": env, "residuals": residuals, "evidence_class": "E1", "access_scope": "workspace"}

if not (R / "sample_machine_certificates_row.json").exists():
    raise SystemExit("expected existing -001 row")

ms = b1.get("measured_summary", {})
ev_rows = [dict(event=e["event"], fit_hz_s=e["measured_rocof_2s_fit_hz_s"], steepest_1s_hz_s=e["measured_rocof_steepest_1s_hz_s"],
                envelope_bound_hz_s=e["gppd_envelope"]["bound_hz_s"], envelope_inside=e["gppd_envelope"]["inside_all"],
                implied_loss_mw=e["gppd_envelope"]["implied_min_loss_mw"],
                delta_f_inf_settled=e["delta_f_inf_settled"], scheduled_flag=e["scheduled_flag"],
                **({"reported_eso": e["reported_eso"]["cases"]} if "reported_eso" in e else {}))
           for e in b1.get("measured_events", [])]
row2 = {
  "certificate_code": "MC-GRID-STABILITY-20261207-002",
  "title": "Grid stability instrument follow-up: measured NESO GB frequency events (Jul-Sep 2019) vs RoCoF bound 1, and Lean/Coq formal layer",
  **base,
  "result": {
    "status": res["status"], "per_bound": res["summary"],
    "follows": "MC-GRID-STABILITY-20261207-001",
    "measured_rocof": {"summary": ms, "events": ev_rows},
    "formal": {**res.get("formal", {}),
               "toolchains": "Lean 4.36.0 core (import Init, Rat); Coq 8.20.1 stdlib (Reals). Recompiled locally: both exit 0, no sorry/admit.",
               "gaps": ["4 Lyapunov limit: existence only in Coq; Lean has an algebraic surrogate (Rat not complete)",
                        "operator-level lim Gamma^n = P47 not formalized (residual limit for each rho0 is)"]},
    "scope": "measured RoCoF values are 1 s averages; 'inside the bound' is consistency, not proof. Losses for events other than 9 Aug are not published; the envelope uses GPPD inputs.",
  },
  "valid": res["status"] == "PASS",
}
(R / "sample_machine_certificates_row-002.json").write_text(json.dumps(row2, indent=2) + "\n")
print(row2["certificate_code"], row2["valid"])

files = ["validate_grid.py", "build_html.py", "make_certificate.py", "fetch_data.sh", "results.json",
         "aggregates.json", "index.html", "README.md", "sample_machine_certificates_row.json",
         "sample_machine_certificates_row-002.json"]
files += sorted(f"formal/{p.name}" for p in (R / "formal").glob("*") if p.is_file())
files += sorted(str(p.relative_to(R)) for p in (R / "frequency").rglob("*")
                if p.is_file() and "data" not in p.relative_to(R / "frequency").parts)
if (R / "og-image.png").exists():
    files.append("og-image.png")  # link-share (Open Graph) image
(R / "SHA256SUMS").write_text("".join(f"{sha(R / f)}  {f}\n" for f in files))
