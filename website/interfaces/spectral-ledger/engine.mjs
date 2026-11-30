// SPECTRAL LEDGER engine · exact reconstruction of the E₄₇ and AES spectral invariants.
// Runs unchanged in the browser and in node. No dependencies; BigInt carries the exact arithmetic.
// E₄₇: the real symmetric Casimir of V₂⊗V₂⊗V₂ in the uncoupled basis has entries in ℤ[√6],
//      so every check below is exact integer arithmetic on its 13 weight blocks.
// AES: the S-box from GF(2⁸) log tables and the FIPS-197 bitwise affine map; the census of a
//      list of quadratic relations over all 2¹⁶ pairs (x, y); any change of basis of that list.

// ───────────────────────────── exact rationals ─────────────────────────────
const gcd = (a, b) => { a = a < 0n ? -a : a; b = b < 0n ? -b : b; while (b) [a, b] = [b, a % b]; return a; };
export function frac(n, d = 1n) {
  n = BigInt(n); d = BigInt(d);
  if (d < 0n) { n = -n; d = -d; }
  const g = gcd(n, d) || 1n;
  return { n: n / g, d: d / g };
}
export const fstr = f => (f.d === 1n ? `${f.n}` : `${f.n}/${f.d}`);
export const fnum = f => Number(f.n) / Number(f.d);

// ───────────────────────────── ℤ[√6] matrices ─────────────────────────────
// [a, b] stands for a + b√6.
const ZERO = [0n, 0n];
const zadd = (x, y) => [x[0] + y[0], x[1] + y[1]];
const zmul = (x, y) => [x[0] * y[0] + 6n * x[1] * y[1], x[0] * y[1] + x[1] * y[0]];
const zscale = (x, k) => [x[0] * k, x[1] * k];
const zeq = (x, y) => x[0] === y[0] && x[1] === y[1];
const isz = x => x[0] === 0n && x[1] === 0n;
const zeros = n => Array.from({ length: n }, () => Array.from({ length: n }, () => ZERO));
const ident = n => Array.from({ length: n }, (_, i) => Array.from({ length: n }, (_, j) => (i === j ? [1n, 0n] : ZERO)));

function matmul(A, B) {
  const n = A.length, C = zeros(n);
  for (let i = 0; i < n; i++) {
    const row = C[i];
    for (let k = 0; k < n; k++) {
      const a = A[i][k];
      if (isz(a)) continue;
      const Bk = B[k];
      for (let j = 0; j < n; j++) if (!isz(Bk[j])) row[j] = zadd(row[j], zmul(a, Bk[j]));
    }
  }
  return C;
}
function lincomb(mats, coeffs) { // Σ coeffs[k]·mats[k], integer coefficients
  const n = mats[0].length, C = zeros(n);
  coeffs.forEach((c, k) => {
    if (c === 0n) return;
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) if (!isz(mats[k][i][j])) C[i][j] = zadd(C[i][j], zscale(mats[k][i][j], c));
  });
  return C;
}
const trace = A => A.reduce((s, row, i) => zadd(s, row[i]), ZERO);
const isZeroMat = A => A.every(row => row.every(isz));
const isSym = A => A.every((row, i) => row.every((x, j) => zeq(x, A[j][i])));
const eqMat = (A, B) => A.every((row, i) => row.every((x, j) => zeq(x, B[i][j])));

// integer polynomials: coefficient arrays, index = power
const pmul = (p, q) => { const r = Array(p.length + q.length - 1).fill(0n); p.forEach((a, i) => q.forEach((b, j) => { r[i + j] += a * b; })); return r; };
const linear = r => [-BigInt(r), 1n];

// ─────────────────────────────────── E₄₇ ───────────────────────────────────
export const LEVELS = [0, 2, 6, 12, 20, 30, 42]; // J(J+1), J = 0 … 6
const UP = { '-2': [2n, 0n], '-1': [0n, 1n], 0: [0n, 1n], 1: [2n, 0n], 2: [0n, 0n] }; // √(6 − m(m+1)) for spin 2

export function casimirBlocks() {
  const ms = [2, 1, 0, -1, -2], states = [];
  for (const a of ms) for (const b of ms) for (const c of ms) states.push([a, b, c]);
  const blocks = [];
  for (let M = -6; M <= 6; M++) {
    const st = states.filter(s => s[0] + s[1] + s[2] === M);
    const index = new Map(st.map((s, i) => [s.join(','), i]));
    const C = zeros(st.length);
    st.forEach((s, i) => {
      // C = J_z² + ½(J₊J₋ + J₋J₊): diagonal (Σm)² + Σ(6 − mₐ²); off-diagonal J₊ₐJ₋ᵦ for a ≠ b
      C[i][i] = [BigInt(M * M + s.reduce((acc, m) => acc + 6 - m * m, 0)), 0n];
      for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) {
        if (a === b || s[a] === 2 || s[b] === -2) continue;
        const t = s.slice(); t[a] += 1; t[b] -= 1;
        const j = index.get(t.join(','));
        C[j][i] = zadd(C[j][i], zmul(UP[s[a]], UP[s[b] - 1]));
      }
    });
    blocks.push({ M, states: st, C });
  }
  return blocks;
}

export function reconstructE47() {
  const t0 = Date.now();
  const blocks = casimirBlocks();
  const minpoly = LEVELS.reduce((p, l) => pmul(p, linear(l)), [1n]);
  const num = {}, den = {};
  for (const l of LEVELS) {
    num[l] = LEVELS.filter(k => k !== l).reduce((p, k) => pmul(p, linear(k)), [1n]);
    den[l] = LEVELS.filter(k => k !== l).reduce((d, k) => d * BigInt(l - k), 1n);
  }
  // P = P₆ + P₃₀ = N / D with integer polynomial N
  const D = den[6] * den[30];
  const Npoly = num[6].map((c, k) => c * den[30] + num[30][k] * den[6]);
  const Kpoly = pmul(linear(6), linear(30));
  const traces = Array(8).fill(ZERO);
  let sym = true, mp = true, idem = true, kp = true, psym = true, trN = ZERO, blocksM = true;
  for (const { C } of blocks) {
    sym = sym && isSym(C);
    const pw = [ident(C.length), C];
    for (let k = 2; k <= 7; k++) pw.push(matmul(pw[k - 1], C));
    pw.forEach((A, k) => { traces[k] = zadd(traces[k], trace(A)); });
    mp = mp && isZeroMat(lincomb(pw, minpoly));
    const N = lincomb(pw.slice(0, 7), Npoly);
    const K = lincomb(pw.slice(0, 3), Kpoly);
    idem = idem && eqMat(matmul(N, N), lincomb([N], [D]));
    kp = kp && isZeroMat(matmul(K, N));
    psym = psym && isSym(N);
    trN = zadd(trN, trace(N));
  }
  const tr = traces.map(t => { if (t[1] !== 0n) blocksM = false; return t[0]; });
  const mu = frac(tr[1], 125n), var2 = frac(tr[2] * 125n - tr[1] * tr[1], 125n * 125n);
  const mult = LEVELS.map(l => frac(num[l].reduce((s, c, k) => s + c * tr[k], 0n), den[l]));
  const dimP = frac(trN[0], D);
  const census = new Map(); // ternary census by weight: copies of each total spin
  for (const { M, states } of blocks) census.set(M, states.length);
  const copies = [0, 1, 2, 3, 4, 5, 6].map(J => census.get(J) - (census.get(J + 1) || 0));
  const q = l => BigInt((l - 6) * (l - 30)) ** 2n;
  const present = LEVELS.filter((l, i) => mult[i].n > 0n);
  const nonzero = [...new Set(present.map(q).filter(x => x !== 0n))].sort((a, b) => (a < b ? -1 : 1));
  const gap = nonzero[0], top = nonzero[nonzero.length - 1];
  const kappa = frac(top, gap), eps = frac(2n, top + gap), rho = frac(top - gap, top + gap);
  // ρ⋆ is the largest |1 − ε⋆q| over the nonzero levels: compare exactly as fractions
  const worst = nonzero.map(x => frac((top + gap - 2n * x) < 0n ? -(top + gap - 2n * x) : top + gap - 2n * x, top + gap))
    .reduce((m, f) => (f.n * m.d > m.n * f.d ? f : m), frac(0n));
  const checks = [
    ['C is real symmetric in the uncoupled basis, entries in ℤ[√6]', sym],
    ['μ = tr C / 125 = 18', blocksM && mu.n === 18n && mu.d === 1n],
    ['σ² = tr C² / 125 − μ² = 144', var2.n === 144n && var2.d === 1n],
    ['weight census: copies of J = 0…6 are (1, 3, 5, 4, 3, 2, 1)', copies.join() === '1,3,5,4,3,2,1'],
    ['∏(C − J(J+1)) = 0 on all 13 weight blocks', mp],
    ['multiplicities (1, 9, 25, 28, 27, 22, 13)', mult.map(fstr).join() === '1,9,25,28,27,22,13'],
    ['P = P₆ + P₃₀: P² = P, KP = 0, Pᵀ = P exactly', idem && kp && psym],
    ['protected dimension tr P = rank P = 47', trN[1] === 0n && fstr(dimP) === '47'],
    ['Δ = 11664 = 108², Λ = 186624 = 432²', gap === 11664n && top === 186624n],
    ['κ = 16, ε⋆ = 1/99144, ρ⋆ = 15/17 = max |1 − ε⋆q|', fstr(kappa) === '16' && fstr(eps) === '1/99144' && fstr(rho) === '15/17' && fstr(worst) === '15/17'],
  ];
  return {
    checks, ms: Date.now() - t0,
    mu: fstr(mu), var: fstr(var2), copies, multiplicities: mult.map(f => Number(f.n)), dim: fstr(dimP),
    gap: Number(gap), top: Number(top), eta: Number(gap) / 2, kappa: fstr(kappa), eps: fstr(eps), rho: fstr(rho),
    levels: nonzero.length, omega: '47/125',
    energies: LEVELS.map((l, i) => ({ casimir: l, mult: Number(mult[i].n), q: Number(q(l)) })),
  };
}

// ─────────────────────────────────── AES ───────────────────────────────────
export function sbox() {
  const exp = new Array(255), log = new Array(256);
  let x = 1;
  for (let i = 0; i < 255; i++) { exp[i] = x; log[x] = i; x ^= ((x << 1) ^ (x & 0x80 ? 0x1b : 0)) & 0xff; } // x ← 3·x
  const S = new Array(256);
  for (let a = 0; a < 256; a++) {
    const b = a ? exp[(255 - log[a]) % 255] : 0;
    let y = 0;
    for (let i = 0; i < 8; i++) {
      const bit = ((b >> i) ^ (b >> ((i + 4) % 8)) ^ (b >> ((i + 5) % 8)) ^ (b >> ((i + 6) % 8)) ^ (b >> ((i + 7) % 8)) ^ (0x63 >> i)) & 1;
      y |= bit << i;
    }
    S[a] = y;
  }
  return S;
}

export const MONOMIALS = (() => {
  const m = [[]];
  for (let i = 0; i < 16; i++) m.push([i]);
  for (let i = 0; i < 16; i++) for (let j = i + 1; j < 16; j++) m.push([i, j]);
  return m;
})();
const MON_INDEX = new Map(MONOMIALS.map((m, k) => [m.join(','), k]));
const PAR = (() => { const p = new Uint8Array(1 << 16); for (let i = 1; i < 1 << 16; i++) p[i] = p[i >> 1] ^ (i & 1); return p; })();
const pop32 = v => { v -= (v >>> 1) & 0x55555555; v = (v & 0x33333333) + ((v >>> 2) & 0x33333333); return (((v + (v >>> 4)) & 0x0f0f0f0f) * 0x01010101) >>> 24; };

export function parseRelations(text) {
  const varIndex = s => (s[0] === 'y' ? 8 : 0) + Number(s.slice(1));
  return text.trim().split('\n').map(line => {
    let c0 = 0, lin = 0, vec = 0n;
    const A = new Int32Array(16);
    for (let t of line.split('=')[0].split('+')) {
      t = t.trim();
      if (t === '1') { c0 ^= 1; vec ^= 1n; continue; }
      const v = t.split('*').map(varIndex).sort((p, q) => p - q);
      vec ^= 1n << BigInt(MON_INDEX.get(v.join(',')));
      if (v.length === 1) lin ^= 1 << v[0];
      else A[v[0]] ^= 1 << v[1];
    }
    return { c0, lin, A, vec };
  });
}
export const evalRelation = (r, z) => {
  let v = r.c0 ^ PAR[z & r.lin], bits = z;
  while (bits) { const i = 31 - Math.clz32(bits & -bits); v ^= PAR[z & r.A[i]]; bits &= bits - 1; }
  return v;
};

function gf2Rank(rows) { // rows: BigInt bit vectors
  const basis = [];
  for (let r of rows) {
    for (const b of basis) { const t = r ^ b; if (t < r) r = t; }
    if (r) { basis.push(r); basis.sort((p, q) => (p > q ? -1 : 1)); }
  }
  return basis.length;
}

export function violationTable(rels) { // bit k of (lo, hi)[z] = relation k violated at z
  const lo = new Uint32Array(1 << 16), hi = new Uint8Array(1 << 16);
  rels.forEach((r, k) => {
    for (let z = 0; z < 1 << 16; z++) if (evalRelation(r, z)) {
      if (k < 32) lo[z] = (lo[z] | (1 << k)) >>> 0; else hi[z] |= 1 << (k - 32);
    }
  });
  return { lo, hi, n: rels.length };
}

// T: array of row masks (BigInt over the listed relations); returns the census of the relations T·R
export function censusOf(table, T = null) {
  const counts = new Map(), E = new Uint8Array(1 << 16);
  let colLo = null, colHi = null;
  if (T) {
    colLo = new Uint32Array(table.n); colHi = new Uint32Array(table.n);
    T.forEach((row, r) => { for (let k = 0; k < table.n; k++) if ((row >> BigInt(k)) & 1n) { if (r < 32) colLo[k] = (colLo[k] | (1 << r)) >>> 0; else colHi[k] |= 1 << (r - 32); } });
  }
  for (let z = 0; z < 1 << 16; z++) {
    let lo = table.lo[z], hi = table.hi[z];
    if (T) {
      let nl = 0, nh = 0, bl = lo, bh = hi;
      while (bl) { const k = 31 - Math.clz32(bl & -bl); nl ^= colLo[k]; nh ^= colHi[k]; bl &= bl - 1; }
      while (bh) { const k = 32 + 31 - Math.clz32(bh & -bh); nl ^= colLo[k]; nh ^= colHi[k]; bh &= bh - 1; }
      lo = nl >>> 0; hi = nh;
    }
    const e = pop32(lo) + pop32(hi);
    E[z] = e;
    counts.set(e, (counts.get(e) || 0) + 1);
  }
  const census = [...counts.entries()].sort((a, b) => a[0] - b[0]);
  const nz = census.filter(([e]) => e > 0).map(([e]) => e);
  return { census, E, gap: nz[0], top: nz[nz.length - 1], levels: nz.length, zeroSet: counts.get(0) || 0 };
}

// Reduced echelon form along a pivot order; each row carries its combination of listed relations.
export function echelonTransform(rels, order) {
  let rows = rels.map((r, k) => ({ v: r.vec, p: 1n << BigInt(k) }));
  const out = [];
  for (const c of order) {
    const bit = 1n << BigInt(c);
    const i = rows.findIndex(r => r.v & bit);
    if (i < 0) continue;
    const piv = rows.splice(i, 1)[0];
    const clear = r => (r.v & bit ? { v: r.v ^ piv.v, p: r.p ^ piv.p } : r);
    rows = rows.map(clear);
    out.splice(0, out.length, ...out.map(clear));
    out.push(piv);
  }
  return out;
}

export function randomBasis(rng, n = 39) {
  for (;;) {
    const rows = Array.from({ length: n }, () => (BigInt(Math.floor(rng() * 2 ** 32)) << 7n) ^ BigInt(Math.floor(rng() * 128)));
    if (gf2Rank(rows) === n) return rows;
  }
}

export function reconstructAES(text) {
  const t0 = Date.now();
  const S = sbox();
  const fips = { 0x00: 0x63, 0x01: 0x7c, 0x53: 0xed, 0x9a: 0xb8, 0xff: 0x16 };
  const graph = S.map((y, x) => x | (y << 8));
  const monoRow = z => MONOMIALS.reduce((v, m, k) => (m.every(i => (z >> i) & 1) ? v | (1n << BigInt(k)) : v), 0n);
  const G = graph.map(monoRow);
  const biaffine = MONOMIALS.reduce((mask, m, k) => (m.length < 2 || (m[0] < 8 && m[1] >= 8) ? mask | (1n << BigInt(k)) : mask), 0n);
  const relDim = MONOMIALS.length - gf2Rank(G);
  const biDim = MONOMIALS.map((m, k) => (biaffine >> BigInt(k)) & 1n).filter(Boolean).length - gf2Rank(G.map(r => r & biaffine));
  const rels = parseRelations(text);
  const vanish = rels.every(r => graph.every(z => evalRelation(r, z) === 0));
  const rank = gf2Rank(rels.map(r => r.vec));
  const table = violationTable(rels);
  const listed = censusOf(table);
  const graphSet = new Set(graph);
  let zeroIsGraph = listed.zeroSet === 256;
  for (let z = 0; z < 1 << 16 && zeroIsGraph; z++) if ((listed.E[z] === 0) !== graphSet.has(z)) zeroIsGraph = false;
  const hiFirst = echelonTransform(rels, [...MONOMIALS.keys()].reverse());
  const listedIsEchelon = new Set(hiFirst.map(r => r.v)).size === 39 && hiFirst.every(r => rels.some(q => q.vec === r.v));
  const loFirst = echelonTransform(rels, [...MONOMIALS.keys()]);
  const low = censusOf(table, loFirst.map(r => r.p));
  const rho = frac(BigInt(listed.top - listed.gap), BigInt(listed.top + listed.gap));
  const eps = frac(2n, BigInt(listed.top + listed.gap));
  const checks = [
    ['S-box from log tables and the FIPS-197 affine map; spot values; a permutation', Object.entries(fips).every(([k, v]) => S[k] === v) && new Set(S).size === 256],
    ['quadratic relations vanishing on the graph: 39 dimensions, 23 bi-affine', relDim === 39 && biDim === 23],
    ['the 39 listed relations vanish on the graph and are independent', rels.length === 39 && vanish && rank === 39],
    ['zero set over all 2¹⁶ pairs = the 256-point graph {(x, S(x))}', zeroIsGraph],
    ['listed basis: Δ = 7, λmax = 34, ε⋆ = 2/41, ρ⋆ = 27/41, degree 28', listed.gap === 7 && listed.top === 34 && fstr(eps) === '2/41' && fstr(rho) === '27/41' && listed.levels === 28],
    ['the listed basis is the reduced echelon basis with quadratic terms pivoted first', listedIsEchelon],
    ['echelon basis with low-degree terms first: Δ = 1, λmax = 32, same 256 zero states', low.gap === 1 && low.top === 32 && low.zeroSet === 256],
  ];
  return {
    checks, ms: Date.now() - t0, S, rels, table, listed, low,
    relDim, biDim, gap: listed.gap, top: listed.top, eps: fstr(eps), rho: fstr(rho), levels: listed.levels, zeroSet: listed.zeroSet,
  };
}

// ───────────────────────────── contraction law ─────────────────────────────
export const rateAt = (eps, gap, top) => Math.max(Math.abs(1 - eps * gap), Math.abs(1 - eps * top));
export const chebyshevRate = kappa => (Math.sqrt(kappa) - 1) / (Math.sqrt(kappa) + 1);
export const chebyshevBound = (n, kappa) => 1 / Math.cosh(n * Math.acosh((kappa + 1) / (kappa - 1)));

// ───────────────────────────── random states ─────────────────────────────
export function mulberry32(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const gauss = rng => { let u = 0; while (u === 0) u = rng(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * rng()); };

// Weights of a random complex Gaussian state on each energy level (energies in units of Δ).
export function randomState(rng, levels) {
  const w = levels.map(({ mult }) => { let s = 0; for (let i = 0; i < 2 * mult; i++) { const g = gauss(rng); s += g * g; } return s; });
  const total = w.reduce((a, b) => a + b, 0);
  return w.map(x => x / total);
}
export const filterSuccess = (w, levels, t) => w.reduce((s, x, i) => s + x * Math.exp(-2 * t * levels[i].e), 0);
export const groundWeight = (w, levels) => w.reduce((s, x, i) => s + (levels[i].e === 0 ? x : 0), 0);

const lgammaInt = n => { let s = 0; for (let k = 2; k < n; k++) s += Math.log(k); return s; }; // log((n−1)!)
export const betaPdf = (x, a, b) => (x <= 0 || x >= 1 ? 0 : Math.exp((a - 1) * Math.log(x) + (b - 1) * Math.log(1 - x) + lgammaInt(a + b) - lgammaInt(a) - lgammaInt(b)));
export const binomialExpected = (k, n = 39, total = 65280) => { let c = 1; for (let i = 0; i < k; i++) c = (c * (n - i)) / (i + 1); return total * c / 2 ** n; };
