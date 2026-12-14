#!/usr/bin/env python3
"""Build the self-contained interface index.html from aggregates.json + results.json."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent
agg = json.loads((ROOT / "aggregates.json").read_text(encoding="utf-8"))
res = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
keep = ("code", "name", "f0", "cap_mw", "sync_avg_mw", "ibr_avg_mw", "E_disp_mws", "E_inst_mws", "E_low_mws", "E_high_mws", "dPmax_mw", "dPmax_plant", "dPmax_fuel", "ibr_share_energy", "flag")
areas = [{k: r[k] for k in keep if k in r} for r in agg["areas"] if r["E_disp_mws"] > 0]
b = res["bounds"]
summary = dict(status=res["status"], per=res["summary"], gbr=res["gbr_consistency"],
               n1_14={k: b["6_6prime_n_minus_1_case14"][k] for k in ("pairs", "hyp", "hyp_fail", "bridges", "v6", "v6p", "max_abs_lodf", "mode")},
               n1_118={k: b["6_6prime_n_minus_1_case118"][k] for k in ("pairs", "hyp", "hyp_fail", "bridges", "v6", "v6p", "max_abs_lodf", "conclusion_fails_without_hyp", "mode")},
               e47={k: b["8_8prime_contraction_e47"][k] for k in ("dim_E47", "q_exact", "omega_c", "max_step_ratio")},
               measured=b["1_rocof"].get("measured_summary", {}), events=b["1_rocof"]["measured_events"], formal=res.get("formal", {}), freq=res["provenance"].get("frequency_events", {}), nadir=b["2_steady_state"]["nadir_caveat"],
               validator_sha256=res["environment"]["validator_sha256"], generated=res["generated"],
               gppd_sha256=res["provenance"]["gppd"]["sha256"])
H = {k: v for k, v in res["assumptions"]["H_per_fuel_s"].items() if v["central"] > 0}
# Match the published payload: integral floats use integer JSON notation.
# Preserve key order, nonintegral values and literal Unicode.
def compact_numbers(value):
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, dict):
        return {k: compact_numbers(v) for k, v in value.items()}
    if isinstance(value, list):
        return [compact_numbers(v) for v in value]
    return value

payload = compact_numbers(dict(areas=areas, summary=summary, H=H))
data = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))

TITLE = "Grid stability instrument · RoCoF, Δf∞, Eₖᵢₙ, N−1, Hₑff"
DESC = "Frequency-stability bounds applied to the WRI Global Power Plant Database: inertia per country, RoCoF limit, steady-state deviation, kinetic energy, inverter share, N−1 LODF."
html = r"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>__TITLE__</title>
<!-- AIMS local share metadata -->
<link rel="icon" type="image/svg+xml" href="../../assets/share/favicon.svg">

<meta name="description" content="__DESC__">
<meta property="og:type" content="website"><meta property="og:site_name" content="The Mathematical City"><meta property="og:title" content="__TITLE__"><meta property="og:description" content="__DESC__"><meta property="og:url" content="https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/grid-stability/"><meta property="og:image" content="https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/grid-stability/og-image.png"><meta property="og:image:type" content="image/png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Share card for the Grid Stability Instrument: E47, 9 certified power-grid stability bounds, 9 / 9 validator checks PASS, GB RoCoF envelope 0.44 Hz/s at its upper end, critical clearing time 216 ms, 16 / 16 measured NESO GB events inside the GPPD-based GB envelope, and a model frequency trace for Great Britain."><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="__TITLE__"><meta name="twitter:description" content="__DESC__"><meta name="twitter:image" content="https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/grid-stability/og-image.png"><meta name="twitter:image:alt" content="Share card for the Grid Stability Instrument: E47, 9 certified power-grid stability bounds, 9 / 9 validator checks PASS, GB RoCoF envelope 0.44 Hz/s at its upper end, critical clearing time 216 ms, 16 / 16 measured NESO GB events inside the GPPD-based GB envelope, and a model frequency trace for Great Britain.">
<style>
html{color-scheme:light dark}body{max-width:60rem;margin:auto;padding:1rem;font:1.08rem/1.6 Georgia,serif}
h1{font-size:clamp(1.4rem,4vw,2.2rem);margin-bottom:.2rem}h2{font-size:1.2rem;margin:.2rem 0}
section{border-top:1px solid #8888;padding:.9rem 0;overflow-wrap:break-word}a{color:inherit}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(17rem,1fr));gap:.4rem 1.4rem}
label{display:block;font-size:.95rem}input[type=range]{width:100%}select{font:inherit;max-width:100%}
.out{font-variant-numeric:tabular-nums}.pass{color:#2a8a3a}.fail{color:#c0392b}.muted{opacity:.7;font-size:.9rem}
table{border-collapse:collapse;font-size:.92rem;width:100%}td,th{border-bottom:1px solid #8884;padding:.15rem .4rem;text-align:left;vertical-align:top}
canvas{display:block;width:100%;height:220px;border:1px solid #8886}code{font-size:.9em}
#mtab td,#mtab th{white-space:nowrap}
</style>

<link rel="stylesheet" href="../../spectral-folio.css">
<main data-evidence-class="E1">
<h1>Grid stability instrument</h1>
<p class="muted"><a href="observatory.html"><b>Open Observed Dynamics</b> — measured replay, live ERCOT telemetry, parameter fitting, Radar exchange and E₄₇ research</a></p>
<div class="muted">2H·ḟ = f₀·ΔP · −K·Δf∞ = ΔPₗₒₛₛ · Eₖᵢₙ = ½Mω² · Vₖ₊₁ ≤ Vₖ · 2H·Δω = f₀·Pₐ꜀꜀·t · F_post = F_pre + (L/D)F_out · Hₑff = Hₛᵧₙ꜀ + Hᵥᵢᵣₜ · βeₖ₊₁ ≤ αeₖ</div>

<section id="area"><h2>Area</h2>
<div class="grid">
<label>Country or synchronous area <select id="country"></select></label>
<label>Inertia estimate <select id="emode"><option value="disp">dispatch-weighted (lower)</option><option value="inst">installed (upper)</option><option value="low">low H × dispatch</option><option value="high">high H × installed</option></select></label>
</div>
<div id="areainfo" class="muted"></div>
</section>

<section id="controls"><h2>Parameters</h2>
<div class="grid">
<label>Synchronous kinetic energy H·S <span class="out" id="Ev"></span><input id="E" type="range" min="1" max="6000" step="1"></label>
<label>Lost infeed ΔPₘₐₓ <span class="out" id="dPv"></span><input id="dP" type="range" min="10" max="25000" step="10"></label>
<label>Nominal frequency f₀ <select id="f0"><option>50</option><option>60</option></select></label>
<label>Droop stiffness K <span class="out" id="Kv"></span><input id="K" type="range" min="10" max="400000" step="10"></label>
<label>Inverter share of energy <span class="out" id="sv"></span><input id="s" type="range" min="0" max="0.95" step="0.01"></label>
<label>Grid-forming share of inverters <span class="out" id="gv"></span><input id="g" type="range" min="0" max="1" step="0.05" value="0"></label>
<label>Virtual inertia Hᵥᵢᵣₜ <span class="out" id="hvv"></span><input id="hv" type="range" min="0" max="10" step="0.5" value="4"></label>
<label>RoCoF limit Rₘₐₓ <span class="out" id="Rv"></span><input id="R" type="range" min="0.1" max="3" step="0.05" value="1"></label>
<label>Steady-state limit Δf_crit <span class="out" id="dcv"></span><input id="dc" type="range" min="0.1" max="2" step="0.05" value="0.5"></label>
<label>Fault clearing time <span class="out" id="tcv"></span><input id="tc" type="range" min="0.02" max="0.4" step="0.01" value="0.1"></label>
</div></section>

<section id="bounds"><h2>Bounds on this area</h2><table id="btab"></table>
<canvas id="plot" width="900" height="220" aria-label="frequency deviation after the loss"></canvas>
<div class="muted">Trace: aggregate swing + first-order governor (T_g = 8 s). Δf∞ is the dashed line, −Δf_crit the red line. The nadir can cross the limit while Δf∞ does not: ② bounds the steady state, not the nadir.</div>
</section>


<section id="measured"><h2>Measured grid-frequency events (Great Britain, NESO, Jul–Sep 2019)</h2>
<div id="msum"></div>
<div style="overflow-x:auto"><table id="mtab"></table></div>
<div id="mrep"></div>
<div class="muted">Frequency data: NESO Data Portal, System Frequency, 1 s resolution, NESO Open Data Licence v1.0. <b>Supported by National Energy SO Open Data.</b> No NESO endorsement is implied. Events extracted by CERN Spectral (<a href="frequency/events.json">frequency/events.json</a>, <a href="frequency/README.md">README</a>, <a href="frequency/plots/events_overview.png">plot</a>).</div>
</section>

<section id="formal"><h2>Formal proofs (Lean 4.36 core, Coq 8.20)</h2><div id="fsum"></div>
<p class="muted"><a href="formal/cohomology/"><b>Weyl characters &amp; Casimir cohomology</b></a> · exact cochain homotopy, symmetry-preserving nonlinear invariants and representation deformation directions.</p>
<p class="muted"><a href="formal/su3/"><b>Principal SU(3) → SU(2) → E₄₇</b></a> · 8 = 3 ⊕ 5 → 125 = 47 ⊕ 78; exact matrix reconstruction and dual-prover source. No full SU(3) invariance or physical gauge equivalence is asserted.</p>
<p class="muted"><a href="formal/cg/"><b>Angular momentum reconstruction &amp; formal proof index</b></a> · exact CG matrices, kernel basis, five-stage projector, public Lean/Coq source catalog.</p>
<p class="muted"><a href="formal/README_concrete.md"><b>Concrete E₄₇ bridge</b> — exact Casimir blocks, rank-47 spectral certificate and uniform contraction</a> · <a href="formal/concrete-python-receipt.json">Python and quantum simulation receipt</a> · <a href="https://github.com/nicholaskouns-create/E47-Kartekeya/actions/workflows/grid-concrete-e47.yml">compiler runs</a></p></section>

<section id="nonlinear-bridge"><h2>⑨ Nonlinear Casimir–Lagrangian bridge</h2><p>Vₖ₊₁ ≤ (225/289)Vₖ; eₙ ≤ (15/17)ⁿe₀ under a dissipative nonlinear lift. Physical ①–⑦ hypotheses and calibrated flow readout are required at every relevant step. Measured physical recovery: NOT ESTABLISHED.</p><p><a href="bridge.html"><b>Open nonlinear bridge laboratory</b></a> · <a href="formal/README_nonlinear.md">theorem map</a> · <a href="formal/nonlinear-python-receipt.json">executed witness</a> · <a href="formal/nonlinear-dual-receipt.json">compiler receipt</a></p></section>
<section id="validator"><h2>Validator</h2><div id="vsum"></div></section>

<section id="assume"><h2>Data and assumptions</h2>
<div>Measured frequency: NESO System Frequency (GB, 1 s), NESO Open Data Licence v1.0 — Supported by National Energy SO Open Data.</div>
<div>Plants: WRI Global Power Plant Database v1.3.0 (CC BY 4.0), the dataset Earth Engine hosts as <code>WRI/GPPD/power_plants</code> (EE copy v1.1.0). Network: MATPOWER case14 and case118.</div>
<div id="htab"></div>
<ul class="muted">
<li>Plant MW rating used as MVA (pf = 1). Online kinetic energy lies between H × average output and H × installed capacity; average output from GPPD generation (2019, 2018, 2017, else WRI 2017 estimate).</li>
<li>Wind, solar, storage and tidal carry no synchronous inertia. Raising the inverter share scales synchronous energy down by (1−s)/(1−s₀).</li>
<li>ΔPₘₐₓ defaults to the area's largest single plant (plant, not unit: conservative). Countries in a larger synchronous area are shown alone unless you pick the area aggregate.</li>
<li>K defaults to dispatched synchronous MW / (0.05 · f₀), i.e. 5 % droop everywhere (optimistic). Δf_crit defaults to 1 % of f₀. Rₘₐₓ 1 Hz/s.</li>
<li>Clearing: single machine, Pₘ = 1 pu, Pₘₐₓ = 2 pu, bolted fault; Δω_crit from the equal-area critical angle.</li>
<li>These are bounds under stated hypotheses, not a grid study. Hypotheses that fail are shown, not hidden.</li>
</ul>
<div class="muted"><a href="results.json">results.json</a> · <a href="aggregates.json">aggregates.json</a> · <a href="validate_grid.py">validate_grid.py</a> · <a href="SHA256SUMS">SHA256SUMS</a> · <a href="../e47-certification/">certification</a> · <a href="../instruments/">instruments</a></div>
</section>
</main>
<script id="data" type="application/json">__DATA__</script>
<script>
const D=JSON.parse(document.getElementById('data').textContent);
const $=id=>document.getElementById(id);
const fmt=(x,d=3)=>Number.isFinite(x)?(Math.abs(x)>=1e4?x.toExponential(2):x.toFixed(d)):'—';
const sel=$('country');
D.areas.forEach((a,i)=>{const o=document.createElement('option');o.value=i;o.textContent=a.code+' · '+a.name;sel.appendChild(o)});
let A=D.areas[0];
function pickArea(){
  A=D.areas[+sel.value];const m=$('emode').value;
  const E={disp:A.E_disp_mws,inst:A.E_inst_mws,low:A.E_low_mws,high:A.E_high_mws}[m];
  $('E').value=Math.min(6000,Math.max(1,E/1000));
  $('dP').value=Math.min(25000,A.dPmax_mw);$('f0').value=String(A.f0);
  $('K').value=Math.min(400000,A.sync_avg_mw/(0.05*A.f0));
  $('s').value=A.ibr_share_energy;$('dc').value=0.01*A.f0;
  $('areainfo').textContent=`${A.name}: ${Math.round(A.cap_mw).toLocaleString()} MW installed; largest plant ${A.dPmax_plant} (${A.dPmax_fuel}, ${A.dPmax_mw} MW); inverter share of energy ${(100*A.ibr_share_energy).toFixed(1)} %; kinetic energy ${fmt(A.E_disp_mws/1000,1)}–${fmt(A.E_inst_mws/1000,1)} GW·s (dispatch–installed).`+(A.flag?' Note: '+A.flag+'.':'');
  update();
}
function sim(E,f0,dP,K){const dt=0.01,Tg=8;let df=0,pg=0,nad=0,tr=[];for(let k=0;k<6000;k++){df+=dt*f0*(pg-dP)/(2*E);pg+=dt*(-K*df-pg)/Tg;if(df<nad)nad=df;if(k%20==0)tr.push(df)}return{df,nad,tr}}
function row(name,val,ok,hyp){return `<tr><td>${name}</td><td class="out">${val}</td><td class="${ok?'pass':'fail'}">${ok?'holds':'violated'}</td><td class="muted">${hyp}</td></tr>`}
function update(){
  const f0=+$('f0').value,dP=+$('dP').value,K=+$('K').value,s=+$('s').value,g=+$('g').value,hv=+$('hv').value,R=+$('R').value,dc=+$('dc').value,tc=+$('tc').value;
  const s0=A.ibr_share_energy,E0=+$('E').value*1000;
  const Es=E0*(1-s)/Math.max(1e-9,1-s0);
  const totMW=A.sync_avg_mw+A.ibr_avg_mw, Ev=hv*g*s*totMW;
  const Heff=Es+Ev;
  $('Ev').textContent=fmt(E0/1000,1)+' GW·s';$('dPv').textContent=dP+' MW';$('Kv').textContent=Math.round(K).toLocaleString()+' MW/Hz';
  $('sv').textContent=(100*s).toFixed(0)+' %';$('gv').textContent=(100*g).toFixed(0)+' %';$('hvv').textContent=hv+' s';
  $('Rv').textContent=R+' Hz/s';$('dcv').textContent=dc+' Hz';$('tcv').textContent=Math.round(tc*1000)+' ms';
  const rocof=f0*dP/(2*Heff), Emin=f0*dP/(2*R);
  const dfinf=-dP/K, sm=sim(Heff,f0,dP,K);
  const Ekin=Heff, EkinMax=Heff*Math.pow((f0+dc)/f0,2);
  const H=4.25,d0=Math.asin(.5),dm=Math.PI-d0,dcr=Math.acos(.5*(dm-d0)+Math.cos(dm)),tcr=Math.sqrt(4*H*(dcr-d0)/(2*Math.PI*f0)),dw=f0*tc/(2*H),dwc=f0*tcr/(2*H);
  $('btab').innerHTML='<tr><th>Bound</th><th>Value</th><th>Check</th><th>Hypothesis / formula</th></tr>'+
   row('① RoCoF |ḟ| ≤ f₀ΔPₘₐₓ/(2Hₑff)',fmt(rocof,3)+' Hz/s',rocof<=R,`vs Rₘₐₓ = ${R} Hz/s`)+
   row('② Δf∞ = −ΔP/K',fmt(dfinf,3)+' Hz',dfinf>-dc,`ΔP < K·Δf_crit ⇔ ${dP} < ${fmt(K*dc,0)}; nadir (model) ${fmt(sm.nad,3)} Hz ${sm.nad>-dc?'within':'beyond'} limit`)+
   row('③ Eₖᵢₙ ≤ ½Mωₘₐₓ²',fmt(Ekin/1000,1)+' GW·s',Ekin<=EkinMax,`≤ ${fmt(EkinMax/1000,1)} GW·s at f₀+Δf_crit`)+
   row('④ Vₖ₊₁ ≤ Vₖ (Euler step)','h ≤ 2M/D = '+fmt(2*2*H/1,1)+' s',true,'r_k ≤ Dω_k² ⇔ h ≤ 2M/D (exact; validator)')+
   row('⑤ t_clear ≤ t_crit ⇒ Δω ≤ Δω_crit',fmt(dw,3)+' Hz vs '+fmt(dwc,3),dw<=dwc,`t_crit = ${fmt(tcr*1000,0)} ms (H = 4.25 s, equal-area)`)+
   row('⑥/⑥′ N−1 LODF |F_post| ≤ |F_pre|+|F_out|',`case14 ${D.summary.n1_14.v6p} / case118 ${D.summary.n1_118.v6p} violations`,D.summary.n1_14.v6p+D.summary.n1_118.v6p==0,`|L| ≤ D failed on ${D.summary.n1_118.hyp_fail} of ${D.summary.n1_118.pairs} case118 pairs (max |LODF| ${fmt(D.summary.n1_118.max_abs_lodf,6)})`)+
   row('⑦ Hₑff = Hₛᵧₙ꜀ + Hᵥᵢᵣₜ ≥ Hₘᵢₙ ⇒ ḟ ≤ Rₘₐₓ',fmt(Heff/1000,1)+' GW·s',Heff>=Emin,`Hₘᵢₙ = f₀ΔP/(2Rₘₐₓ) = ${fmt(Emin/1000,1)} GW·s; virtual ${fmt(Ev/1000,1)} GW·s`)+
   row('⑧/⑧′ E₄₇ eₙ ≤ qⁿe₀',`q = ${D.summary.e47.q_exact}`,true,`dim E₄₇ = ${D.summary.e47.dim_E47}; q ≠ Ω꜀ = ${D.summary.e47.omega_c}`);
  draw(sm,dfinf,dc);
}
function draw(sm,dfinf,dc){
  const c=$('plot'),x=c.getContext('2d'),W=c.width,Hh=c.height;x.clearRect(0,0,W,Hh);
  const lo=Math.min(-dc*1.3,sm.nad*1.15,dfinf*1.2),hi=Math.max(0.05*Math.abs(lo),...sm.tr)*1.1;
  const Y=v=>(hi-v)/(hi-lo)*(Hh-20)+10, X=i=>i/(sm.tr.length-1)*(W-40)+30;
  const fg=getComputedStyle(document.body).color;x.strokeStyle=fg;x.fillStyle=fg;x.font='12px Georgia';
  x.globalAlpha=.4;x.beginPath();x.moveTo(30,Y(0));x.lineTo(W-10,Y(0));x.stroke();x.globalAlpha=1;
  x.strokeStyle='#c0392b';x.beginPath();x.moveTo(30,Y(-dc));x.lineTo(W-10,Y(-dc));x.stroke();
  x.strokeStyle=fg;x.setLineDash([5,4]);x.beginPath();x.moveTo(30,Y(dfinf));x.lineTo(W-10,Y(dfinf));x.stroke();x.setLineDash([]);
  x.strokeStyle='#2a6fb0';x.lineWidth=2;x.beginPath();sm.tr.forEach((v,i)=>i?x.lineTo(X(i),Y(v)):x.moveTo(X(i),Y(v)));x.stroke();x.lineWidth=1;
  x.fillText('Δf (Hz), 0–60 s',34,Hh-6);x.fillText(fmt(lo,2),2,Hh-12);
}
(function(){const S=D.summary;let h=`<div>Overall: <b class="${S.status=='PASS'?'pass':'fail'}">${S.status}</b> · generated ${S.generated}</div><table><tr><th>Bound</th><th>Result</th></tr>`;
 for(const[k,v]of Object.entries(S.per))h+=`<tr><td>${k}</td><td class="${v=='PASS'?'pass':'fail'}">${v}</td></tr>`;h+='</table>';
 h+=`<div class="muted">GB check: ESO's estimate of 219,632 MVA·s just before the 9 Aug 2019 trip lies ${S.gbr.inside_bracket?'inside':'outside'} this model's GB bracket ${fmt(S.gbr.gppd_bracket_mws[0]/1000,1)}–${fmt(S.gbr.gppd_bracket_mws[1]/1000,1)} GW·s.</div>`;
 h+=`<div class="muted">validator sha256 ${S.validator_sha256.slice(0,16)}… · GPPD sha256 ${S.gppd_sha256.slice(0,16)}…</div>`;$('vsum').innerHTML=h;
 let t='<table><tr><th>Fuel</th><th>H low</th><th>central</th><th>high</th><th>source</th></tr>';for(const[k,v]of Object.entries(D.H))t+=`<tr><td>${k}</td><td>${v.low}</td><td>${v.central}</td><td>${v.high}</td><td class="muted">${v.source}</td></tr>`;$('htab').innerHTML=t+'</table>';})();
sel.onchange=pickArea;$('emode').onchange=pickArea;document.querySelectorAll('input,#f0').forEach(e=>e.oninput=update);
const gb=D.areas.findIndex(a=>a.code=='GBR');sel.value=gb>=0?gb:0;pickArea();

(function(){const S=D.summary,M=S.measured||{};
 if(!S.events||!S.events.length){$('msum').textContent='No measured events attached.';return}
 const mark=(ok,txt)=>`<span class="${ok?'pass':'fail'}">${txt||(ok?'inside':'outside')}</span>`;
 $('msum').innerHTML=`<div>${S.events.length} events; ${M.envelope_inside_all} of ${S.events.length} have steepest-1 s |ḟ| inside the GPPD-based GB envelope (bounds ${S.events[0].gppd_envelope.bound_hz_s[0]}–${S.events[0].gppd_envelope.bound_hz_s[1]} Hz/s).</div><div class="muted">${M.caveat}</div><div class="muted">${M.envelope_note}</div>`;
 let h='<tr><th>Event (UTC)</th><th>|ḟ| 2 s fit</th><th>|ḟ| steepest 1 s</th><th>Envelope bound Hz/s</th><th>Envelope</th><th>Implied loss MW (bracket)</th><th>Δf∞</th><th>Flags</th></tr>';
 S.events.forEach(e=>{const g=e.gppd_envelope;const fl=[];if(!e.delta_f_inf_settled)fl.push('Δf∞ not settled');if(e.scheduled_flag)fl.push('scheduled? '+e.scheduled_flag);if(e.two_stage)fl.push('two-stage');
  h+=`<tr><td>${e.event}<br><span class="muted">${e.timestamp_utc}</span></td><td>${e.measured_rocof_2s_fit_hz_s.toFixed(4)}</td><td>${e.measured_rocof_steepest_1s_hz_s.toFixed(3)}</td><td>${g.bound_hz_s[0]}–${g.bound_hz_s[1]}</td><td>${mark(g.inside_all,g.inside_all?'inside':'outside')}</td><td>${g.implied_min_loss_mw[0]}–${g.implied_min_loss_mw[1]}</td><td>${e.delta_f_inf_hz==null?'—':e.delta_f_inf_hz}</td><td class="muted">${fl.join('; ')}</td></tr>`});
 $('mtab').innerHTML=h;
 const r=S.events.find(e=>e.reported_eso);
 if(r){let t=`<h3 style="font-size:1.05rem">9 Aug 2019: ESO reported loss and inertia</h3><table><tr><th>Loss stage (reported)</th><th>ΔP MW</th><th>Inertia MVA·s (reported)</th><th>Bound Hz/s</th><th>2 s fit ${r.measured_rocof_2s_fit_hz_s.toFixed(4)}</th><th>Steepest 1 s ${r.measured_rocof_steepest_1s_hz_s.toFixed(3)}</th></tr>`;
  r.reported_eso.cases.forEach(c=>t+=`<tr><td>${c.loss_stage}</td><td>${c.dP_mw}</td><td>${c.inertia_mvas.toLocaleString()}</td><td>${c.bound_hz_s}</td><td>${mark(c.fit_inside)}</td><td>${mark(c.steepest_1s_inside)}</td></tr>`);
  t+=`</table><div class="muted">Loss implied by the steepest 1 s RoCoF at ESO's reported inertia: ${r.reported_eso.implied_loss_at_reported_inertia_mw} MW. The steepest 1 s step on the NESO trace (${r.measured_rocof_steepest_1s_hz_s} Hz/s) falls in the second after onset, so it is consistent with the RoCoF-protection losses (cumulative 1,481 MW) already acting, but the timing is not resolved at 1 s.</div>`;
  $('mrep').innerHTML=t}
})();
(function(){const F=D.summary.formal||{};let h=F.present?'<div>Formal layer: <a href="formal/README_formal.md">README_formal.md</a> maps each bound to its theorems. SHA256SUMS '+(F.sha256sums_ok?'<span class="pass">verified</span>':'<span class="fail">mismatch</span>')+'.</div><table><tr><th>File</th><th>sha256</th></tr>':'<div class="muted">formal/ not present</div>';
 for(const[k,v]of Object.entries(F.files||{}))h+=`<tr><td><a href="formal/${k}">${k}</a></td><td class="muted">${v.slice(0,16)}…</td></tr>`;
 $('fsum').innerHTML=h+(F.present?'</table>':'');})();
</script>
</html>
"""
html = html.replace("__TITLE__", TITLE).replace("__DESC__", DESC).replace("__DATA__", data.replace("</", "<\\/"))
output = html.encode("utf-8")
(ROOT / "index.html").write_bytes(output)
print("index.html", len(output), "bytes,", len(areas), "areas")
