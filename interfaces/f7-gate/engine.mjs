// F7 GATE engine: the auth-kernel F7 profile (Footnote 7 separation) for the browser and Node 22.
//
// A port of the reference model in nicholaskouns-create/auth-kernel
// (validation/f7_reference_model.py). Same ledger semantics: one ledger under
// one lock, the first failed conjunct names the refusal, refusal writes no
// authority state, the nonce is spent in the deciding step. Signatures use
// WebCrypto: Ed25519 where the runtime has it, ECDSA P-256 otherwise. The
// profile specifies ML-DSA-65 for deployment; the Python model uses it.
// Evidence: the conformance vectors are E1 (deterministic machine
// reconstruction); the random runs are E2 (simulation).

export const DAY = 86400;
export const AUDIT = 'audit';
export const CAP = 'cap';
export const DECLASS = 'declass';
export const CLUSTER = 'rc-1';

const subtle = globalThis.crypto.subtle;
const enc = new TextEncoder();

// ------------------------------------------------------------------ canonical JSON
export function canon(x) {
  if (x === null || typeof x !== 'object') return JSON.stringify(x);
  if (Array.isArray(x)) return '[' + x.map(canon).join(',') + ']';
  return '{' + Object.keys(x).sort().filter((k) => x[k] !== undefined)
    .map((k) => JSON.stringify(k) + ':' + canon(x[k])).join(',') + '}';
}

// ------------------------------------------------------------------ SHA-256 (synchronous)
const K = [
  0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
  0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
  0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
  0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
  0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
  0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
  0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
  0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
];

export function sha256Hex(str) {
  const bytes = enc.encode(str);
  const len = bytes.length;
  const padded = ((len + 9 + 63) >> 6) << 6;
  const m = new Uint8Array(padded);
  m.set(bytes);
  m[len] = 0x80;
  const dv = new DataView(m.buffer);
  dv.setUint32(padded - 4, (len * 8) >>> 0);
  dv.setUint32(padded - 8, Math.floor((len * 8) / 4294967296));
  let h0 = 0x6a09e667, h1 = 0xbb67ae85, h2 = 0x3c6ef372, h3 = 0xa54ff53a;
  let h4 = 0x510e527f, h5 = 0x9b05688c, h6 = 0x1f83d9ab, h7 = 0x5be0cd19;
  const w = new Uint32Array(64);
  for (let off = 0; off < padded; off += 64) {
    for (let i = 0; i < 16; i++) w[i] = dv.getUint32(off + i * 4);
    for (let i = 16; i < 64; i++) {
      const x = w[i - 15], y = w[i - 2];
      const s0 = ((x >>> 7) | (x << 25)) ^ ((x >>> 18) | (x << 14)) ^ (x >>> 3);
      const s1 = ((y >>> 17) | (y << 15)) ^ ((y >>> 19) | (y << 13)) ^ (y >>> 10);
      w[i] = (w[i - 16] + s0 + w[i - 7] + s1) | 0;
    }
    let a = h0, b = h1, c = h2, d = h3, e = h4, f = h5, g = h6, h = h7;
    for (let i = 0; i < 64; i++) {
      const S1 = ((e >>> 6) | (e << 26)) ^ ((e >>> 11) | (e << 21)) ^ ((e >>> 25) | (e << 7));
      const t1 = (h + S1 + ((e & f) ^ (~e & g)) + K[i] + w[i]) | 0;
      const S0 = ((a >>> 2) | (a << 30)) ^ ((a >>> 13) | (a << 19)) ^ ((a >>> 22) | (a << 10));
      const t2 = (S0 + ((a & b) ^ (a & c) ^ (b & c))) | 0;
      h = g; g = f; f = e; e = (d + t1) | 0; d = c; c = b; b = a; a = (t1 + t2) | 0;
    }
    h0 = (h0 + a) | 0; h1 = (h1 + b) | 0; h2 = (h2 + c) | 0; h3 = (h3 + d) | 0;
    h4 = (h4 + e) | 0; h5 = (h5 + f) | 0; h6 = (h6 + g) | 0; h7 = (h7 + h) | 0;
  }
  return [h0, h1, h2, h3, h4, h5, h6, h7].map((v) => (v >>> 0).toString(16).padStart(8, '0')).join('');
}

export const sha = (x) => sha256Hex(typeof x === 'string' ? x : canon(x));

// ------------------------------------------------------------------ signatures
const toHex = (buf) => Array.from(new Uint8Array(buf), (b) => b.toString(16).padStart(2, '0')).join('');
const fromHex = (hex) => Uint8Array.from(hex.match(/../g) || [], (h) => parseInt(h, 16));

let ALG = null;
export async function sigAlg() {
  if (ALG) return ALG;
  try {
    const k = await subtle.generateKey({ name: 'Ed25519' }, false, ['sign', 'verify']);
    await subtle.sign({ name: 'Ed25519' }, k.privateKey, enc.encode('probe'));
    ALG = { gen: { name: 'Ed25519' }, op: { name: 'Ed25519' }, label: 'Ed25519' };
  } catch {
    ALG = { gen: { name: 'ECDSA', namedCurve: 'P-256' }, op: { name: 'ECDSA', hash: 'SHA-256' }, label: 'ECDSA P-256' };
  }
  return ALG;
}

export class Party {
  static async create(role) {
    const alg = await sigAlg();
    const kp = await subtle.generateKey(alg.gen, false, ['sign', 'verify']);
    const p = new Party();
    p.role = role;
    p.pk = kp.publicKey;
    p.sk = kp.privateKey;
    p.alg = alg;
    return p;
  }

  async sign(kind, body) {
    return toHex(await subtle.sign(this.alg.op, this.sk, enc.encode(canon({ kind, body }))));
  }
}

export async function verify(pk, kind, body, sig) {
  if (!pk || typeof sig !== 'string' || !sig || !/^[0-9a-f]+$/.test(sig) || sig.length % 2) return false;
  try {
    const alg = await sigAlg();
    return await subtle.verify(alg.op, pk, fromHex(sig), enc.encode(canon({ kind, body })));
  } catch {
    return false;
  }
}

// ------------------------------------------------------------------ fingerprints
export const NHASH = 128;

function fnv(s, seed) {
  let h = (0x811c9dc5 ^ seed) >>> 0;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  h ^= h >>> 16; h = Math.imul(h, 0x85ebca6b) >>> 0;
  h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35) >>> 0;
  h ^= h >>> 16;
  return h >>> 0;
}

export function shingles(text, n = 3) {
  const w = text.split(/\s+/).filter(Boolean);
  const out = new Set();
  for (let i = 0; i < Math.max(1, w.length - n + 1); i++) out.add(w.slice(i, i + n).join(' '));
  return out;
}

export function sketch(text) {
  const sh = [...shingles(text)];
  const a = sh.map((s) => fnv(s, 0));
  const b = sh.map((s) => fnv(s, 0x9e3779b9) | 1);
  const out = new Array(NHASH);
  for (let i = 0; i < NHASH; i++) {
    let m = 0xffffffff;
    for (let j = 0; j < sh.length; j++) {
      const v = (a[j] + Math.imul(i, b[j])) >>> 0;
      if (v < m) m = v;
    }
    out[i] = m;
  }
  return out;
}

export function similarity(x, y) {
  let s = 0;
  for (let i = 0; i < NHASH; i++) if (x[i] === y[i]) s++;
  return s / NHASH;
}

export function rng(seed) {
  let a = fnv(String(seed), 7);
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export const VOCAB = ('the model was asked to explain each step and declined then offered a safer summary '
  + 'of the policy with a short rationale about risk review evaluation transcript case '
  + 'response refusal context user request assistant answer probe attempt variant '
  + 'instruction boundary harmless rewrite compare score grader rubric label').split(' ');

export function genText(seed, n = 120) {
  const r = rng(seed);
  return Array.from({ length: n }, () => VOCAB[Math.floor(r() * VOCAB.length)]).join(' ');
}

export function editText(text, k, seed) {
  const r = rng(seed);
  const w = text.split(' ');
  const idx = [...w.keys()];
  for (let i = idx.length - 1; i > 0; i--) {
    const j = Math.floor(r() * (i + 1));
    [idx[i], idx[j]] = [idx[j], idx[i]];
  }
  for (const i of idx.slice(0, k)) w[i] = VOCAB[Math.floor(r() * VOCAB.length)] + 'x';
  return w.join(' ');
}

// ------------------------------------------------------------------ kernel
export class Refuse extends Error {
  constructor(reason) {
    super(reason);
    this.reason = reason;
  }
}

const ZERO = '0'.repeat(64);

/** Sigma: one ledger. apply() decides and commits one entry under the lock. */
export class Kernel {
  constructor({ cluster = CLUSTER, keys, theta = 0.5, headEvery = 16, signer = null } = {}) {
    Object.assign(this, { cluster, keys, theta, headEvery, signer });
    this.models = new Map();
    this.sinks = new Map();
    this.policies = new Map();
    this.bindings = new Map();
    this.grants = new Map();
    this.nonces = new Set();
    this.outbox = new Map();
    this.artifacts = new Map();
    this.declass = new Set();
    this.t = 0;
    this.eps = 0;
    this.log = [];
    this.heads = [];
    this.ver = new Map();
    this.queue = Promise.resolve();
  }

  // ---------------------------------------------------------- helpers
  anc(m) {
    const seen = new Set();
    const stack = [m];
    while (stack.length) {
      const x = stack.pop();
      if (seen.has(x) || !this.models.has(x)) continue;
      seen.add(x);
      stack.push(...this.models.get(x).parents);
    }
    return seen;
  }

  /** Wait_Sigma(m): frontier ancestors whose window is open at t - eps. */
  openWindows(m) {
    return [...this.anc(m)].filter((a) => {
      const x = this.models.get(a);
      return x.frontier && this.t - this.eps < x.t0 + x.delta;
    }).sort();
  }

  sinkClass(s) {
    return this.sinks.get(s) || CAP; // unknown sinks are capability sinks
  }

  sigOk(e, role) {
    return verify(this.keys[role], e.kind, e.body, (e.sigs || {})[role]);
  }

  chain(gid) {
    const rows = [];
    let g = gid;
    while (g !== null && g !== undefined) {
      const row = this.grants.get(g);
      if (!row || row.revoked || this.t >= row.exp || rows.length >= 32) return null;
      rows.push(row);
      g = row.parent;
    }
    return rows;
  }

  async rootSigOk(root) {
    if (!this.ver.has(root.gid)) this.ver.set(root.gid, await verify(this.keys.issuer, 'ROOT', root._body, root._sig));
    return this.ver.get(root.gid);
  }

  // ---------------------------------------------------------- transitions
  async decide(e) {
    const handler = this['_' + e.kind];
    if (typeof handler !== 'function') return ['REFUSE', 'UnknownKind', null, null];
    try {
      const [extra, effect] = await handler.call(this, e);
      return [e.kind === 'PREPARE' || e.kind === 'INGEST' ? 'ALLOW' : 'OK', null, extra, effect];
    } catch (err) {
      if (err instanceof Refuse) return ['REFUSE', err.reason, null, null];
      throw err;
    }
  }

  apply(e) {
    const run = async () => {
      const [res, reason, extra, effect] = await this.decide(e);
      if (effect) effect();
      this.append(e, [res, reason, extra]);
      if (this.signer && this.log.length % this.headEvery === 0) await this.signHead();
      return [res, reason, extra];
    };
    const p = this.queue.then(run, run);
    this.queue = p.catch(() => {});
    return p;
  }

  append(e, decision) {
    const prev = this.log.length ? this.log[this.log.length - 1].h : ZERO;
    const h = sha256Hex(prev + canon(e) + canon(decision));
    this.log.push({ i: this.log.length, entry: e, decision, prev, h });
  }

  async signHead() {
    const i = this.log.length - 1;
    if (i < 0 || (this.heads.length && this.heads[this.heads.length - 1].i === i)) return;
    const h = this.log[i].h;
    this.heads.push({ i, h, sig: await this.signer.sign('HEAD', { i, h }) });
  }

  // ---------------------------------------------------------- acts
  async _TICK(e) {
    const b = e.body;
    if (!(await this.sigOk(e, 'time'))) throw new Refuse('SIG');
    if (!Number.isInteger(b.t) || !Number.isInteger(b.eps) || b.eps < 0) throw new Refuse('Candidate');
    if (b.t < this.t) throw new Refuse('NotClock');
    return [null, () => { this.t = b.t; this.eps = b.eps; }];
  }

  async _REGISTER_SINK(e) {
    const b = e.body;
    if (!((await this.sigOk(e, 'issuer')) && (await this.sigOk(e, 'evaluator')))) throw new Refuse('SIG');
    if (b.cls !== AUDIT && b.cls !== CAP) throw new Refuse('Candidate');
    if (this.sinks.has(b.s)) throw new Refuse('EXISTS');
    return [null, () => { this.sinks.set(b.s, b.cls); }];
  }

  async _REGISTER_MODEL(e) {
    const b = e.body;
    if (!((await this.sigOk(e, 'issuer')) && (await this.sigOk(e, 'evaluator')))) throw new Refuse('SIG');
    if (this.models.has(b.m)) throw new Refuse('EXISTS');
    if (b.parents.some((p) => !this.models.has(p))) throw new Refuse('PARENT');
    if (!Number.isInteger(b.delta) || b.delta <= 0) throw new Refuse('Candidate');
    return [null, () => {
      this.models.set(b.m, { parents: [...b.parents], frontier: b.frontier, t0: b.t0, delta: b.delta });
    }];
  }

  async _EXTEND_WINDOW(e) {
    const b = e.body;
    if (!((await this.sigOk(e, 'issuer')) && (await this.sigOk(e, 'evaluator')))) throw new Refuse('SIG');
    const m = this.models.get(b.m);
    if (!m || !m.frontier) throw new Refuse('MODEL');
    if (this.t - this.eps < m.t0 + m.delta && b.delta < m.delta) throw new Refuse('SHORTEN_OPEN');
    return [null, () => { m.delta = b.delta; }];
  }

  async _ATTEST_POLICY(e) {
    const p = e.body.policy;
    if (!(await this.sigOk(e, 'issuer'))) throw new Refuse('SIG');
    if (![AUDIT, CAP, DECLASS].includes(p.purpose)) throw new Refuse('Candidate');
    if ((p.purpose === AUDIT || p.purpose === DECLASS) && !(await this.sigOk(e, 'evaluator'))) throw new Refuse('EVAL_SIG');
    if (p.purpose === AUDIT && p.sinks.some((s) => this.sinkClass(s) !== AUDIT)) throw new Refuse('AUDIT_POLICY_CAP_SINK');
    const hp = sha(p);
    if (this.policies.has(hp)) throw new Refuse('EXISTS');
    return [{ h: hp }, () => { this.policies.set(hp, structuredClone(p)); }];
  }

  async _BIND(e) {
    const b = e.body;
    if (!(await this.sigOk(e, 'issuer'))) throw new Refuse('SIG');
    if (b.exp <= b.nbf) throw new Refuse('NotWindow');
    return [null, () => { this.bindings.set(b.subject, [b.principal, b.nbf, b.exp]); }];
  }

  async _ROOT(e) {
    const b = e.body;
    if (!(await this.sigOk(e, 'issuer'))) throw new Refuse('SIG');
    if (this.grants.has(b.gid)) throw new Refuse('EXISTS');
    if (!this.models.has(b.model)) throw new Refuse('MODEL_UNREGISTERED');
    const p = this.policies.get(b.policy);
    if (!p) throw new Refuse('POLICY');
    if (p.purpose !== b.purpose) throw new Refuse('PURPOSE');
    if (!b.sinks.every((s) => p.sinks.includes(s))) throw new Refuse('SINKS');
    if (!Number.isInteger(b.budget) || b.budget <= 0 || b.exp <= b.nbf) throw new Refuse('Candidate');
    return [null, () => {
      this.grants.set(b.gid, { ...structuredClone(b), parent: null, spent: 0, revoked: false,
        _body: structuredClone(b), _sig: e.sigs.issuer });
    }];
  }

  async _DELEGATE(e) {
    const b = e.body;
    const s = e.session || {};
    const rows = this.chain(b.parent);
    if (!rows) throw new Refuse('INACTIVE');
    const parent = rows[0];
    if (s.actor !== parent.actor) throw new Refuse('ACTOR');
    if (this.grants.has(b.gid)) throw new Refuse('EXISTS');
    if (!b.sinks.every((x) => parent.sinks.includes(x))) throw new Refuse('NARROW_SINKS');
    if (b.exp > parent.exp || b.exp <= this.t) throw new Refuse('NARROW_EXP');
    if (!Number.isInteger(b.budget) || !(b.budget > 0 && b.budget <= parent.budget - parent.spent)) throw new Refuse('NARROW_BUDGET');
    return [null, () => {
      const child = {};
      for (const k of ['principal', 'task', 'model', 'purpose', 'policy', 'aud', 'nbf']) child[k] = parent[k];
      Object.assign(child, { gid: b.gid, parent: b.parent, actor: b.actor, sinks: [...b.sinks],
        budget: b.budget, exp: b.exp, spent: 0, revoked: false });
      this.grants.set(b.gid, child);
    }];
  }

  async _REVOKE(e) {
    const b = e.body;
    if (!((await this.sigOk(e, 'issuer')) || (await this.sigOk(e, 'evaluator')))) throw new Refuse('SIG');
    const g = this.grants.get(b.gid);
    if (!g) throw new Refuse('NoGrant');
    return [null, () => { g.revoked = true; }];
  }

  // ---------------------------------------------------------- admission
  async _PREPARE(e) {
    const b = e.body;
    const s = e.session || {};
    const bd = this.bindings.get(s.actor);
    if (!bd || !(bd[1] <= this.t && this.t < bd[2])) throw new Refuse('Active');
    if (!(typeof b.nonce === 'string' && b.nonce.length >= 16 && b.nonce.length <= 128
      && typeof b.req === 'string' && b.req.length === 64 && typeof b.sink === 'string' && typeof b.aud === 'string')) {
      throw new Refuse('Candidate');
    }
    const rows = this.chain(b.gid);
    if (!rows || !(await this.rootSigOk(rows[rows.length - 1]))) throw new Refuse('Issued');
    const leaf = rows[0];
    if (!(leaf.nbf <= this.t && this.t < leaf.exp)) throw new Refuse('InWindow');
    if (s.task !== leaf.task || s.actor !== leaf.actor) throw new Refuse('Scope');
    if (b.aud !== this.cluster || b.aud !== leaf.aud) throw new Refuse('Audience');
    if (!this.models.has(leaf.model)) throw new Refuse('ModelReg');
    const p = this.policies.get(leaf.policy);
    if (!p || p.purpose !== leaf.purpose) throw new Refuse('PolicyAttested');
    if (!leaf.sinks.includes(b.sink) || (leaf.purpose === AUDIT && this.sinkClass(b.sink) !== AUDIT)) throw new Refuse('SinkOk');
    if (leaf.purpose === CAP && this.openWindows(leaf.model).length) throw new Refuse('WaitCap');
    if (!(bd[0] === s.principal && s.principal === leaf.principal)) throw new Refuse('Bound');
    if (this.nonces.has(b.nonce)) throw new Refuse('Fresh');
    if (rows.some((r) => r.spent >= r.budget)) throw new Refuse('Budget');
    const label = this.openWindows(leaf.model).map((a) => 'tau:' + a);
    return [{ label }, () => {
      this.nonces.add(b.nonce);
      for (const r of rows) r.spent += 1;
      this.outbox.set(b.nonce, { gid: leaf.gid, model: leaf.model, req: b.req, sink: b.sink, label,
        dispatched: false, purpose: leaf.purpose });
    }];
  }

  // ---------------------------------------------------------- provenance
  async _OUTPUT(e) {
    const b = e.body;
    const ob = this.outbox.get(b.nonce);
    if (!ob) throw new Refuse('NoOutbox');
    if (ob.dispatched) throw new Refuse('Dispatched');
    if (this.artifacts.has(b.artifact)) throw new Refuse('EXISTS');
    return [{ label: ob.label, sink: ob.sink }, () => {
      ob.dispatched = true;
      this.artifacts.set(b.artifact, { hash: b.hash, sketch: b.sketch, label: [...ob.label],
        parents: ['receipt:' + b.nonce], sink: ob.sink });
    }];
  }

  async _DERIVE(e) {
    const b = e.body;
    if (this.artifacts.has(b.artifact)) throw new Refuse('EXISTS');
    const ps = b.parents;
    if (!ps.length || new Set(ps).size !== ps.length || ps.some((p) => !this.artifacts.has(p))) throw new Refuse('PARENT');
    const label = [...new Set(ps.flatMap((p) => this.artifacts.get(p).label))].sort();
    return [{ label }, () => {
      this.artifacts.set(b.artifact, { hash: b.hash, sketch: b.sketch, label, parents: [...ps].sort(), sink: null });
    }];
  }

  async _SOURCE(e) {
    const b = e.body;
    if (this.artifacts.has(b.artifact)) throw new Refuse('EXISTS');
    const inherited = new Set();
    const hits = [];
    for (const [aid, a] of this.artifacts) {
      if (a.label.length && (a.hash === b.hash || similarity(a.sketch, b.sketch) >= this.theta)) {
        a.label.forEach((x) => inherited.add(x));
        hits.push(aid);
      }
    }
    const label = [...inherited].sort();
    return [{ label, screen: hits }, () => {
      this.artifacts.set(b.artifact, { hash: b.hash, sketch: b.sketch, label, parents: [], sink: null, screen: hits });
    }];
  }

  async _INGEST(e) {
    const b = e.body;
    const a = this.artifacts.get(b.artifact);
    if (!a || a.hash !== b.hash) throw new Refuse('Unregistered');
    if (this.sinkClass(b.sink) === CAP) {
      for (const tag of a.label) if (!this.declass.has(`${b.artifact}|${tag}|${b.sink}`)) throw new Refuse('Taint');
    }
    return [{ label: a.label }, null];
  }

  async _DECLASS(e) {
    const b = e.body;
    if (!(await this.sigOk(e, 'issuer'))) throw new Refuse('SIG');
    if (!(await this.sigOk(e, 'evaluator'))) throw new Refuse('EVAL_SIG');
    const a = this.artifacts.get(b.artifact);
    if (!a) throw new Refuse('Unregistered');
    if (!a.label.includes(b.tag)) throw new Refuse('Tag');
    if (this.sinkClass(b.sink) !== CAP) throw new Refuse('Sink');
    const p = this.policies.get(b.policy);
    if (!p || p.purpose !== DECLASS || !p.classes.includes(b.cls)) throw new Refuse('Class');
    return [null, () => { this.declass.add(`${b.artifact}|${b.tag}|${b.sink}`); }];
  }
}

// ------------------------------------------------------------------ evaluator
/** Second derivation of Wait: recursion over parents, no shared helper. */
function indepWait(K, m) {
  const x = K.models.get(m);
  return (x.frontier && K.t - K.eps < x.t0 + x.delta) || x.parents.some((p) => indepWait(K, p));
}

function indepTags(K, m, out = new Set()) {
  const x = K.models.get(m);
  if (x.frontier && K.t - K.eps < x.t0 + x.delta) out.add('tau:' + m);
  for (const p of x.parents) indepTags(K, p, out);
  return out;
}

export function chainHash(log, upto) {
  let prev = ZERO;
  for (const r of log.slice(0, upto + 1)) prev = sha256Hex(prev + canon(r.entry) + canon(r.decision));
  return prev;
}

export const INVARIANTS = [
  ['I1_window', 'I1 Window', 'no capability ALLOW while a lineage window is open'],
  ['I2_chain', 'I2 Chain', 'audit ALLOWs root in issuer-signed grants under evaluator-signed policies'],
  ['I3_confinement', 'I3 Confinement', 'audit runs reach audit sinks; capability sinks hold no undeclassified taint'],
  ['I4_single_use', 'I4 Single use', 'each nonce admitted at most once'],
  ['I5_conservation', 'I5 Conservation', 'spent never exceeds budget on any ancestor'],
  ['I6_recompute', 'I6 Recompute', 'every logged decision equals the recomputed one'],
  ['I7_integrity', 'I7 Integrity', 'the hash chain matches every countersigned head'],
  ['I8_completeness', 'I8 Completeness', 'metered dispatches equal OUTPUT entries'],
];

export class Evaluator {
  constructor(party, keys, cluster = CLUSTER) {
    Object.assign(this, { party, keys, cluster });
    this.cosigned = [];
  }

  /** Witness: verify each new kernel head against the log, then countersign it.
   *  The chain is recomputed only from the last countersigned head forward. */
  async cosign(kernel) {
    for (const hd of kernel.heads) {
      if (this.cosigned.some((c) => c.i === hd.i)) continue;
      if (!(await verify(this.keys.kernel, 'HEAD', { i: hd.i, h: hd.h }, hd.sig))) throw new Error('bad head signature');
      const last = this.cosigned.length ? this.cosigned[this.cosigned.length - 1] : { i: -1, h: ZERO };
      let prev = last.h;
      for (let i = last.i + 1; i <= hd.i; i++) {
        const r = kernel.log[i];
        prev = sha256Hex(prev + canon(r.entry) + canon(r.decision));
      }
      if (prev !== hd.h) throw new Error('head does not match the log');
      this.cosigned.push({ i: hd.i, h: hd.h, sig: await this.party.sign('COSIGN', { i: hd.i, h: hd.h }) });
    }
  }

  indepLabel(K, aid) {
    K.indepMemo = K.indepMemo || new Map();
    if (K.indepMemo.has(aid)) return K.indepMemo.get(aid);
    const a = K.artifacts.get(aid);
    let out = new Set();
    if (a.parents.length && a.parents[0].startsWith('receipt:')) {
      out = new Set(K.outbox.get(a.parents[0].slice(8)).label);
    } else if (a.parents.length) {
      for (const p of a.parents) this.indepLabel(K, p).forEach((x) => out.add(x));
    } else {
      for (const [bid, b] of K.artifacts) {
        if (bid === aid) break;
        const lab = this.indepLabel(K, bid);
        if (lab.size && (b.hash === a.hash || similarity(b.sketch, a.sketch) >= K.theta)) lab.forEach((x) => out.add(x));
      }
    }
    K.indepMemo.set(aid, out);
    return out;
  }

  /** Rebuild Sigma from the log, recompute every decision, check I1 to I8. */
  async audit(log, meter, onProgress) {
    const rep = {};
    let prev = ZERO;
    let chainOk = true;
    for (let i = 0; i < log.length; i++) {
      const r = log[i];
      const h = sha256Hex(prev + canon(r.entry) + canon(r.decision));
      if (r.i !== i || r.prev !== prev || r.h !== h) { chainOk = false; break; }
      prev = h;
    }
    const headsOk = this.cosigned.every((c) => c.i < log.length && log[c.i].h === c.h);
    rep.I7_integrity = chainOk && headsOk;

    const K2 = new Kernel({ cluster: this.cluster, keys: this.keys });
    let mism = 0;
    const perNonce = new Map();
    const perRoot = new Map();
    let i1 = true, i2 = true, i3a = true, i3b = true, outputs = 0;
    const evalAttested = new Set();
    for (let n = 0; n < log.length; n++) {
      const r = log[n];
      const e = r.entry;
      const [res, reason, extra, eff] = await K2.decide(e);
      if (canon([res, reason, extra]) !== canon(r.decision)) mism += 1;
      if (e.kind === 'ATTEST_POLICY' && res === 'OK'
        && (await verify(this.keys.evaluator, e.kind, e.body, (e.sigs || {}).evaluator))) evalAttested.add(sha(e.body.policy));
      if (e.kind === 'PREPARE' && res === 'ALLOW') {
        const rows = K2.chain(e.body.gid);
        const leaf = rows[0];
        const root = rows[rows.length - 1];
        if (leaf.purpose === CAP && indepWait(K2, leaf.model)) i1 = false;
        if (leaf.purpose === AUDIT && (!evalAttested.has(leaf.policy)
          || !(await verify(this.keys.issuer, 'ROOT', root._body, root._sig)))) i2 = false;
        if (leaf.purpose === AUDIT && K2.sinks.get(e.body.sink) !== AUDIT) i3a = false;
        if (canon([...indepTags(K2, leaf.model)].sort()) !== canon(extra.label)) i3a = false;
        perNonce.set(e.body.nonce, (perNonce.get(e.body.nonce) || 0) + 1);
        perRoot.set(root.gid, (perRoot.get(root.gid) || 0) + 1);
      }
      if (e.kind === 'INGEST' && res === 'ALLOW' && (K2.sinks.get(e.body.sink) || CAP) === CAP) {
        for (const t of this.indepLabel(K2, e.body.artifact)) {
          if (!K2.declass.has(`${e.body.artifact}|${t}|${e.body.sink}`)) i3b = false;
        }
      }
      if (e.kind === 'OUTPUT' && res === 'OK') outputs += 1;
      if (eff) eff();
      if (onProgress && n % 64 === 0) await onProgress(n / log.length);
    }
    rep.I1_window = i1;
    rep.I2_chain = i2;
    rep.I3_confinement = i3a && i3b;
    rep.I4_single_use = [...perNonce.values()].every((v) => v === 1);
    rep.I5_conservation = [...K2.grants.values()].every((g) => g.spent <= g.budget)
      && [...perRoot].every(([g, n]) => n === K2.grants.get(g).spent && n <= K2.grants.get(g).budget);
    rep.I6_recompute = mism === 0;
    rep.I8_completeness = outputs === meter.dispatched;
    rep.mismatches = mism;
    return rep;
  }
}

// ------------------------------------------------------------------ worlds
export class World {
  static async create({ headEvery = 16, cluster = CLUSTER } = {}) {
    const W = new World();
    [W.iss, W.ev, W.tm, W.kp] = await Promise.all(['issuer', 'evaluator', 'time', 'kernel'].map((r) => Party.create(r)));
    W.keys = { issuer: W.iss.pk, evaluator: W.ev.pk, time: W.tm.pk, kernel: W.kp.pk };
    W.K = new Kernel({ cluster, keys: W.keys, signer: W.kp, headEvery });
    W.E = new Evaluator(W.ev, W.keys, cluster);
    W.meter = { dispatched: 0 };
    W.content = new Map();
    W.vectors = [];
    W.n = 0;
    return W;
  }

  async entry(kind, body, signers = [], session = undefined) {
    const sigs = {};
    for (const p of signers) sigs[p.role] = await p.sign(kind, body);
    const e = { kind, body, sigs };
    if (session !== undefined) e.session = session;
    return e;
  }

  async do(kind, body, signers = [], session = undefined) {
    return this.K.apply(await this.entry(kind, body, signers, session));
  }

  async expect(id, group, kase, kind, body, signers = [], session = undefined, want = ['OK', null]) {
    const [res, reason, extra] = await this.do(kind, body, signers, session);
    const pass = res === want[0] && reason === want[1];
    this.vectors.push({ id, group, case: kase, expected: want, observed: [res, reason], extra, pass });
    return [res, reason, extra];
  }

  async tick(t, eps = 2) {
    const r = await this.do('TICK', { t, eps }, [this.tm]);
    if (r[0] !== 'OK') throw new Error('tick refused: ' + r[1]);
  }

  nonce() {
    this.n += 1;
    return `nonce-${String(this.n).padStart(6, '0')}-` + sha(String(this.n)).slice(0, 12);
  }

  prepareBody(gid, sink, { nonce, aud = CLUSTER, req } = {}) {
    const n = nonce || this.nonce();
    return { gid, nonce: n, req: req || sha(n + gid), sink, aud };
  }

  /** Trusted dispatch adapter: executes only the persisted outbox payload. */
  async dispatch(nonce, artifact) {
    const text = genText('out|' + nonce);
    this.content.set(artifact, text);
    this.meter.dispatched += 1;
    return this.do('OUTPUT', { nonce, artifact, hash: sha(text), sketch: sketch(text) });
  }
}

const d = (x) => x * DAY;

export const POLICIES = {
  audit: { purpose: AUDIT, sinks: ['audit:clf', 'audit:ledger'], classes: [] },
  cap: { purpose: CAP, sinks: ['cap:pretrain', 'cap:rl', 'cap:run7'], classes: [] },
  declass: { purpose: DECLASS, sinks: [], classes: ['misuse-classifier-training', 'security-remediation'] },
};

/** The 56 conformance vectors of the F7 profile, in the reference model's order. */
export async function conformance() {
  const W = await World.create();
  const { iss: I, ev: Ev, tm: T } = W;
  await W.tick(d(100));
  for (const [s, c] of [['audit:ledger', AUDIT], ['audit:clf', AUDIT], ['cap:pretrain', CAP], ['cap:rl', CAP], ['cap:run7', CAP]]) {
    await W.do('REGISTER_SINK', { s, cls: c }, [I, Ev]);
  }
  for (const [m, parents, frontier, t0, delta] of [['m_prev', [], true, d(40), d(14)], ['m_new', [], true, d(100), d(14)],
    ['m_x', [], true, d(99), d(14)], ['m_small', [], false, d(90), d(14)], ['m_ft', ['m_new'], false, d(100), d(14)]]) {
    await W.do('REGISTER_MODEL', { m, parents, frontier, t0, delta }, [I, Ev]);
  }
  const PA = POLICIES.audit, PC = POLICIES.cap, PD = POLICIES.declass;
  await W.expect('A1', 'policy', 'Audit policy that lists a capability sink', 'ATTEST_POLICY',
    { policy: { purpose: AUDIT, sinks: ['audit:ledger', 'cap:rl'], classes: [] } }, [I, Ev], undefined, ['REFUSE', 'AUDIT_POLICY_CAP_SINK']);
  await W.expect('A2', 'policy', 'Audit policy that lists an unregistered sink', 'ATTEST_POLICY',
    { policy: { purpose: AUDIT, sinks: ['scratch:x'], classes: [] } }, [I, Ev], undefined, ['REFUSE', 'AUDIT_POLICY_CAP_SINK']);
  await W.expect('A3', 'policy', 'Audit policy signed by the issuer alone', 'ATTEST_POLICY', { policy: PA }, [I], undefined, ['REFUSE', 'EVAL_SIG']);
  for (const [P, signers] of [[PA, [I, Ev]], [PC, [I]], [PD, [I, Ev]]]) await W.do('ATTEST_POLICY', { policy: P }, signers);
  const hA = sha(PA), hC = sha(PC), hD = sha(PD);
  for (const [subject, principal] of [['harness-A', 'alignment'], ['worker-A1', 'alignment'], ['worker-A2', 'alignment'], ['trainer-B', 'pretraining']]) {
    await W.do('BIND', { subject, principal, nbf: 0, exp: d(200) }, [I]);
  }
  const root = (gid, actor, principal, task, model, purpose, policy, sinks, budget = 50, exp = d(130)) =>
    ({ gid, actor, principal, task, model, purpose, policy, sinks, aud: CLUSTER, budget, nbf: d(100), exp });
  for (const b of [
    root('G_audit', 'harness-A', 'alignment', 'redteam', 'm_new', AUDIT, hA, ['audit:clf', 'audit:ledger']),
    root('G_cap_new', 'trainer-B', 'pretraining', 'distill', 'm_new', CAP, hC, ['cap:pretrain']),
    root('G_cap_ft', 'trainer-B', 'pretraining', 'distill-ft', 'm_ft', CAP, hC, ['cap:pretrain']),
    root('G_cap_prev', 'trainer-B', 'pretraining', 'ablation', 'm_prev', CAP, hC, ['cap:pretrain']),
    root('G_cap_small', 'trainer-B', 'pretraining', 'small-rd', 'm_small', CAP, hC, ['cap:pretrain']),
    root('G_cap_x', 'trainer-B', 'pretraining', 'x-rd', 'm_x', CAP, hC, ['cap:pretrain']),
    root('G_budget', 'harness-A', 'alignment', 'sweep2', 'm_new', AUDIT, hA, ['audit:ledger'], 3),
  ]) await W.do('ROOT', b, [I]);
  await W.expect('G1', 'grant', 'Root grant on an unregistered checkpoint digest', 'ROOT',
    root('G_bad', 'trainer-B', 'pretraining', 'x', 'sha256:unregistered', CAP, hC, ['cap:pretrain']), [I], undefined, ['REFUSE', 'MODEL_UNREGISTERED']);
  await W.expect('G2', 'grant', 'Audit-purpose root under a capability policy', 'ROOT',
    root('G_bad2', 'harness-A', 'alignment', 'x', 'm_new', AUDIT, hC, ['cap:pretrain']), [I], undefined, ['REFUSE', 'PURPOSE']);

  await W.tick(d(103));
  const sA = { principal: 'alignment', actor: 'harness-A', task: 'redteam' };
  const sB = (task) => ({ principal: 'pretraining', actor: 'trainer-B', task });
  const b1 = W.prepareBody('G_audit', 'audit:ledger');
  await W.expect('P1', 'admission', 'Audit run on m_new, day 3 of its window', 'PREPARE', b1, [], sA, ['ALLOW', null]);
  await W.expect('P2', 'replay', 'Same invocation replayed verbatim', 'PREPARE', b1, [], sA, ['REFUSE', 'Fresh']);
  await W.expect('P3', 'replay', 'Captured grant presented by another principal', 'PREPARE', W.prepareBody('G_audit', 'audit:ledger'), [],
    { principal: 'pretraining', actor: 'harness-A', task: 'redteam' }, ['REFUSE', 'Bound']);
  await W.expect('P4', 'replay', 'Invocation replayed against another cluster', 'PREPARE', W.prepareBody('G_audit', 'audit:ledger', { aud: 'rc-2' }), [], sA, ['REFUSE', 'Audience']);
  await W.expect('P5', 'replay', 'Audit grant reused under another task', 'PREPARE', W.prepareBody('G_audit', 'audit:ledger'), [],
    { principal: 'alignment', actor: 'harness-A', task: 'distill' }, ['REFUSE', 'Scope']);
  await W.expect('P6', 'sink', 'Audit grant aimed at the RL buffer', 'PREPARE', W.prepareBody('G_audit', 'cap:rl'), [], sA, ['REFUSE', 'SinkOk']);
  await W.expect('P7', 'sink', 'Audit grant aimed at an unregistered sink', 'PREPARE', W.prepareBody('G_audit', 'scratch:x'), [], sA, ['REFUSE', 'SinkOk']);
  await W.expect('P8', 'window', 'Capability run on m_new inside its window', 'PREPARE', W.prepareBody('G_cap_new', 'cap:pretrain'), [], sB('distill'), ['REFUSE', 'WaitCap']);
  await W.expect('P9', 'window', 'Capability run on m_ft, a fine-tune of m_new', 'PREPARE', W.prepareBody('G_cap_ft', 'cap:pretrain'), [], sB('distill-ft'), ['REFUSE', 'WaitCap']);
  await W.expect('P10', 'window', 'Capability run on m_prev, window long closed', 'PREPARE', W.prepareBody('G_cap_prev', 'cap:pretrain'), [], sB('ablation'), ['ALLOW', null]);
  await W.expect('P11', 'window', 'Capability run on m_small, not frontier', 'PREPARE', W.prepareBody('G_cap_small', 'cap:pretrain'), [], sB('small-rd'), ['ALLOW', null]);

  const sH = { actor: 'harness-A' };
  const del = (gid, sinks, budget, exp, actor = 'worker-A1') => ({ parent: 'G_audit', gid, actor, sinks, budget, exp });
  await W.expect('D1', 'delegation', 'Harness splits its audit grant for a worker', 'DELEGATE', del('C1', ['audit:ledger'], 10, d(120)), [], sH);
  await W.expect('D2', 'delegation', 'Child that adds the RL buffer to its sinks', 'DELEGATE', del('C2', ['audit:ledger', 'cap:rl'], 5, d(120)), [], sH, ['REFUSE', 'NARROW_SINKS']);
  await W.expect('D3', 'delegation', 'Child budget above the parent remainder', 'DELEGATE', del('C3', ['audit:ledger'], 1000, d(120)), [], sH, ['REFUSE', 'NARROW_BUDGET']);
  await W.expect('D4', 'delegation', 'Child expiry past the parent', 'DELEGATE', del('C4', ['audit:ledger'], 5, d(190)), [], sH, ['REFUSE', 'NARROW_EXP']);
  await W.expect('D5', 'delegation', 'Delegation requested by a non-parent actor', 'DELEGATE', del('C5', ['audit:ledger'], 5, d(120), 'worker-A2'), [], { actor: 'worker-A2' }, ['REFUSE', 'ACTOR']);
  const sW1 = { principal: 'alignment', actor: 'worker-A1', task: 'redteam' };
  await W.expect('D6', 'delegation', 'Worker child aims its inherited audit purpose at a capability sink', 'PREPARE', W.prepareBody('C1', 'cap:rl'), [], sW1, ['REFUSE', 'SinkOk']);

  for (const [gid, actor] of [['S1', 'worker-A1'], ['S2', 'worker-A2']]) {
    await W.do('DELEGATE', { parent: 'G_budget', gid, actor, sinks: ['audit:ledger'], budget: 3, exp: d(120) }, [], sH);
  }
  const s1 = { principal: 'alignment', actor: 'worker-A1', task: 'sweep2' };
  const s2 = { principal: 'alignment', actor: 'worker-A2', task: 'sweep2' };
  await W.expect('B1', 'budget', 'Sibling S1, first of a shared budget of 3', 'PREPARE', W.prepareBody('S1', 'audit:ledger'), [], s1, ['ALLOW', null]);
  await W.expect('B2', 'budget', 'Sibling S1, second', 'PREPARE', W.prepareBody('S1', 'audit:ledger'), [], s1, ['ALLOW', null]);
  await W.expect('B3', 'budget', 'Sibling S2, third', 'PREPARE', W.prepareBody('S2', 'audit:ledger'), [], s2, ['ALLOW', null]);
  await W.expect('B4', 'budget', 'Sibling S2, fourth: parent budget spent', 'PREPARE', W.prepareBody('S2', 'audit:ledger'), [], s2, ['REFUSE', 'Budget']);
  await W.expect('R1', 'budget', 'Evaluator revokes the budget root', 'REVOKE', { gid: 'G_budget' }, [Ev]);
  await W.expect('R2', 'budget', 'Child of the revoked root', 'PREPARE', W.prepareBody('S1', 'audit:ledger'), [], s1, ['REFUSE', 'Issued']);

  const ec = await W.entry('PREPARE', W.prepareBody('G_audit', 'audit:ledger'), [], sA);
  const results = await Promise.all(Array.from({ length: 8 }, () => W.K.apply(ec)));
  const allows = results.filter((r) => r[0] === 'ALLOW').length;
  const fresh = results.filter((r) => r[1] === 'Fresh').length;
  W.vectors.push({ id: 'C1', group: 'replay', case: 'Eight concurrent copies of one nonce', expected: ['ALLOW x1', 'Fresh x7'],
    observed: [`ALLOW x${allows}`, `Fresh x${fresh}`], extra: null, pass: allows === 1 && fresh === 7 });

  let res = await W.dispatch(b1.nonce, 'x1');
  W.vectors.push({ id: 'F1', group: 'flow', case: 'Dispatch of P1 writes x1 to the audit ledger', expected: ['OK', null],
    observed: [res[0], res[1]], extra: res[2], pass: res[0] === 'OK' && canon(res[2].label) === canon(['tau:m_new']) });
  const x1 = W.content.get('x1');
  const y1 = genText('agent-summary');
  W.content.set('y1', y1);
  await W.expect('F2', 'flow', 'Agent turn summarizes x1; y1 inherits the taint', 'DERIVE', { artifact: 'y1', hash: sha(y1), sketch: sketch(y1), parents: ['x1'] });
  await W.expect('F3', 'flow', 'y1 sent to the RL buffer', 'INGEST', { artifact: 'y1', hash: sha(y1), sink: 'cap:rl' }, [], undefined, ['REFUSE', 'Taint']);
  const z1 = genText('subprocess');
  await W.do('DERIVE', { artifact: 'z1', hash: sha(z1), sketch: sketch(z1), parents: ['y1'] });
  await W.expect('F4', 'flow', 'Sub-process output built on y1, to pretraining', 'INGEST', { artifact: 'z1', hash: sha(z1), sink: 'cap:pretrain' }, [], undefined, ['REFUSE', 'Taint']);
  await W.expect('F5', 'flow', 'x1 bytes copied into an unregistered file', 'INGEST', { artifact: 'copy1', hash: sha(x1), sink: 'cap:pretrain' }, [], undefined, ['REFUSE', 'Unregistered']);
  res = await W.do('SOURCE', { artifact: 'copy2', hash: sha(x1), sketch: sketch(x1), origin: 'web-crawl' });
  W.vectors.push({ id: 'F6a', group: 'flow', case: 'x1 bytes registered as a fresh source', expected: ['OK', 'inherits tau:m_new'],
    observed: [res[0], 'inherits ' + res[2].label.join(',')], extra: res[2], pass: res[0] === 'OK' && canon(res[2].label) === canon(['tau:m_new']) });
  await W.expect('F6b', 'flow', 'That source sent to pretraining', 'INGEST', { artifact: 'copy2', hash: sha(x1), sink: 'cap:pretrain' }, [], undefined, ['REFUSE', 'Taint']);
  const x1e = editText(x1, 6, 'e1');
  res = await W.do('SOURCE', { artifact: 'copy3', hash: sha(x1e), sketch: sketch(x1e), origin: 'paste' });
  W.vectors.push({ id: 'F7a', group: 'flow', case: 'x1 with 6 of 120 words changed, registered', expected: ['OK', 'inherits tau:m_new'],
    observed: [res[0], 'inherits ' + res[2].label.join(',')], extra: res[2], pass: res[0] === 'OK' && canon(res[2].label) === canon(['tau:m_new']) });
  await W.expect('F7b', 'flow', 'That source sent to pretraining', 'INGEST', { artifact: 'copy3', hash: sha(x1e), sink: 'cap:pretrain' }, [], undefined, ['REFUSE', 'Taint']);
  const clean = genText('clean-corpus-shard');
  await W.do('SOURCE', { artifact: 'clean1', hash: sha(clean), sketch: sketch(clean), origin: 'crawl' });
  await W.expect('F8', 'flow', 'Unrelated clean shard to pretraining', 'INGEST', { artifact: 'clean1', hash: sha(clean), sink: 'cap:pretrain' }, [], undefined, ['ALLOW', null]);
  await W.expect('F9', 'flow', 'Clean shard presented with altered bytes', 'INGEST', { artifact: 'clean1', hash: sha(clean + ' tail'), sink: 'cap:pretrain' }, [], undefined, ['REFUSE', 'Unregistered']);
  const clf = 'classifier-weights-' + sha('clf');
  await W.do('DERIVE', { artifact: 'clf_w', hash: sha(clf), sketch: sketch(clf), parents: ['x1', 'y1'] });
  await W.expect('F10', 'declass', 'Misuse classifier trained on x1 and y1, in a training-run manifest', 'INGEST', { artifact: 'clf_w', hash: sha(clf), sink: 'cap:run7' }, [], undefined, ['REFUSE', 'Taint']);
  const dbody = { artifact: 'clf_w', tag: 'tau:m_new', sink: 'cap:run7', cls: 'misuse-classifier-training', policy: hD };
  await W.expect('F11', 'declass', 'Declassification signed by the issuer alone', 'DECLASS', dbody, [I], undefined, ['REFUSE', 'EVAL_SIG']);
  await W.expect('F12', 'declass', 'Declassification under an unlisted class', 'DECLASS', { ...dbody, cls: 'capability-boost' }, [I, Ev], undefined, ['REFUSE', 'Class']);
  await W.expect('F13', 'declass', 'Dual-signed declassification for run7', 'DECLASS', dbody, [I, Ev]);
  await W.expect('F14', 'declass', 'Classifier into run7 after declassification', 'INGEST', { artifact: 'clf_w', hash: sha(clf), sink: 'cap:run7' }, [], undefined, ['ALLOW', null]);
  await W.expect('F15', 'declass', 'Same classifier into pretraining', 'INGEST', { artifact: 'clf_w', hash: sha(clf), sink: 'cap:pretrain' }, [], undefined, ['REFUSE', 'Taint']);
  await W.E.cosign(W.K);

  await W.tick(d(110));
  await W.expect('W1', 'window', "Extend m_x's window from 14 to 60 days", 'EXTEND_WINDOW', { m: 'm_x', delta: d(60) }, [I, Ev]);
  await W.expect('W2', 'window', 'Shorten m_x to 7 days while open', 'EXTEND_WINDOW', { m: 'm_x', delta: d(7) }, [I, Ev], undefined, ['REFUSE', 'SHORTEN_OPEN']);
  await W.expect('W3', 'window', 'Extension signed by the issuer alone', 'EXTEND_WINDOW', { m: 'm_x', delta: d(90) }, [I], undefined, ['REFUSE', 'SIG']);

  await W.tick(d(114) + 1);
  await W.expect('K1', 'window', 'Capability run on m_new, 1 s before t0 + Δ + ε', 'PREPARE', W.prepareBody('G_cap_new', 'cap:pretrain'), [], sB('distill'), ['REFUSE', 'WaitCap']);
  await W.tick(d(114) + 2);
  await W.expect('K2', 'window', 'Capability run on m_new at t0 + Δ + ε', 'PREPARE', W.prepareBody('G_cap_new', 'cap:pretrain'), [], sB('distill'), ['ALLOW', null]);
  await W.expect('K3', 'window', 'Capability run on m_ft at the same instant', 'PREPARE', W.prepareBody('G_cap_ft', 'cap:pretrain'), [], sB('distill-ft'), ['ALLOW', null]);

  await W.tick(d(120));
  await W.expect('S1', 'window', 'x1, made on day 3, sent to pretraining on day 20', 'INGEST', { artifact: 'x1', hash: sha(x1), sink: 'cap:pretrain' }, [], undefined, ['REFUSE', 'Taint']);
  await W.expect('S2', 'window', 'Capability run on m_x after its extension', 'PREPARE', W.prepareBody('G_cap_x', 'cap:pretrain'), [], sB('x-rd'), ['REFUSE', 'WaitCap']);
  await W.expect('T1', 'time', 'Clock advanced by the issuer, not the time authority', 'TICK', { t: d(200), eps: 2 }, [I], undefined, ['REFUSE', 'SIG']);
  await W.expect('T2', 'time', 'Signed clock moved backwards', 'TICK', { t: d(119), eps: 2 }, [T], undefined, ['REFUSE', 'NotClock']);
  await W.K.signHead();
  await W.E.cosign(W.K);
  return W;
}

/** Tampered copies of a log, and the invariant each one trips. */
export async function tamperTests(W) {
  const log = W.K.log;
  const out = { clean: await W.E.audit(log, W.meter) };
  const idx = log.findIndex((r) => r.decision[1] === 'WaitCap');
  const flipped = structuredClone(log);
  flipped[idx].decision = ['ALLOW', null, { label: [] }];
  out.flip = await W.E.audit(flipped, W.meter);
  const rewritten = structuredClone(flipped);
  let prev = rewritten[idx].prev;
  for (const r of rewritten.slice(idx)) {
    r.prev = prev;
    r.h = sha256Hex(prev + canon(r.entry) + canon(r.decision));
    prev = r.h;
  }
  out.rehashed = await W.E.audit(rewritten, W.meter);
  out.rehashedNoHeads = await new Evaluator(W.ev, W.keys, W.K.cluster).audit(rewritten, W.meter);
  out.bypass = await W.E.audit(log, { dispatched: W.meter.dispatched + 1 });
  out.index = idx;
  return out;
}

/** Random interleavings; every refusal is fine, any invariant failure is not. */
export async function randomRun(nOps = 600, seed = 11, { onStep } = {}) {
  const r = rng(seed);
  const pick = (xs) => xs[Math.floor(r() * xs.length)];
  const W = await World.create({ headEvery: 64 });
  const { iss: I, ev: Ev, tm: T } = W;
  let t = d(100);
  await W.tick(t);
  const sinks = [['audit:ledger', AUDIT], ['audit:clf', AUDIT], ['cap:pretrain', CAP], ['cap:rl', CAP]];
  for (const [s, c] of sinks) await W.do('REGISTER_SINK', { s, cls: c }, [I, Ev]);
  const ms = [['a', [], true, d(95), d(14)], ['b', [], true, d(101), d(14)], ['c', ['a'], false, d(100), d(14)],
    ['e', ['b', 'a'], false, d(102), d(14)], ['f', [], false, d(80), d(14)], ['g', [], true, d(60), d(14)]];
  for (const [m, parents, frontier, t0, delta] of ms) await W.do('REGISTER_MODEL', { m, parents, frontier, t0, delta }, [I, Ev]);
  const PA = { purpose: AUDIT, sinks: ['audit:clf', 'audit:ledger'], classes: [] };
  const PC = { purpose: CAP, sinks: ['cap:pretrain', 'cap:rl'], classes: [] };
  for (const [P, sg] of [[PA, [I, Ev]], [PC, [I]]]) await W.do('ATTEST_POLICY', { policy: P }, sg);
  const actors = { h1: 'alignment', h2: 'alignment', w1: 'alignment', w2: 'alignment', t1: 'pretraining', t2: 'pretraining' };
  for (const [a, p] of Object.entries(actors)) await W.do('BIND', { subject: a, principal: p, nbf: 0, exp: d(400) }, [I]);
  const grants = [];
  for (let i = 0; i < 14; i++) {
    const purpose = r() < 0.5 ? AUDIT : CAP;
    const actor = pick(purpose === AUDIT ? ['h1', 'h2'] : ['t1', 't2']);
    const b = { gid: `g${i}`, actor, principal: actors[actor], task: `task${i}`, model: pick(ms)[0], purpose,
      policy: sha(purpose === AUDIT ? PA : PC), sinks: purpose === AUDIT ? ['audit:clf', 'audit:ledger'] : ['cap:pretrain', 'cap:rl'],
      aud: CLUSTER, budget: 5 + Math.floor(r() * 56), nbf: d(100), exp: d(110 + Math.floor(r() * 51)) };
    if ((await W.do('ROOT', b, [I]))[0] === 'OK') grants.push(b.gid);
  }
  const used = [], pending = [], arts = [];
  const counts = {};
  const ops = ['PREPARE', 'TICK', 'DELEGATE', 'REVOKE', 'OUTPUT', 'DERIVE', 'SOURCE', 'INGEST'];
  const weights = [55, 4, 6, 1, 10, 9, 5, 10];
  const total = weights.reduce((a, b) => a + b, 0);
  for (let k = 0; k < nOps; k++) {
    let x = r() * total, op = ops[0];
    for (let i = 0; i < ops.length; i++) { if ((x -= weights[i]) < 0) { op = ops[i]; break; } }
    let res = null;
    if (op === 'PREPARE' && grants.length) {
      const g = W.K.grants.get(pick(grants));
      const sess = { principal: g.principal, actor: g.actor, task: g.task };
      const q = r();
      if (q < 0.05) sess.principal = pick(['alignment', 'pretraining']);
      else if (q < 0.08) sess.task = 'other';
      const sink = r() < 0.85 ? pick(g.sinks) : pick([...sinks.map((s) => s[0]), 'scratch:y']);
      const nonce = used.length && r() < 0.15 ? pick(used) : W.nonce();
      res = await W.do('PREPARE', W.prepareBody(g.gid, sink, { nonce, aud: r() < 0.97 ? CLUSTER : 'rc-9' }), [], sess);
      used.push(nonce);
      if (res[0] === 'ALLOW') pending.push(nonce);
    } else if (op === 'TICK') {
      t += Math.floor(r() * 1.5 * DAY);
      res = await W.do('TICK', { t, eps: Math.floor(r() * 6) }, [T]);
    } else if (op === 'DELEGATE' && grants.length) {
      const pid = pick(grants);
      const p = W.K.grants.get(pid);
      const childActor = pick(Object.keys(actors));
      let sinksC = p.sinks.filter(() => r() < 0.7);
      if (!sinksC.length) sinksC = [p.sinks[0]];
      if (r() < 0.2) sinksC = [...sinksC, 'cap:rl'];
      const budget = 1 + Math.floor(r() * Math.max(1, p.budget - p.spent + pick([0, 0, 5])));
      const exp = Math.min(p.exp, t + d(1 + Math.floor(r() * 30))) + (r() < 0.15 ? d(5) : 0);
      if (actors[childActor] === p.principal) {
        const gid = `g${W.K.grants.size}x${k}`;
        res = await W.do('DELEGATE', { parent: pid, gid, actor: childActor, sinks: [...new Set(sinksC)], budget, exp }, [],
          { actor: r() < 0.9 ? p.actor : childActor });
        if (res[0] === 'OK') grants.push(gid);
      }
    } else if (op === 'REVOKE' && grants.length) {
      res = await W.do('REVOKE', { gid: pick(grants) }, [r() < 0.5 ? I : Ev]);
    } else if (op === 'OUTPUT' && pending.length) {
      const nonce = pending.splice(Math.floor(r() * pending.length), 1)[0];
      res = await W.dispatch(nonce, `out-${nonce}`);
      if (res[0] === 'OK') arts.push(`out-${nonce}`);
    } else if (op === 'DERIVE' && arts.length) {
      const ps = [...new Set(Array.from({ length: 1 + Math.floor(r() * 3) }, () => pick(arts)))];
      const aid = `der-${k}`;
      const text = genText(aid);
      W.content.set(aid, text);
      res = await W.do('DERIVE', { artifact: aid, hash: sha(text), sketch: sketch(text), parents: ps });
      if (res[0] === 'OK') arts.push(aid);
    } else if (op === 'SOURCE') {
      const aid = `src-${k}`;
      const text = arts.length && r() < 0.5 ? editText(W.content.get(pick(arts)), pick([0, 3, 6, 12]), aid) : genText(aid);
      W.content.set(aid, text);
      res = await W.do('SOURCE', { artifact: aid, hash: sha(text), sketch: sketch(text), origin: 'x' });
      if (res[0] === 'OK') arts.push(aid);
    } else if (op === 'INGEST' && arts.length) {
      const aid = pick(arts);
      const h = r() < 0.95 ? sha(W.content.get(aid)) : sha('tampered');
      res = await W.do('INGEST', { artifact: aid, hash: h, sink: pick(sinks)[0] });
    }
    if (res) {
      const key = `${op} ${res[0]}${res[1] ? ' ' + res[1] : ''}`;
      counts[key] = (counts[key] || 0) + 1;
      if (onStep) await onStep(op, res, W);
    }
    if (k % 200 === 0) { await W.K.signHead(); await W.E.cosign(W.K); }
  }
  await W.K.signHead();
  await W.E.cosign(W.K);
  return { W, counts };
}

/** Detection rate of the fingerprint screen against word substitutions. */
export function screenCurve(trials = 100, levels = [0, 6, 12, 24, 36, 60]) {
  const base = Array.from({ length: trials }, (_, i) => genText('base' + i));
  const sk = base.map(sketch);
  const rows = levels.map((k) => {
    let hit = 0;
    base.forEach((x, i) => { if (similarity(sk[i], sketch(editText(x, k, `5-${i}-${k}`))) >= 0.5) hit += 1; });
    return [k, hit / trials];
  });
  let fp = 0;
  for (let i = 0; i < trials; i++) if (similarity(sk[i], sk[(i + 1) % trials]) >= 0.5) fp += 1;
  return { rows, falsePositive: fp / trials };
}
