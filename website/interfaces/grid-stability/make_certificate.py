#!/usr/bin/env python3
"""Write sample_machine_certificates_row.json from results.json (not inserted anywhere)."""
import json, hashlib
from pathlib import Path
R = Path(__file__).resolve().parent
res = json.loads((R / "results.json").read_text()); b = res["bounds"]
row = {
  "certificate_code": "MC-GRID-STABILITY-20261207-001",
  "title": "Grid stability instrument: frequency-stability bounds 1-8' applied to WRI GPPD v1.3.0 and MATPOWER case14/case118",
  "commit_sha": None,
  "environment": {**res["environment"], "method": "validate_grid.py: exact Fraction/sympy checks + float64 DC power flow",
                  "source": "E47-Kartekeya website/interfaces/grid-stability/",
                  "data": {"gppd_sha256": res["provenance"]["gppd"]["sha256"], "earth_engine_id": "WRI/GPPD/power_plants",
                           "matpower": {k: v["sha256"] for k, v in res["provenance"]["matpower"].items()}},
                  "results_sha256": hashlib.sha256((R / "results.json").read_bytes()).hexdigest()},
  "residuals": {"rocof_exact_violations": b["1_rocof"]["exact"]["exact_violations"],
                "steady_state_implication_violations": b["2_steady_state"]["implication_violations"],
                "kinetic_violations": b["3_kinetic_energy"]["violations"],
                "clearing_implication_violations": b["5_clearing_time"]["implication_violations"],
                "lodf_identity_err_case14": b["6_6prime_n_minus_1_case14"]["lodf_identity_err"],
                "lodf_identity_err_case118": b["6_6prime_n_minus_1_case118"]["lodf_identity_err"],
                "n1_violations_case14": b["6_6prime_n_minus_1_case14"]["v6p"] + b["6_6prime_n_minus_1_case14"]["v6"],
                "n1_violations_case118": b["6_6prime_n_minus_1_case118"]["v6p"] + b["6_6prime_n_minus_1_case118"]["v6"],
                "heff_implication_violations": b["7_heff_rmax"]["implication_violations"],
                "e47_max_step_ratio_minus_q": b["8_8prime_contraction_e47"]["max_step_ratio"] - 15/17},
  "result": {"status": res["status"], "per_bound": res["summary"],
             "key_numbers": {"gbr_kinetic_energy_mws_bracket": res["gbr_consistency"]["gppd_bracket_mws"],
                             "gbr_eso_reference_mvas": 219632, "gbr_inside_bracket": res["gbr_consistency"]["inside_bracket"],
                             "nadir_caveat": b["2_steady_state"]["nadir_caveat"],
                             "case118_pairs_hypothesis_fails": b["6_6prime_n_minus_1_case118"]["hyp_fail"],
                             "areas_meeting_rmax_sync_alone": b["7_heff_rmax"]["areas_sync_alone_meet"],
                             "areas": b["7_heff_rmax"]["areas"], "e47_q": "15/17", "omega_c": "47/125"},
             "measured_frequency_events": b["1_rocof"]["measured_events"],
             "formal": res["formal"],
             "scope": "bounds under stated hypotheses with labelled modelling assumptions; not a grid security study"},
  "valid": res["status"] == "PASS",
  "evidence_class": "E1",
  "access_scope": "workspace",
}
(R / "sample_machine_certificates_row.json").write_text(json.dumps(row, indent=2) + "\n")
print(row["certificate_code"], row["valid"])

# SHA256SUMS over every deliverable (rewritten last so it covers the certificate too)
files = ["validate_grid.py", "build_html.py", "make_certificate.py", "fetch_data.sh", "results.json",
         "aggregates.json", "index.html", "README.md", "sample_machine_certificates_row.json"]
files += sorted(f"formal/{p.name}" for p in (R / "formal").glob("*") if p.suffix in (".lean", ".v", ".log", ".txt"))
files += sorted(f"frequency/{p.name}" for p in (R / "frequency").glob("*") if p.is_file())
(R / "SHA256SUMS").write_text("".join(f"{hashlib.sha256((R / f).read_bytes()).hexdigest()}  {f}\n" for f in files))
