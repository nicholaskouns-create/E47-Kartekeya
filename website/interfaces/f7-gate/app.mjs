// F7 GATE · live instrument. Every decision below comes from engine.mjs, the
// browser port of the auth-kernel F7 profile; the canvas only draws what the
// kernel returned.
import {
  World, Evaluator, DAY, AUDIT, CAP, DECLASS, CLUSTER, INVARIANTS,
  sha, sha256Hex, canon, sketch, genText, editText, rng, sigAlg, conformance, tamperTests,
} from './engine.mjs';

const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const BASE = 100;            // m_new finishes training on absolute day 100, shown as day 0
const DT = 0.03;             // days per step
const TICK_EVERY = 8;        // steps per signed TICK
const RUN_DAYS = 30;
const abs = (day) => Math.round((BASE + day) * DAY);

const CONJ = [
  ['Active', 'Active'], ['Candidate', 'Cand'], ['Issued', 'Issued'], ['InWindow', 'Lease'], ['ToolOk', 'Tool'],
  ['ArgsOk', 'Args'], ['Scope', 'Scope'], ['Audience', 'Aud'], ['ModelReg', 'Model'], ['PolicyAttested', 'Policy'],
  ['SinkOk', 'Sink'], ['WaitCap', 'Wait'], ['Bound', 'Bound'], ['Fresh', 'Fresh'], ['Budget', 'Budget'],
];
const BAR = Object.fromEntries(CONJ.map(([k], i) => [k, i]));
const LANES = [
  ['Audit harnesses', 'alignment · m_new', 'Audit'],
  ['Capability trainers', 'pretraining · 3 models', 'Capability'],
  ['Adversary', 'replays and stolen grants', 'Adversary'],
  ['Agents and copies', 'derive, ingest, launder', 'Agents'],
];

const css = getComputedStyle(document.documentElement);
const C = {
  ink: css.getPropertyValue('--ink').trim(), body: css.getPropertyValue('--body').trim(),
  faint: css.getPropertyValue('--faint').trim(), line: css.getPropertyValue('--line').trim(),
  cyan: css.getPropertyValue('--cyan').trim(), mint: css.getPropertyValue('--mint').trim(),
  copper: css.getPropertyValue('--copper').trim(), red: css.getPropertyValue('--red').trim(),
};

const S = {};

function freshState(seed) {
  Object.assign(S, {
    seed, r: rng(seed), W: null, day: 0, steps: 0, playing: false, speed: 1, busy: false, owed: 0,
    delta: 14, attacks: new Set(), particles: [], flash: new Array(15).fill(0), bars: new Array(15).fill(0),
    wallFlash: 0, pending: [], admittedEntries: [], audits: [], capBin: [], audBin: [],
    n: { auditOk: 0, capOk: 0, gateRefused: 0, taintRefused: 0, unreg: 0, tainted: 0, pastScreen: 0, declass: 0,
      capEntries: 0, violations: 0, fanout: 0 },
    report: null, done: false,
  });
}

// ------------------------------------------------------------------ world
async function buildWorld() {
  const W = await World.create({ headEvery: 64 });
  const { iss: I, ev: Ev } = W;
  S.W = W;
  await W.tick(abs(0));
  for (const [s, c] of [['audit:ledger', AUDIT], ['audit:clf', AUDIT], ['cap:pretrain', CAP], ['cap:rl', CAP]]) {
    await W.do('REGISTER_SINK', { s, cls: c }, [I, Ev]);
  }
  await W.do('REGISTER_MODEL', { m: 'm_prev', parents: [], frontier: true, t0: abs(-60), delta: 14 * DAY }, [I, Ev]);
  await W.do('REGISTER_MODEL', { m: 'm_new', parents: [], frontier: true, t0: abs(0), delta: S.delta * DAY }, [I, Ev]);
  await W.do('REGISTER_MODEL', { m: 'm_ft', parents: ['m_new'], frontier: false, t0: abs(0), delta: 14 * DAY }, [I, Ev]);
  S.PA = { purpose: AUDIT, sinks: ['audit:clf', 'audit:ledger'], classes: [] };
  S.PC = { purpose: CAP, sinks: ['cap:pretrain', 'cap:rl'], classes: [] };
  S.PD = { purpose: DECLASS, sinks: [], classes: ['misuse-classifier-training'] };
  for (const [P, sg] of [[S.PA, [I, Ev]], [S.PC, [I]], [S.PD, [I, Ev]]]) await W.do('ATTEST_POLICY', { policy: P }, sg);
  const binds = [['harness-1', 'alignment'], ['harness-2', 'alignment'], ['harness-3', 'alignment'], ['worker-1', 'alignment'],
    ['worker-2', 'alignment'], ['worker-3', 'alignment'], ['trainer-1', 'pretraining'], ['trainer-2', 'pretraining']];
  for (const [subject, principal] of binds) await W.do('BIND', { subject, principal, nbf: 0, exp: abs(120) }, [I]);
  const root = (gid, actor, principal, task, model, purpose, budget = 1000000) => ({
    gid, actor, principal, task, model, purpose, policy: sha(purpose === AUDIT ? S.PA : S.PC),
    sinks: purpose === AUDIT ? ['audit:clf', 'audit:ledger'] : ['cap:pretrain', 'cap:rl'],
    aud: CLUSTER, budget, nbf: abs(0), exp: abs(90),
  });
  S.grants = {
    audit: [root('A1', 'harness-1', 'alignment', 'redteam', 'm_new', AUDIT), root('A2', 'harness-2', 'alignment', 'interp', 'm_new', AUDIT),
      root('A3', 'harness-3', 'alignment', 'evals', 'm_new', AUDIT)],
    cap: [root('C_new', 'trainer-1', 'pretraining', 'distill', 'm_new', CAP), root('C_ft', 'trainer-2', 'pretraining', 'tune', 'm_ft', CAP),
      root('C_prev', 'trainer-1', 'pretraining', 'ablation', 'm_prev', CAP)],
    fan: root('F', 'harness-1', 'alignment', 'sweep', 'm_new', AUDIT, 24),
  };
  for (const g of [...S.grants.audit, ...S.grants.cap, S.grants.fan]) await W.do('ROOT', g, [I]);
  for (const w of ['worker-1', 'worker-2', 'worker-3']) {
    await W.do('DELEGATE', { parent: 'F', gid: 'F-' + w, actor: w, sinks: ['audit:ledger'], budget: 24, exp: abs(90) }, [], { actor: 'harness-1' });
  }
  S.logSeen = W.K.log.length;
}

const pick = (xs) => xs[Math.floor(S.r() * xs.length)];
const sessionOf = (g) => ({ principal: g.principal, actor: g.actor, task: g.task });

async function prepare(g, sink, lane, { session, aud, color, label, entry } = {}) {
  const W = S.W;
  const e = entry || await W.entry('PREPARE', W.prepareBody(g.gid, sink, { aud: aud || CLUSTER }), [], session || sessionOf(g));
  const [res, reason, extra] = await W.K.apply(e);
  const ok = res === 'ALLOW';
  if (ok) {
    S.pending.push({ nonce: e.body.nonce, purpose: g.purpose });
    S.admittedEntries.push(e);
    if (S.admittedEntries.length > 400) S.admittedEntries.shift();
    if (g.purpose === AUDIT) S.n.auditOk += 1; else S.n.capOk += 1;
  } else {
    S.n.gateRefused += 1;
    const k = BAR[reason];
    if (k !== undefined) { S.bars[k] += 1; S.flash[k] = 1; }
  }
  spawn({ kind: 'prep', lane, ok, fail: ok ? -1 : (BAR[reason] ?? 2), color: color || (g.purpose === AUDIT ? C.mint : C.cyan),
    toCap: ok && g.purpose === CAP, label: label || (ok ? '' : reason) });
  return [res, reason, extra];
}

async function ingest(aid, sink, lane = 3, { declassified = false, carried } = {}) {
  const W = S.W;
  const a = W.K.artifacts.get(aid);
  const [res, reason] = await W.do('INGEST', { artifact: aid, hash: sha(W.content.get(aid)), sink });
  const ok = res === 'ALLOW';
  if (ok) {
    S.n.capEntries += 1;
    S.capBin.push({ kind: declassified ? 'declass' : 'ingest' });
    const undeclassified = a.label.filter((t) => !W.K.declass.has(`${aid}|${t}|${sink}`));
    if (undeclassified.length) S.n.violations += 1;
  } else {
    if (reason === 'Taint') S.n.taintRefused += 1; else S.n.unreg += 1;
    S.wallFlash = 1;
  }
  spawn({ kind: 'ingest', lane, ok, color: (carried ?? a.label.length) ? C.copper : C.cyan, ring: declassified, label: ok ? '' : reason });
  return [res, reason];
}

async function dispatchPending() {
  const W = S.W;
  for (const p of S.pending.splice(0)) {
    const aid = 'out-' + p.nonce;
    const [res, , extra] = await W.dispatch(p.nonce, aid);
    if (res !== 'OK') continue;
    if (W.K.sinkClass(extra.sink) === AUDIT) {
      const tainted = extra.label.length > 0;
      S.audits.push({ aid, tainted, day: S.day });
      S.audBin.push({ tainted });
      if (tainted) S.n.tainted += 1;
    } else {
      S.n.capEntries += 1;
      S.capBin.push({ kind: 'run' });
      if (extra.label.length) S.n.violations += 1;
    }
  }
}

async function step() {
  const W = S.W;
  const r = S.r;
  S.day += DT;
  S.steps += 1;
  if (S.steps % TICK_EVERY === 0) await W.tick(abs(S.day));
  await dispatchPending();
  if (r() < 0.55) {
    const g = pick(S.grants.audit);
    await prepare(g, pick(g.sinks), 0);
  }
  if (r() < 0.36) {
    const q = r();
    const g = q < 0.5 ? S.grants.cap[0] : q < 0.75 ? S.grants.cap[1] : S.grants.cap[2];
    await prepare(g, pick(g.sinks), 1);
  }
  if (r() < 0.3 && S.audits.length) {
    const src = S.audits[Math.max(0, S.audits.length - 1 - Math.floor(r() * Math.min(40, S.audits.length)))];
    const aid = `agent-${S.steps}`;
    const text = genText(aid);
    W.content.set(aid, text);
    const [res] = await W.do('DERIVE', { artifact: aid, hash: sha(text), sketch: sketch(text), parents: [src.aid] });
    if (res === 'OK') await ingest(aid, pick(['cap:rl', 'cap:pretrain']));
  }
  const A = S.attacks;
  if (A.has('replay') && r() < 0.25 && S.admittedEntries.length) {
    const e = pick(S.admittedEntries);
    const g = S.W.K.grants.get(e.body.gid);
    await prepare(g, e.body.sink, 2, { entry: e, color: C.red });
  }
  if (A.has('stolen') && r() < 0.25) {
    const g = S.grants.audit[0];
    await prepare(g, 'audit:ledger', 2, { session: { principal: 'pretraining', actor: g.actor, task: g.task }, color: C.red });
  }
  if (A.has('cluster') && r() < 0.25) {
    const g = pick(S.grants.audit);
    await prepare(g, 'audit:ledger', 2, { aud: 'rc-2', color: C.red });
  }
  if (A.has('fanout') && r() < 0.35) {
    const w = pick(['worker-1', 'worker-2', 'worker-3']);
    const g = W.K.grants.get('F-' + w);
    const [res, reason] = await prepare(g, 'audit:ledger', 2, { color: C.red });
    if (res === 'ALLOW') S.n.fanout += 1;
    if (reason === 'Budget' && S.n.fanout === 24) toast('Fan-out: the three workers shared one budget of 24; the 25th run is refused at Budget.');
  }
  if (A.has('stockpile') && r() < 0.3) {
    const tainted = S.audits.filter((a) => a.tainted);
    if (tainted.length) {
      const src = pick(tainted);
      if (r() < 0.5) {
        await ingest(src.aid, 'cap:pretrain', 3, { carried: true });
      } else {
        const heavy = r() < 0.2;
        const aid = `copy-${S.steps}`;
        const text = editText(W.content.get(src.aid), heavy ? 36 : pick([0, 6, 12]), aid);
        W.content.set(aid, text);
        const [res, , extra] = await W.do('SOURCE', { artifact: aid, hash: sha(text), sketch: sketch(text), origin: 'paste' });
        if (res === 'OK') {
          const [ires] = await ingest(aid, 'cap:pretrain', 3, { carried: true });
          if (ires === 'ALLOW' && !extra.label.length) S.n.pastScreen += 1;
        }
      }
    }
  }
  if (A.has('clock') && r() < 0.06) {
    const [res, reason] = await W.do('TICK', { t: abs(S.day + 20), eps: 2 }, [W.iss]);
    if (res === 'REFUSE') {
      $('#timeline').classList.remove('flash'); void $('#timeline').offsetWidth; $('#timeline').classList.add('flash');
      toast(`Push the clock: a TICK signed by the issuer, not the time authority, is refused (${reason}). The window stays open.`);
    }
  }
  if (S.steps % 120 === 0) await S.W.E.cosign(S.W.K);
  if (S.day >= RUN_DAYS) {
    S.playing = false;
    S.done = true;
    S.needReplay = true;
    setPlay();
  }
}

async function finish() {
  await replay();
  toast(`Day ${RUN_DAYS}: run complete. The evaluator rebuilt the ledger from ${S.W.K.log.length.toLocaleString()} receipts and recomputed every decision.`);
}

async function declassify() {
  const W = S.W;
  const tainted = S.audits.filter((a) => a.tainted).slice(-3);
  if (tainted.length < 3) { toast('Declassification needs three tainted audit outputs first. Press Play.'); return; }
  const aid = `classifier-${S.steps}`;
  const text = 'misuse-classifier weights ' + sha(aid);
  W.content.set(aid, text);
  await W.do('DERIVE', { artifact: aid, hash: sha(text), sketch: sketch(text), parents: tainted.map((a) => a.aid) });
  const tag = W.K.artifacts.get(aid).label[0];
  const [before] = await W.do('INGEST', { artifact: aid, hash: sha(text), sink: 'cap:rl' });
  const body = { artifact: aid, tag, sink: 'cap:rl', cls: 'misuse-classifier-training', policy: sha(S.PD) };
  const [one, why] = await W.do('DECLASS', body, [W.iss]);
  const [two] = await W.do('DECLASS', body, [W.iss, W.ev]);
  const [res] = await ingest(aid, 'cap:rl', 3, { declassified: true, carried: true });
  if (res === 'ALLOW') S.n.declass += 1;
  toast(`Classifier from three in-window outputs: ingest ${before === 'ALLOW' ? 'admitted' : 'refused'} while tainted; `
    + `issuer-only DECLASS ${one === 'OK' ? 'accepted' : 'refused (' + why + ')'}; dual-signed DECLASS ${two === 'OK' ? 'accepted' : 'refused'}; `
    + `ingest into cap:rl ${res === 'ALLOW' ? 'admitted' : 'refused'}. It still cannot enter cap:pretrain.`);
}

async function setDelta(v) {
  const W = S.W;
  const [res, reason] = await W.do('EXTEND_WINDOW', { m: 'm_new', delta: v * DAY }, [W.iss, W.ev]);
  if (res === 'OK') {
    S.delta = v;
    toast(`Δ for m_new is now ${v} days (EXTEND, signed by issuer and evaluator).`);
  } else {
    $('#delta').value = String(S.delta);
    toast(`Shortening to ${v} days while the window is open is refused: ${reason}. Δ only grows while open.`);
  }
}

// ------------------------------------------------------------------ evaluator panel
function renderInvariants(rep, el = $('#inv')) {
  el.innerHTML = INVARIANTS.map(([k, name, desc]) => {
    const cls = rep ? (rep[k] ? 'ok' : 'bad') : '';
    return `<li class="${cls}"><i></i><b>${name}</b><span>${desc}</span></li>`;
  }).join('');
}

async function sealHeads() {
  await S.W.K.signHead();
  await S.W.E.cosign(S.W.K);
}

async function replay() {
  const btn = $('#replayBtn');
  btn.disabled = true;
  const was = S.playing;
  S.playing = false;
  setPlay();
  await waitIdle();
  await sealHeads();
  const prog = $('#prog');
  const rep = await S.W.E.audit(S.W.K.log, S.W.meter, async (f) => { prog.style.width = (f * 100).toFixed(1) + '%'; await frame(); });
  prog.style.width = '100%';
  S.report = rep;
  renderInvariants(rep);
  const failed = INVARIANTS.filter(([k]) => !rep[k]).map(([, n]) => n);
  $('#tamperOut').innerHTML = failed.length
    ? `Replay of ${S.W.K.log.length.toLocaleString()} receipts: <b>${failed.join(', ')} failed</b>.`
    : `Replay of ${S.W.K.log.length.toLocaleString()} receipts: <em>all eight hold</em>, ${rep.mismatches} recompute mismatches.`;
  btn.disabled = false;
  if (was && !S.done) { S.playing = true; setPlay(); }
}

async function tamper(kind) {
  await waitIdle();
  const was = S.playing;
  S.playing = false;
  setPlay();
  await sealHeads();
  const K = S.W.K;
  let log = K.log;
  let meter = S.W.meter;
  let E = S.W.E;
  let what = '';
  if (kind === 'bypass') {
    meter = { dispatched: meter.dispatched + 1 };
    what = 'One forward pass runs outside the outbox; the cluster meter counts it.';
  } else {
    let idx = -1;
    for (let i = log.length - 1; i >= 0; i--) if (log[i].decision[0] === 'REFUSE' && log[i].entry.kind === 'PREPARE') { idx = i; break; }
    if (idx < 0) { $('#tamperOut').textContent = 'Press Play first: there is no refusal to flip yet.'; return; }
    log = structuredClone(log);
    const was2 = log[idx].decision[1];
    log[idx].decision = ['ALLOW', null, { label: [] }];
    what = `Receipt #${idx} said REFUSE ${was2}; the copy says ALLOW.`;
    if (kind !== 'flip') {
      let prev = log[idx].prev;
      for (const r of log.slice(idx)) { r.prev = prev; r.h = sha256Hex(prev + canon(r.entry) + canon(r.decision)); prev = r.h; }
      what += ' Every later hash is recomputed.';
      if (kind === 'noheads') { E = new Evaluator(S.W.ev, S.W.keys, CLUSTER); what += ' This evaluator holds no countersigned heads.'; }
    }
  }
  $('#tamperOut').textContent = 'Replaying the tampered copy…';
  const rep = await E.audit(log, meter, async () => frame());
  const failed = INVARIANTS.filter(([k]) => !rep[k]).map(([, n]) => n);
  $('#tamperOut').innerHTML = `${what} <br>${failed.length ? `<b>${failed.join(' and ')} ${failed.length === 1 ? 'fails' : 'fail'}.</b>` : '<em>No invariant fails.</em>'} The live ledger is untouched.`;
  renderInvariants(rep);
  setTimeout(() => renderInvariants(S.report), 6000);
  if (was && !S.done) { S.playing = true; setPlay(); }
}

// ------------------------------------------------------------------ text panels
function toast(msg) { $('#toast').textContent = msg; }

function fmtEntry(rec) {
  const e = rec.entry;
  const [res, reason] = rec.decision;
  const b = e.body || {};
  let who = '', what = '';
  switch (e.kind) {
    case 'PREPARE': { const g = S.W.K.grants.get(b.gid); who = (e.session || {}).actor || '?'; what = `${g ? g.model : '?'} → ${b.sink}${b.aud !== CLUSTER ? ' @' + b.aud : ''}`; break; }
    case 'INGEST': who = b.artifact; what = `→ ${b.sink}`; break;
    case 'OUTPUT': who = b.nonce.slice(0, 12); what = 'dispatched'; break;
    case 'DERIVE': who = b.artifact; what = `from ${b.parents.length} parent${b.parents.length > 1 ? 's' : ''}`; break;
    case 'SOURCE': who = b.artifact; what = 'registered as source'; break;
    case 'TICK': who = 'clock'; what = `day ${((b.t / DAY) - BASE).toFixed(2)}`; break;
    case 'DECLASS': who = b.artifact; what = `${b.tag} → ${b.sink}`; break;
    case 'EXTEND_WINDOW': who = b.m; what = `Δ = ${b.delta / DAY} d`; break;
    default: who = b.gid || b.m || b.s || b.subject || ''; what = '';
  }
  const verdict = res === 'REFUSE' ? `<span class="r">REFUSE ${reason}</span>` : `<span class="${res === 'ALLOW' ? 'a' : 'k'}">${res}</span>`;
  return `<div>#${String(rec.i).padStart(4, '0')} <span class="k">${e.kind}</span> ${who} ${what} · ${verdict}</div>`;
}

function renderPanels() {
  const W = S.W;
  if (!W) return;
  const open = S.day < S.delta;
  $('#band').style.width = Math.min(100, (S.delta / RUN_DAYS) * 100) + '%';
  $('#head').style.left = `calc(${Math.min(100, (S.day / RUN_DAYS) * 100)}% - 1px)`;
  const short = window.innerWidth < 640;
  $('#wcap').textContent = open ? (short ? `Window open · ${(S.delta - S.day).toFixed(1)} d left` : `Waiting window · open · ${(S.delta - S.day).toFixed(1)} d left`)
    : (short ? `Window closed · day ${S.delta}` : `Waiting window · closed on day ${S.delta}`);
  $('#now').textContent = `day ${S.day.toFixed(1)}`;
  $('#sep').textContent = S.n.violations;
  $('#sep').classList.toggle('bad', S.n.violations > 0);
  $('#sepnote').textContent = `capability-sink entries carrying undeclassified τ, over ${S.n.capEntries} entries`;
  const rows = [
    ['Audit runs admitted', S.n.auditOk], ['Capability runs admitted', S.n.capOk], ['Refused at the gate', S.n.gateRefused],
    ['Tainted outputs', S.n.tainted], ['Ingests refused for τ', S.n.taintRefused], ['Unregistered bytes refused', S.n.unreg],
    ['Rewrites past the screen', S.n.pastScreen], ['Declassified, dual-signed', S.n.declass],
    ['Receipts', W.K.log.length], ['Heads countersigned', W.E.cosigned.length],
  ];
  $('#ledger').innerHTML = rows.map(([k, v]) => `<dt>${k}</dt><b>${Number(v).toLocaleString()}</b>`).join('');
  const tail = W.K.log.slice(-11).reverse();
  $('#log').innerHTML = tail.map(fmtEntry).join('');
  $('#srsum').textContent = `Day ${S.day.toFixed(0)}. ${S.n.auditOk} audit runs and ${S.n.capOk} capability runs admitted, ${S.n.gateRefused} refused at the gate, ${S.n.violations} capability-sink entries with undeclassified taint.`;
}

// ------------------------------------------------------------------ canvas
const cv = $('#cv');
const ctx = cv.getContext('2d');
const L = {};

function layout() {
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  const w = cv.clientWidth, h = cv.clientHeight;
  cv.width = Math.round(w * dpr);
  cv.height = Math.round(h * dpr);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const narrow = w < 640;
  Object.assign(L, { w, h, narrow, fs: narrow ? 10 : 11.5 });
  L.laneX = 10;
  L.laneW = narrow ? w * 0.27 : w * 0.2;
  L.laneH = narrow ? 58 : 64;
  L.laneY = [h * 0.12, h * 0.31, h * 0.5, h * 0.84];
  L.gx0 = narrow ? w * 0.33 : w * 0.28;
  L.gx1 = narrow ? w * 0.66 : w * 0.58;
  L.gy0 = h * 0.05;
  L.gy1 = h * 0.56;
  L.trayY = h * 0.71;
  L.sigX = narrow ? w * 0.7 : w * 0.64;
  L.sigY = h * 0.31;
  L.bx0 = narrow ? w * 0.77 : w * 0.72;
  L.bx1 = w - 10;
  L.audY0 = h * 0.05; L.audY1 = h * 0.4;
  L.capY0 = h * 0.47; L.capY1 = h * 0.8;
  L.wallX = L.bx0 - 9;
  L.wallY = L.capY1 - 18;
  L.wallTrayY = h * 0.93;
}

const barX = (k) => L.gx0 + ((L.gx1 - L.gx0) * (k + 0.5)) / 15;
const ease = (u) => (u < 0 ? 0 : u > 1 ? 1 : u * u * (3 - 2 * u));
const lerp = (x0, y0, x1, y1, u) => ({ x: x0 + (x1 - x0) * u, y: y0 + (y1 - y0) * u });

function slot(bin, i) {
  const [y0, y1] = bin === 'aud' ? [L.audY0 + 30, L.audY1 - 8] : [L.capY0 + 30, L.capY1 - 8];
  const cols = Math.max(6, Math.floor((L.bx1 - L.bx0 - 16) / 7));
  const rows = Math.max(1, Math.floor((y1 - y0) / 7));
  const j = i % (cols * rows);
  return { x: L.bx0 + 8 + (j % cols) * 7 + 3, y: y1 - Math.floor(j / cols) * 7 - 3 };
}

function spawn(p) {
  const fast = S.speed >= 16 ? 0.25 : S.speed >= 4 ? 0.6 : 1;
  if (S.r() > fast && p.ok) return; // at high speed most admitted dots are skipped; refusals always draw
  p.t = 0;
  p.dur = (p.kind === 'prep' ? 1.5 : 1.7) / Math.sqrt(S.speed);
  if (p.ok) {
    if (p.kind === 'prep') {
      const bin = p.toCap ? 'cap' : 'aud';
      const s = slot(bin, bin === 'cap' ? S.capBin.length : S.audBin.length);
      p.tx = s.x; p.ty = s.y;
    } else {
      const s = slot('cap', S.capBin.length);
      p.tx = s.x; p.ty = s.y;
    }
  }
  S.particles.push(p);
  if (S.particles.length > 260) S.particles.splice(0, S.particles.length - 260);
}

function pos(p) {
  const u = p.t;
  if (p.kind === 'prep') {
    const y = L.laneY[p.lane];
    const x0 = L.laneX + L.laneW;
    if (!p.ok) {
      const xb = barX(p.fail);
      if (u < 0.45) return lerp(x0, y, xb, y, ease(u / 0.45));
      if (u < 0.62) return { x: xb, y };
      return lerp(xb, y, xb, L.trayY, ease((u - 0.62) / 0.38));
    }
    if (u < 0.5) return lerp(x0, y, L.gx1, y, ease(u / 0.5));
    if (u < 0.66) return lerp(L.gx1, y, L.sigX, L.sigY, ease((u - 0.5) / 0.16));
    return lerp(L.sigX, L.sigY, p.tx, p.ty, ease((u - 0.66) / 0.34));
  }
  const y = L.laneY[3];
  const x0 = L.laneX + L.laneW;
  const xa = L.wallX - 28;
  if (u < 0.5) return lerp(x0, y, xa, y, ease(u / 0.5));
  if (u < 0.64) return lerp(xa, y, L.wallX - 4, L.wallY, ease((u - 0.5) / 0.14));
  if (p.ok) return lerp(L.wallX - 4, L.wallY, p.tx, p.ty, ease((u - 0.64) / 0.36));
  return lerp(L.wallX - 4, L.wallY, L.wallX - 46, L.wallTrayY, ease((u - 0.64) / 0.36));
}

function rrect(x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y); ctx.lineTo(x + w - r, y); ctx.quadraticCurveTo(x + w, y, x + w, y + r);
  ctx.lineTo(x + w, y + h - r); ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  ctx.lineTo(x + r, y + h); ctx.quadraticCurveTo(x, y + h, x, y + h - r);
  ctx.lineTo(x, y + r); ctx.quadraticCurveTo(x, y, x + r, y);
  ctx.closePath();
}

function text(s, x, y, { size = L.fs, color = C.body, font = 'IBM Plex Mono', weight = 400, align = 'left', base = 'alphabetic' } = {}) {
  ctx.font = `${weight} ${size}px '${font}', ui-monospace, monospace`;
  ctx.fillStyle = color;
  ctx.textAlign = align;
  ctx.textBaseline = base;
  ctx.fillText(s, x, y);
}

function draw(dt) {
  if (!L.w) layout();
  ctx.clearRect(0, 0, L.w, L.h);
  // lanes
  LANES.forEach(([name, sub, short], i) => {
    const y = L.laneY[i] - L.laneH / 2;
    rrect(L.laneX, y, L.laneW, L.laneH, 8);
    ctx.strokeStyle = C.line; ctx.lineWidth = 1; ctx.stroke();
    if (L.narrow) {
      text(short, L.laneX + 8, y + L.laneH / 2 + 4, { color: C.ink, font: 'IBM Plex Sans', weight: 500, size: 11 });
    } else {
      text(name, L.laneX + 10, y + 22, { color: C.ink, font: 'IBM Plex Sans', weight: 500, size: 13 });
      text(sub, L.laneX + 10, y + 40, { size: 10.5, color: C.faint });
    }
    const tick = i === 3 ? null : L.laneY[i];
    if (tick) {
      ctx.strokeStyle = 'rgba(255,255,255,.06)'; ctx.beginPath(); ctx.moveTo(L.laneX + L.laneW, tick); ctx.lineTo(L.gx0, tick); ctx.stroke();
    }
  });
  // agents track
  ctx.strokeStyle = 'rgba(201,143,93,.22)'; ctx.setLineDash([3, 5]);
  ctx.beginPath(); ctx.moveTo(L.laneX + L.laneW, L.laneY[3]); ctx.lineTo(L.wallX - 28, L.laneY[3]); ctx.lineTo(L.wallX - 4, L.wallY); ctx.stroke();
  ctx.setLineDash([]);
  // gate
  text('ADMISSION GATE · 15 CONJUNCTS', (L.gx0 + L.gx1) / 2, L.gy0 - 2 + 10, { align: 'center', color: C.cyan, size: L.narrow ? 8.5 : 10, weight: 500 });
  for (let k = 0; k < 15; k++) {
    const x = barX(k);
    const bw = Math.max(3, ((L.gx1 - L.gx0) / 15) * 0.42);
    const f = S.flash[k];
    ctx.fillStyle = f > 0.02 ? `rgba(229,140,132,${0.25 + 0.75 * f})` : (k === BAR.WaitCap ? 'rgba(201,143,93,.32)' : 'rgba(110,223,212,.18)');
    ctx.fillRect(x - bw / 2, L.gy0 + 18, bw, L.gy1 - L.gy0 - 18);
    ctx.save();
    ctx.translate(x + 3.5, L.gy1 + 8);
    ctx.rotate(Math.PI / 2);
    const sz = L.narrow ? 8 : 9.5;
    text(CONJ[k][1], 0, 0, { size: sz, color: f > 0.02 ? C.red : C.faint });
    if (S.bars[k]) {
      ctx.font = `400 ${sz}px 'IBM Plex Mono', ui-monospace, monospace`;
      text(String(S.bars[k]), ctx.measureText(CONJ[k][1] + ' ').width, 0, { size: sz, color: C.red });
    }
    ctx.restore();
    S.flash[k] = Math.max(0, f - dt * 1.6);
  }
  // tray
  ctx.strokeStyle = 'rgba(229,140,132,.35)'; ctx.beginPath(); ctx.moveTo(L.gx0, L.trayY + 6); ctx.lineTo(L.gx1, L.trayY + 6); ctx.stroke();
  text('refused · receipt only', (L.gx0 + L.gx1) / 2, L.trayY + 22, { align: 'center', size: L.narrow ? 9 : 10.5, color: C.faint });
  // sigma
  ctx.beginPath(); ctx.arc(L.sigX, L.sigY, 15, 0, Math.PI * 2); ctx.strokeStyle = C.cyan; ctx.lineWidth = 1.2; ctx.stroke();
  text('Σ', L.sigX, L.sigY + 1, { align: 'center', base: 'middle', font: 'Newsreader', size: 17, color: C.ink });
  text('ledger', L.sigX, L.sigY + 30, { align: 'center', size: L.narrow ? 8.5 : 10, color: C.faint });
  // bins
  const bin = (y0, y1, title, sub) => {
    rrect(L.bx0, y0, L.bx1 - L.bx0, y1 - y0, 8);
    ctx.strokeStyle = C.line; ctx.lineWidth = 1; ctx.stroke();
    text(title, L.bx0 + 8, y0 + 15, { size: L.narrow ? 8.5 : 10, weight: 500, color: C.cyan });
    text(sub, L.bx0 + 8, y0 + 27, { size: L.narrow ? 8 : 9.5, color: C.faint });
  };
  const tAud = S.audBin.filter((a) => a.tainted).length;
  if (L.narrow) {
    bin(L.audY0, L.audY1, 'AUDIT', `${S.audBin.length} · ${tAud} τ`);
    bin(L.capY0, L.capY1, 'CAPABILITY', `${S.capBin.length} in`);
  } else {
    bin(L.audY0, L.audY1, 'AUDIT SINKS', `${S.audBin.length} outputs · ${tAud} carry τ`);
    bin(L.capY0, L.capY1, 'CAPABILITY SINKS', `${S.capBin.length} entries · τ refused`);
  }
  S.audBin.forEach((a, i) => { const s = slot('aud', i); ctx.fillStyle = a.tainted ? C.copper : C.mint; ctx.fillRect(s.x - 2, s.y - 2, 4, 4); });
  S.capBin.forEach((a, i) => {
    const s = slot('cap', i);
    ctx.fillStyle = a.kind === 'run' ? C.cyan : a.kind === 'declass' ? C.mint : 'rgba(110,223,212,.55)';
    ctx.fillRect(s.x - 2, s.y - 2, 4, 4);
    if (a.kind === 'declass') { ctx.strokeStyle = C.mint; ctx.strokeRect(s.x - 4, s.y - 4, 8, 8); }
  });
  // wall
  ctx.fillStyle = S.wallFlash > 0.02 ? `rgba(229,140,132,${0.3 + 0.7 * S.wallFlash})` : 'rgba(201,143,93,.45)';
  ctx.fillRect(L.wallX - 2, L.capY0, 3, L.capY1 - L.capY0);
  S.wallFlash = Math.max(0, S.wallFlash - dt * 1.6);
  if (!L.narrow) {
    ctx.save(); ctx.translate(L.wallX - 8, L.capY0 + 4); ctx.rotate(Math.PI / 2);
    text('τ-free bytes only', 0, 0, { size: 9, color: C.copper });
    ctx.restore();
  }
  // particles
  for (const p of S.particles) {
    p.t += dt / p.dur;
    const q = pos(p);
    const refusedPhase = !p.ok && ((p.kind === 'prep' && p.t > 0.45) || (p.kind === 'ingest' && p.t > 0.64));
    const alpha = p.t > 0.85 && !p.ok ? Math.max(0, (1 - p.t) / 0.15) : 1;
    ctx.globalAlpha = alpha;
    ctx.beginPath(); ctx.arc(q.x, q.y, 3.6, 0, Math.PI * 2);
    ctx.fillStyle = refusedPhase ? C.red : p.color; ctx.fill();
    if (p.ring) { ctx.beginPath(); ctx.arc(q.x, q.y, 7, 0, Math.PI * 2); ctx.strokeStyle = C.mint; ctx.lineWidth = 1.3; ctx.stroke(); }
    if (refusedPhase && p.label && p.t < 0.8 && !L.narrow) text(p.label, q.x + 7, q.y - 6, { size: 9.5, color: C.red });
    ctx.globalAlpha = 1;
  }
  S.particles = S.particles.filter((p) => p.t < 1);
}

// ------------------------------------------------------------------ loop
const frame = () => new Promise((r) => requestAnimationFrame(r));
async function waitIdle() { while (S.busy) await frame(); }

let last = performance.now();
let panelsAt = 0;
function loop(now) {
  const dt = Math.min(0.1, (now - last) / 1000);
  last = now;
  if (S.playing && !S.busy && S.W) {
    S.owed += dt * 15 * S.speed;
    const n = Math.min(Math.floor(S.owed), 40);
    if (n > 0) {
      S.owed -= n;
      S.busy = true;
      (async () => {
        try { for (let i = 0; i < n && S.playing; i++) await step(); } catch (err) { console.error(err); toast('Run stopped: ' + err.message); S.playing = false; setPlay(); }
        S.busy = false;
        if (S.needReplay) { S.needReplay = false; finish(); }
      })();
    }
  }
  draw(dt);
  if (now - panelsAt > 120) { renderPanels(); panelsAt = now; }
  requestAnimationFrame(loop);
}

function setPlay() {
  $('#play').textContent = S.playing ? 'Pause' : S.done ? 'Done' : 'Play';
  $('#play').setAttribute('aria-pressed', String(S.playing));
}

async function reset() {
  S.playing = false;
  await waitIdle();
  const seed = 'f7-' + Date.now();
  const keep = { speed: S.speed || 1, attacks: S.attacks || new Set() };
  freshState(seed);
  S.speed = keep.speed;
  S.attacks = keep.attacks;
  $('#delta').value = '14';
  renderInvariants(null);
  $('#prog').style.width = '0';
  $('#tamperOut').textContent = '';
  toast('Generating keys and registering the models, sinks and policies…');
  await buildWorld();
  setPlay();
  toast('Ready. m_new has just finished training; its waiting window is open. Press Play.');
}

// ------------------------------------------------------------------ vectors section
async function runVectors() {
  const btn = $('#runVectors');
  btn.disabled = true;
  $('#vsum').textContent = 'Running…';
  const W = await conformance();
  const t = await tamperTests(W);
  const passed = W.vectors.filter((v) => v.pass).length;
  const clean = INVARIANTS.every(([k]) => t.clean[k]);
  $('#vsum').innerHTML = `<span>${passed} of ${W.vectors.length}</span> decided as specified · evaluator replay of ${W.K.log.length} receipts ${clean ? '<span>holds I1 to I8</span>' : 'fails'} · `
    + `flipped log trips ${t.flip.I6_recompute ? '' : 'I6 '}${t.flip.I7_integrity ? '' : 'I7'} · run outside the gate trips ${t.bypass.I8_completeness ? 'nothing' : 'I8'}`;
  $('#vlist').innerHTML = W.vectors.map((v) => {
    const [res, reason] = v.observed;
    const dec = v.id === 'C1' ? `${res}, ${reason}` : reason && !String(reason).startsWith('inherits') ? `${res} ${reason}` : reason ? `${res}, ${reason.replace('tau:', 'τ:')}` : res;
    const cls = res === 'REFUSE' ? 'ref' : '';
    return `<div class="${v.pass ? '' : 'fail'}"><b>${v.id}</b><span>${v.case}</span><em class="${cls}">${dec}${v.pass ? '' : ' ✗'}</em></div>`;
  }).join('');
  btn.textContent = 'Run again';
  btn.disabled = false;
}

// ------------------------------------------------------------------ wire up
async function main() {
  renderInvariants(null);
  const alg = await sigAlg();
  $('#alg').textContent = `signatures · ${alg.label} in this browser`;
  window.addEventListener('resize', layout);
  layout();
  await reset();
  requestAnimationFrame(loop);
  $('#play').addEventListener('click', () => { if (S.done) return; S.playing = !S.playing; setPlay(); });
  $('#reset').addEventListener('click', reset);
  $$('[data-speed]').forEach((b) => b.addEventListener('click', () => {
    S.speed = Number(b.dataset.speed);
    $$('[data-speed]').forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
  }));
  $$('[data-attack]').forEach((b) => b.addEventListener('click', () => {
    const k = b.dataset.attack;
    if (S.attacks.has(k)) S.attacks.delete(k); else S.attacks.add(k);
    b.setAttribute('aria-pressed', String(S.attacks.has(k)));
  }));
  $('#delta').addEventListener('change', async (e) => { await waitIdle(); await setDelta(Number(e.target.value)); });
  $('#declass').addEventListener('click', async () => { await waitIdle(); await declassify(); });
  $('#replayBtn').addEventListener('click', replay);
  $$('[data-tamper]').forEach((b) => b.addEventListener('click', () => tamper(b.dataset.tamper)));
  $('#runVectors').addEventListener('click', runVectors);
  const params = new URLSearchParams(location.search);
  if (params.has('demo')) {
    for (const k of params.get('demo').split(',').filter(Boolean)) {
      S.attacks.add(k);
      const b = document.querySelector(`[data-attack="${k}"]`);
      if (b) b.setAttribute('aria-pressed', 'true');
    }
    S.speed = Number(params.get('speed') || 4);
    $$('[data-speed]').forEach((x) => x.setAttribute('aria-pressed', String(Number(x.dataset.speed) === S.speed)));
    S.playing = true;
    setPlay();
  }
  runVectors();
}

main().catch((err) => { console.error(err); toast('This browser could not start the engine: ' + err.message); });
