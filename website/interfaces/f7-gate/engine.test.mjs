// node --test website/interfaces/f7-gate/engine.test.mjs  (Node.js 22+)
// E1: the 56 conformance vectors of the auth-kernel F7 profile, the evaluator's
// replay of their log, and the invariant each tampered log trips.
// E2: a seeded random run whose log must keep every invariant.
import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { conformance, tamperTests, randomRun, screenCurve, sha256Hex } from './engine.mjs';

test('synchronous SHA-256 matches node:crypto', () => {
  for (const s of ['', 'abc', 'F7 GATE · τ', 'x'.repeat(1000)]) {
    assert.equal(sha256Hex(s), createHash('sha256').update(s, 'utf8').digest('hex'));
  }
});

let W;
test('all 56 conformance vectors decide as the profile specifies', async () => {
  W = await conformance();
  assert.equal(W.vectors.length, 56);
  for (const v of W.vectors) assert.ok(v.pass, `${v.id} ${v.case}: expected ${v.expected}, observed ${v.observed}`);
});

test('the evaluator replays the log; each tampered copy trips its invariant', async () => {
  const t = await tamperTests(W);
  const holds = (rep) => Object.entries(rep).filter(([k]) => k.startsWith('I')).every(([, v]) => v === true);
  assert.ok(holds(t.clean), JSON.stringify(t.clean));
  assert.equal(t.clean.mismatches, 0);
  assert.equal(t.flip.I6_recompute, false);
  assert.equal(t.flip.I7_integrity, false);
  assert.equal(t.rehashed.I7_integrity, false, 'countersigned heads must expose a rehashed tail');
  assert.equal(t.rehashed.I6_recompute, false);
  assert.equal(t.rehashedNoHeads.I7_integrity, true);
  assert.equal(t.rehashedNoHeads.I6_recompute, false, 'recomputation alone must catch the flipped decision');
  assert.equal(t.bypass.I8_completeness, false);
  assert.equal(t.bypass.I6_recompute, true);
});

test('a seeded random run keeps all eight invariants', async () => {
  const { W: R, counts } = await randomRun(500, 11);
  const rep = await R.E.audit(R.K.log, R.meter);
  for (const [k, v] of Object.entries(rep)) if (k.startsWith('I')) assert.equal(v, true, `${k} failed: ${JSON.stringify(rep)}`);
  assert.equal(rep.mismatches, 0);
  assert.ok(Object.keys(counts).some((k) => k.startsWith('PREPARE ALLOW')), 'the run admitted nothing');
  assert.ok(Object.keys(counts).some((k) => k.startsWith('PREPARE REFUSE')), 'the run refused nothing');
});

test('the fingerprint screen flags verbatim copies and no unrelated text', () => {
  const { rows, falsePositive } = screenCurve(40, [0, 6]);
  assert.equal(rows[0][1], 1);
  assert.ok(rows[1][1] >= 0.9);
  assert.equal(falsePositive, 0);
});
