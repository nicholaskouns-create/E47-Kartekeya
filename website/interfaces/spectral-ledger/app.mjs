// SPECTRAL LEDGER · page controller. The engine does the mathematics; this file draws it.
import * as E from './engine.mjs';

const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const COL = { cyan: '#6edfd4', mint: '#c1e8ce', copper: '#c98f5d', red: '#e58c84', ink: '#eeede9', body: '#a0a4a7', faint: '#74787b', line: '#23272b', bar: '#3a4146' };
const MONO = "400 11px 'IBM Plex Mono', ui-monospace, monospace";
const MONO_B = "500 12px 'IBM Plex Mono', ui-monospace, monospace";
const nextFrame = () => new Promise(r => requestAnimationFrame(() => setTimeout(r, 0)));
const SEED47 = 0.329700278739;

const SYS = {
  e47: { name: 'E₄₇', color: COL.cyan, gap: 11664, top: 186624, levels: [11664, 12544, 19600, 32400, 186624], exact: 5 },
  aes: { name: 'AES', color: COL.copper, gap: 7, top: 34, levels: Array.from({ length: 28 }, (_, i) => i + 7), exact: 28 },
};
for (const s of Object.values(SYS)) s.kappa = s.top / s.gap;

const state = { x: 1, sys: 'e47', e47: null, aes: null, basis: null, history: [], rng: E.mulberry32(41), stateRng: E.mulberry32(47), samples: [], psi: null };

// ───────────────────────────── drawing helpers ─────────────────────────────
function surface(el, h) {
  const dpr = Math.min(window.devicePixelRatio || 1, 2), w = el.clientWidth || 600;
  el.width = Math.round(w * dpr); el.height = Math.round(h * dpr); el.style.height = `${h}px`;
  const ctx = el.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, w, h);
  return { ctx, w, h };
}
function frameAxes(ctx, box, { xt = [], yt = [], xl = '', yl = '' } = {}) {
  ctx.strokeStyle = COL.line; ctx.lineWidth = 1; ctx.font = MONO; ctx.fillStyle = COL.faint;
  for (const [v, label] of yt) {
    const y = box.y(v); ctx.beginPath(); ctx.moveTo(box.l, y); ctx.lineTo(box.r, y); ctx.stroke();
    ctx.textAlign = 'right'; ctx.textBaseline = 'middle'; ctx.fillText(label, box.l - 6, y);
  }
  for (const [v, label] of xt) {
    const x = box.x(v); ctx.beginPath(); ctx.moveTo(x, box.t); ctx.lineTo(x, box.b); ctx.stroke();
    ctx.textAlign = 'center'; ctx.textBaseline = 'top'; ctx.fillText(label, x, box.b + 6);
  }
  ctx.textAlign = 'right'; ctx.textBaseline = 'top'; ctx.fillText(xl, box.r, box.b + 20);
  ctx.textAlign = 'left'; ctx.textBaseline = 'top'; ctx.fillText(yl, 8, box.t - 22);
}
const clipTo = (ctx, box) => { ctx.save(); ctx.beginPath(); ctx.rect(box.l, box.t, box.r - box.l, box.b - box.t); ctx.clip(); };
function makeBox(w, h, { l = 52, r = 14, t = 32, b = 40 }, [x0, x1], [y0, y1]) {
  const box = { l, r: w - r, t, b: h - b };
  box.x = v => box.l + ((v - x0) / (x1 - x0)) * (box.r - box.l);
  box.y = v => box.b - ((v - y0) / (y1 - y0)) * (box.b - box.t);
  return box;
}
const dashed = (ctx, on) => ctx.setLineDash(on ? [5, 5] : []);
const fracStr = (n, d) => { const g = (a, b) => (b ? g(b, a % b) : a); const k = g(n, d); return d / k === 1 ? `${n / k}` : `${n / k}/${d / k}`; };

// ───────────────────────────── 01 the ledger ─────────────────────────────
function cell(row) { return $(`tr[data-row="${row}"] td.live`); }
function claude(row) { return $(`tr[data-row="${row}"] td:nth-child(3)`).textContent.trim(); }

async function runEngine() {
  const btn = $('#run'), status = $('#runStatus');
  btn.disabled = true;
  status.textContent = 'Rebuilding the E₄₇ Casimir over ℤ[√6]…';
  await nextFrame();
  state.e47 = E.reconstructE47();
  status.textContent = 'Counting violated relations at all 65,536 pairs…';
  await nextFrame();
  let text;
  try { text = await (await fetch('../aes-spectral/aes_sbox_mq.txt')).text(); } catch (err) { status.textContent = `Could not load the 39 relations: ${err.message}`; btn.disabled = false; return; }
  state.aes = E.reconstructAES(text);
  const e = state.e47, a = state.aes;
  const live = {
    mu: e.mu, var: e.var, mult: `(${e.multiplicities.join(', ')})`, dim: e.dim, gap: String(e.gap), top: String(e.top), eta: String(e.eta),
    eps47: e.eps, rho47: e.rho, reldim: `${a.relDim} (${a.biDim} bi-affine)`, zeroset: a.checks[3][1] ? '256 = graph' : String(a.zeroSet),
    aesgap: String(a.gap), aestop: String(a.top), aeseps: a.eps, aesrho: a.rho, aesdeg: String(a.levels),
  };
  let agree = 0;
  for (const [row, v] of Object.entries(live)) {
    const td = cell(row); if (!td) continue;
    td.textContent = v;
    const ok = v === claude(row);
    td.classList.toggle('ok', ok); td.classList.toggle('bad', !ok);
    agree += ok;
  }
  const checks = [...e.checks.map(c => ['E₄₇', ...c]), ...a.checks.map(c => ['AES', ...c])];
  $('#checkList').innerHTML = checks.map(([sys, label, ok]) =>
    `<li class="${ok ? 'ok' : 'bad'}"><i>${ok ? '✓' : '✗'}</i><span class="sys${sys === 'AES' ? ' aes' : ''}">${sys}</span><span>${label}</span></li>`).join('');
  const passed = checks.filter(c => c[2]).length;
  status.textContent = `${passed} of ${checks.length} checks passed · ${agree} of ${Object.keys(live).length} values agree with the ledger · E₄₇ ${e.ms} ms · AES ${a.ms} ms`;
  // the spectra used by the other instruments now come from this run
  SYS.e47.levels = [...new Set(e.energies.map(l => l.q).filter(q => q > 0))].sort((p, q) => p - q);
  SYS.aes.levels = a.listed.census.map(([k]) => k).filter(k => k > 0);
  state.levels = groupLevels(e);
  if (!state.basis) setBasis('listed');
  drawLaw();
  if (!state.psi) { drawOne(); drawMany(2000); }
  btn.disabled = false;
}

// ───────────────────────────── 02 the law ─────────────────────────────
function rate(sys, x) { const s = SYS[sys], u = 2 / (s.gap + s.top); return E.rateAt(x * u, s.gap, s.top); }

function drawLaw() {
  const x = state.x;
  $('#epsOut').textContent = x.toFixed(2);
  const r47 = rate('e47', x), raes = rate('aes', x);
  $('#lawOut').innerHTML = `<span>ε = ${x.toFixed(2)} ε⋆</span><span class="c">E₄₇ rate <b>${r47.toFixed(4)}</b>${Math.abs(x - 1) < 1e-9 ? ' = 15/17' : ''}</span><span class="k">AES rate <b>${raes.toFixed(4)}</b>${Math.abs(x - 1) < 1e-9 ? ' = 27/41' : ''}</span><span>${Math.max(r47, raes) >= 1 ? 'one of them diverges at this step' : 'both converge at this step'}</span>`;

  // rate against step
  {
    const el = $('#rateCanvas'), { ctx, w, h } = surface(el, 300);
    const box = makeBox(w, h, {}, [0, 2], [0, 1.5]);
    frameAxes(ctx, box, { xt: [[0, '0'], [0.5, '0.5'], [1, '1'], [1.5, '1.5'], [2, '2']], yt: [[0, '0'], [0.5, '0.5'], [1, '1'], [1.5, '1.5']], xl: 'ε / ε⋆', yl: 'rate per step' });
    clipTo(ctx, box);
    ctx.strokeStyle = COL.red; dashed(ctx, true); ctx.beginPath(); ctx.moveTo(box.l, box.y(1)); ctx.lineTo(box.r, box.y(1)); ctx.stroke(); dashed(ctx, false);
    for (const sys of ['e47', 'aes']) {
      ctx.strokeStyle = SYS[sys].color; ctx.lineWidth = 2; ctx.beginPath();
      for (let i = 0; i <= 400; i++) { const xv = (2 * i) / 400, yv = rate(sys, xv); i ? ctx.lineTo(box.x(xv), box.y(yv)) : ctx.moveTo(box.x(xv), box.y(yv)); }
      ctx.stroke();
    }
    ctx.restore();
    ctx.lineWidth = 1; ctx.strokeStyle = 'rgba(238,237,233,.45)'; ctx.beginPath(); ctx.moveTo(box.x(x), box.t); ctx.lineTo(box.x(x), box.b); ctx.stroke();
    for (const [sys, label] of [['e47', '15/17'], ['aes', '27/41']]) {
      const yv = rate(sys, x);
      ctx.fillStyle = SYS[sys].color;
      if (yv <= 1.5) { ctx.beginPath(); ctx.arc(box.x(x), box.y(yv), 4.5, 0, 7); ctx.fill(); }
    }
    // legend in the empty lower right of the plot
    ctx.font = MONO_B; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    [['e47', '15/17'], ['aes', '27/41']].forEach(([sys, label], i) => {
      const lx = box.x(1.18), ly = box.y(0.34) + i * 20;
      ctx.strokeStyle = SYS[sys].color; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(lx, ly); ctx.lineTo(lx + 18, ly); ctx.stroke();
      ctx.fillStyle = SYS[sys].color; ctx.fillText(w < 520 ? `${SYS[sys].name} ${label}` : `${SYS[sys].name} · minimum ${label} at ε⋆`, lx + 24, ly);
    });
  }

  // factor at each level
  {
    const s = SYS[state.sys], el = $('#levelsCanvas'), { ctx, w, h } = surface(el, 300);
    const box = makeBox(w, h, {}, [0, s.levels.length], [0, 1.25]);
    frameAxes(ctx, box, { yt: [[0, '0'], [0.5, '0.5'], [1, '1']], xl: `${s.name} nonzero levels λ, low to high`, yl: '|1 − ελ|' });
    const u = (2 * x) / (s.gap + s.top), f = s.levels.map(l => Math.abs(1 - u * l)), worst = Math.max(...f);
    const bw = (box.r - box.l) / s.levels.length;
    s.levels.forEach((l, i) => {
      const v = Math.min(f[i], 1.25), x0 = box.l + i * bw + bw * 0.14, ww = bw * 0.72;
      ctx.fillStyle = Math.abs(f[i] - worst) < 1e-12 ? COL.red : s.color;
      ctx.globalAlpha = Math.abs(f[i] - worst) < 1e-12 ? 1 : 0.7;
      ctx.fillRect(x0, box.y(v), ww, box.b - box.y(v));
      ctx.globalAlpha = 1;
      const every = s.levels.length > 10 ? 3 : 1;
      if (i % every === 0 || i === s.levels.length - 1) { ctx.fillStyle = COL.faint; ctx.font = MONO; ctx.textAlign = 'center'; ctx.textBaseline = 'top'; ctx.fillText(String(l), x0 + ww / 2, box.b + 6); }
    });
    ctx.strokeStyle = COL.red; dashed(ctx, true); ctx.beginPath(); ctx.moveTo(box.l, box.y(1)); ctx.lineTo(box.r, box.y(1)); ctx.stroke(); dashed(ctx, false);
    ctx.fillStyle = COL.ink; ctx.font = MONO_B; ctx.textAlign = 'right'; ctx.textBaseline = 'top';
    ctx.fillText(`worst level ${worst.toFixed(4)}`, box.r, box.t);
  }

  // error against steps
  {
    const el = $('#convCanvas'), { ctx, w, h } = surface(el, 280), N = 60;
    const box = makeBox(w, h, {}, [0, N], [-16, 0]);
    frameAxes(ctx, box, { xt: [0, 10, 20, 30, 40, 50, 60].map(n => [n, String(n)]), yt: [[0, '1'], [-4, '10⁻⁴'], [-8, '10⁻⁸'], [-12, '10⁻¹²'], [-16, '10⁻¹⁶']], xl: 'steps n', yl: 'error' });
    clipTo(ctx, box);
    for (const sys of ['e47', 'aes']) {
      const s = SYS[sys], rr = (s.kappa - 1) / (s.kappa + 1);
      for (const cheb of [false, true]) {
        ctx.strokeStyle = s.color; ctx.lineWidth = 2; dashed(ctx, cheb); ctx.beginPath();
        for (let n = 0; n <= N; n++) {
          const v = cheb ? Math.log10(E.chebyshevBound(n, s.kappa)) : n * Math.log10(rr);
          n ? ctx.lineTo(box.x(n), box.y(v)) : ctx.moveTo(box.x(n), box.y(v));
        }
        ctx.stroke();
      }
      dashed(ctx, false);
      ctx.strokeStyle = s.color; ctx.globalAlpha = 0.6; ctx.lineWidth = 1; dashed(ctx, true);
      ctx.beginPath(); ctx.moveTo(box.x(s.exact), box.t); ctx.lineTo(box.x(s.exact), box.b); ctx.stroke(); dashed(ctx, false); ctx.globalAlpha = 1;
      ctx.fillStyle = s.color; ctx.font = MONO_B; ctx.textBaseline = 'bottom';
      ctx.textAlign = sys === 'e47' ? 'left' : 'right';
      const text = w < 600 ? `exact: ${s.exact}` : `${s.name} exact at degree ${s.exact}`;
      ctx.fillText(text, box.x(s.exact) + (sys === 'e47' ? 6 : -6), box.b - (sys === 'e47' ? 6 : 26));
    }
    ctx.restore();
  }
}

// ───────────────────────────── 03 the basis ─────────────────────────────
function setBasis(kind) {
  const a = state.aes; if (!a) return;
  let c, label;
  if (kind === 'listed') { c = a.listed; label = 'listed'; }
  else if (kind === 'low') { c = a.low; label = 'echelon, low first'; }
  else { c = E.censusOf(a.table, E.randomBasis(state.rng)); label = `random ${state.history.filter(x => x.kind === 'random').length + 1}`; }
  state.basis = c;
  state.history.push({ kind, label, gap: c.gap, top: c.top });
  $$('[data-basis]').forEach(b => { if (b.dataset.basis !== 'random') b.setAttribute('aria-pressed', String(b.dataset.basis === kind)); });
  const k = c.top / c.gap;
  $('#basisOut').innerHTML = `<span class="m">zero set <b>${c.zeroSet}</b> = S-box graph</span><span>Δ <b>${c.gap}</b></span><span>λmax <b>${c.top}</b></span><span>κ <b>${fracStr(c.top, c.gap)}</b></span><span class="k">ρ⋆ <b>${fracStr(c.top - c.gap, c.top + c.gap)}</b> = ${((c.top - c.gap) / (c.top + c.gap)).toFixed(4)}</span><span>Chebyshev ${E.chebyshevRate(k).toFixed(4)}</span><span>exact degree ${c.levels}</span>`;
  $('#history').innerHTML = state.history.slice(-18).map(hh => `<span class="${hh.kind === 'listed' ? 'listed' : ''}">${hh.label} · Δ ${hh.gap} · λmax ${hh.top}</span>`).join('');
  drawCensus();
}

function drawCensus() {
  const c = state.basis; if (!c) return;
  const el = $('#censusCanvas'), { ctx, w, h } = surface(el, 300);
  const box = makeBox(w, h, {}, [-0.5, 39.5], [-1, 5]);
  frameAxes(ctx, box, { xt: [0, 5, 10, 15, 20, 25, 30, 35, 39].map(v => [v, String(v)]), yt: [[-1, '0.1'], [0, '1'], [1, '10'], [2, '100'], [3, '10³'], [4, '10⁴'], [5, '10⁵']], xl: 'relations violated', yl: 'states' });
  const bw = (box.r - box.l) / 40;
  for (const [e, n] of c.census) {
    const y = box.y(Math.log10(n));
    ctx.fillStyle = e === 0 ? COL.mint : COL.copper; ctx.globalAlpha = e === 0 ? 1 : 0.8;
    ctx.fillRect(box.x(e) - bw * 0.38, y, bw * 0.76, box.b - y);
  }
  ctx.globalAlpha = 1;
  clipTo(ctx, box);
  ctx.strokeStyle = COL.cyan; ctx.lineWidth = 1.6; ctx.beginPath();
  for (let e = 1; e <= 39; e++) {
    const v = Math.log10(E.binomialExpected(e));
    e > 1 ? ctx.lineTo(box.x(e), box.y(v)) : ctx.moveTo(box.x(e), box.y(v));
  }
  ctx.stroke();
  ctx.restore();
  ctx.font = MONO_B; ctx.textBaseline = 'bottom'; ctx.textAlign = 'center';
  for (const [v, lab, col] of [[c.gap, `Δ = ${c.gap}`, COL.ink], [c.top, `λmax = ${c.top}`, COL.ink]]) {
    const n = c.census.find(([e]) => e === v)[1];
    ctx.fillStyle = col; ctx.fillText(lab, box.x(v), box.y(Math.log10(n)) - 4);
  }
  ctx.fillStyle = COL.mint; ctx.textAlign = 'left'; ctx.fillText('256 = graph', box.x(0) + bw * 0.5, box.y(Math.log10(256)) - 4);
}

// ───────────────────────────── 04 the filter ─────────────────────────────
function groupLevels(e) {
  const m = new Map();
  for (const l of e.energies) { const key = l.q / e.gap; m.set(key, (m.get(key) || 0) + l.mult); }
  return [...m.entries()].sort((p, q) => p[0] - q[0]).map(([en, mult]) => ({ e: en, mult }));
}
function drawOne() {
  state.psi = E.randomState(state.stateRng, state.levels);
  state.samples.push(E.groundWeight(state.psi, state.levels));
  drawFilter();
}
function drawMany(n) {
  if (!state.psi) state.psi = E.randomState(state.stateRng, state.levels);
  for (let i = 0; i < n; i++) state.samples.push(E.groundWeight(E.randomState(state.stateRng, state.levels), state.levels));
  drawFilter();
}
function drawFilter() {
  const L = state.levels, w = state.psi, p0 = E.groundWeight(w, L);
  const s12 = E.filterSuccess(w, L, 12), g12 = p0 / s12;
  const mean = state.samples.reduce((a, b) => a + b, 0) / state.samples.length;
  $('#filterOut').innerHTML = `<span class="m">‖Pψ‖² <b>${p0.toFixed(6)}</b></span><span class="k">success at t = 12 <b>${s12.toFixed(6)}</b></span><span class="m">occupancy at t = 12 <b>${g12 >= 0.99999999995 ? '1.0000000000' : g12.toFixed(10)}</b></span><span>${state.samples.length.toLocaleString('en-US')} states · mean ‖Pψ‖² <b>${mean.toFixed(4)}</b> · Ω<sub>c</sub> = 47/125 = 0.3760</span>`;
  {
    const el = $('#filterCanvas'), { ctx, w: W, h } = surface(el, 280);
    const box = makeBox(W, h, {}, [0, 12], [0, 1.05]);
    frameAxes(ctx, box, { xt: [0, 3, 6, 9, 12].map(t => [t, String(t)]), yt: [[0, '0'], [0.5, '0.5'], [1, '1']], xl: 'imaginary time t', yl: 'probability' });
    ctx.strokeStyle = COL.faint; dashed(ctx, true); ctx.beginPath(); ctx.moveTo(box.l, box.y(p0)); ctx.lineTo(box.r, box.y(p0)); ctx.stroke(); dashed(ctx, false);
    for (const [fn, col] of [[t => E.filterSuccess(w, L, t), COL.copper], [t => p0 / E.filterSuccess(w, L, t), COL.mint]]) {
      ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.beginPath();
      for (let i = 0; i <= 240; i++) { const t = (12 * i) / 240; i ? ctx.lineTo(box.x(t), box.y(fn(t))) : ctx.moveTo(box.x(t), box.y(fn(t))); }
      ctx.stroke();
    }
    ctx.font = MONO_B; ctx.fillStyle = COL.body; ctx.textAlign = 'right'; ctx.textBaseline = 'bottom';
    ctx.fillText(`‖Pψ‖² = ${p0.toFixed(4)}`, box.r, box.y(p0) - 4);
  }
  {
    const el = $('#histCanvas'), { ctx, w: W, h } = surface(el, 280), lo = 0.2, hi = 0.56, bins = 36;
    const counts = new Array(bins).fill(0);
    for (const v of state.samples) { const k = Math.floor(((v - lo) / (hi - lo)) * bins); if (k >= 0 && k < bins) counts[k]++; }
    const dens = counts.map(c => c / (state.samples.length * ((hi - lo) / bins)));
    const peak = Math.max(...dens, E.betaPdf(46 / 123, 47, 78)) * 1.12;
    const box = makeBox(W, h, {}, [lo, hi], [0, peak]);
    frameAxes(ctx, box, { xt: [0.2, 0.3, 0.4, 0.5].map(v => [v, v.toFixed(1)]), yt: [[0, '0']], xl: '‖Pψ‖²', yl: 'density' });
    const bw = (box.r - box.l) / bins;
    ctx.fillStyle = COL.bar;
    dens.forEach((d, k) => { const y = box.y(d); ctx.fillRect(box.l + k * bw + 1, y, bw - 2, box.b - y); });
    ctx.strokeStyle = COL.cyan; ctx.lineWidth = 2; ctx.beginPath();
    for (let i = 0; i <= 200; i++) { const v = lo + ((hi - lo) * i) / 200; const y = box.y(E.betaPdf(v, 47, 78)); i ? ctx.lineTo(box.x(v), y) : ctx.moveTo(box.x(v), y); }
    ctx.stroke();
    for (const [v, col, lab, dy] of [[47 / 125, COL.mint, 'Ωc = 47/125', 0], [SEED47, COL.copper, 'seed 47', 16]]) {
      ctx.strokeStyle = col; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(box.x(v), box.t); ctx.lineTo(box.x(v), box.b); ctx.stroke();
      ctx.fillStyle = col; ctx.font = MONO_B; ctx.textAlign = v > 0.35 ? 'left' : 'right'; ctx.textBaseline = 'top';
      ctx.fillText(lab, box.x(v) + (v > 0.35 ? 6 : -6), box.t + dy);
    }
  }
}

// ───────────────────────────── wiring ─────────────────────────────
$('#run').addEventListener('click', runEngine);
$('#eps').addEventListener('input', ev => { state.x = Number(ev.target.value) / 100; drawLaw(); });
$('#epsStar').addEventListener('click', () => { state.x = 1; $('#eps').value = '100'; drawLaw(); });
$$('[data-sys]').forEach(b => b.addEventListener('click', () => { state.sys = b.dataset.sys; $$('[data-sys]').forEach(o => o.setAttribute('aria-pressed', String(o === b))); drawLaw(); }));
$$('[data-basis]').forEach(b => b.addEventListener('click', () => setBasis(b.dataset.basis)));
$('#drawOne').addEventListener('click', () => state.levels && drawOne());
$('#drawMany').addEventListener('click', () => state.levels && drawMany(4000));
let resizeTimer = 0;
window.addEventListener('resize', () => { clearTimeout(resizeTimer); resizeTimer = setTimeout(() => { drawLaw(); drawCensus(); if (state.psi) drawFilter(); }, 120); });

drawLaw();
(document.fonts ? document.fonts.ready : Promise.resolve()).then(() => { drawLaw(); runEngine(); });
