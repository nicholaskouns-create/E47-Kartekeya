// node --test website/interfaces/spectral-ledger/engine.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as E from './engine.mjs';

const here = new URL('.', import.meta.url);
const relations = readFileSync(new URL('../aes-spectral/aes_sbox_mq.txt', here), 'utf8');
const ledger = JSON.parse(readFileSync(new URL('ledger.json', here), 'utf8'));
const claude = ledger.entries.find(e => e.id === 'claude').values;
const grok = ledger.entries.find(e => e.id === 'grok').values;

test('E47: every exact check passes and the values match both ledger entries', () => {
  const r = E.reconstructE47();
  for (const [label, ok] of r.checks) assert.ok(ok, label);
  assert.equal(r.mu, claude.mu); assert.equal(r.mu, grok.mu);
  assert.equal(r.var, claude.var); assert.equal(r.var, grok.var);
  assert.equal(`(${r.multiplicities.join(', ')})`, claude.mult);
  assert.equal(r.dim, claude.dim); assert.equal(r.dim, grok.dim);
  assert.equal(String(r.gap), grok.gap); assert.equal(String(r.top), claude.top);
  assert.equal(String(r.eta), grok.eta);
  assert.equal(r.eps, claude.eps47); assert.equal(r.rho, claude.rho47);
  assert.equal(r.levels, 5);
});

test('AES: every exact check passes and the census matches the Python record', () => {
  const r = E.reconstructAES(relations);
  for (const [label, ok] of r.checks) assert.ok(ok, label);
  assert.deepEqual(r.listed.census, ledger.python.aes.census);
  assert.equal(String(r.gap), grok.aesgap); assert.equal(String(r.top), grok.aestop);
  assert.equal(r.eps, grok.aeseps); assert.equal(r.rho, grok.aesrho);
  assert.equal(r.low.gap, ledger.python.aes.alternatives['RREF, pivots low-degree first'].gap);
  assert.equal(r.low.top, ledger.python.aes.alternatives['RREF, pivots low-degree first'].top);
});

test('AES: a change of basis moves the census but never the 256-point zero set', () => {
  const r = E.reconstructAES(relations), rng = E.mulberry32(41), seen = new Set();
  for (let i = 0; i < 6; i++) {
    const c = E.censusOf(r.table, E.randomBasis(rng));
    assert.equal(c.zeroSet, 256);
    assert.equal(c.census.reduce((s, [, n]) => s + n, 0), 65536);
    seen.add(`${c.gap}/${c.top}`);
  }
  assert.ok(seen.size > 1 || !seen.has('7/34'), 'random bases should not all reproduce the listed census');
});

test('contraction law: ε⋆ balances the two ends and gives (κ − 1)/(κ + 1)', () => {
  for (const [gap, top, rho] of [[11664, 186624, 15 / 17], [7, 34, 27 / 41]]) {
    const eps = 2 / (gap + top);
    assert.ok(Math.abs(E.rateAt(eps, gap, top) - rho) < 1e-12);
    for (const f of [0.97, 1.03]) assert.ok(E.rateAt(eps * f, gap, top) > rho);
  }
  assert.ok(Math.abs(E.chebyshevRate(16) - 0.6) < 1e-12);
});

test('filter: success falls to ‖Pψ‖², occupancy rises to 1, and ‖Pψ‖² averages 47/125', () => {
  const r = E.reconstructE47();
  const m = new Map();
  for (const l of r.energies) m.set(l.q / r.gap, (m.get(l.q / r.gap) || 0) + l.mult);
  const levels = [...m.entries()].sort((a, b) => a[0] - b[0]).map(([e, mult]) => ({ e, mult }));
  assert.equal(levels[0].e, 0); assert.equal(levels[0].mult, 47);
  const rng = E.mulberry32(47);
  const w = E.randomState(rng, levels), p0 = E.groundWeight(w, levels);
  assert.ok(Math.abs(E.filterSuccess(w, levels, 12) - p0) < 1e-9);
  assert.ok(p0 / E.filterSuccess(w, levels, 12) > 1 - 1e-9);
  let s = 0; const N = 20000;
  for (let i = 0; i < N; i++) s += E.groundWeight(E.randomState(rng, levels), levels);
  assert.ok(Math.abs(s / N - 47 / 125) < 0.002, `mean ${s / N}`);
  let area = 0; for (let i = 1; i < 1000; i++) area += E.betaPdf(i / 1000, 47, 78) / 1000;
  assert.ok(Math.abs(area - 1) < 1e-6);
});
