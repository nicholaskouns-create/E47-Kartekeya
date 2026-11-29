The Mathematical City·Proof instrumentE0 provedE1 computed exactly

# The Moment Ladder

The E47 moment selector cuts two whole Casimir sectors on the cube, 125 → 47. Every tensor order where it can even try sits on a Pell ladder, and on the next three rungs, *n* = 25, 243 and 2401, its two roots never meet.

Above them every rung allows at most finitely many spins, and through the ninth rung there are none below 101000. That answers the question the selector theorem left open on 15 October: proved through *n* = 2401, finite on every rung, and searched far beyond.

Framework & E47 kernel

Nicholas Shane Kouns

Ladder theorem & instrument

Claude (Anthropic), 16 October 2026

Arithmetic

exact integers, recomputed in this browser

[The ladder](#ladder)[Theorem](#theorem)[Weigh a carrier](#weigh)[47 = 5² + 2·11](#count)[Proofs](#proofs)[Question the proof](#ask)[Evidence boundary](#boundary)

The open boundary · Moment Selector certificate, 15 Oct 2026

> “For n = 25, 243, ... sigma is rational and the question is open.”

On three factors, V*j*⊗V*j*⊗V*j*, the selector’s roots are *j*(*j*+1) and 5*j*(*j*+1), and both land exactly on the Fibonacci–Lucas spins. The other tensor orders were left open. Here are all of them.

Theorem parts I–IIIE0E1

## Where the two roots can meet

Each vertex is a root coefficient *s*; the root itself is *s* · *j*(*j*+1). Each edge is a rung: a tensor order *n* where σ is rational, joining its lower root to its upper root. The upper root of every rung is the lower root of the next, so the rungs chain into one zigzag. Tap a rung.

both roots land never · proved none below 10¹⁰⁰⁰ · computed finitely many · open

Rung 0 is *n* = 1: one factor, σ = 0, and both roots coincide. The square marks 441 = 21², the coefficient that blocks rungs 3 and 4.

Rung 1E0 proved

### n = 3 · the cube

σ

2 · *j*(*j*+1)

Lower root

1 · *j*(*j*+1) lands for every *j*, at *J* = *j*

Upper root

5 · *j*(*j*+1) lands at 2*j*+1 = 2, 5, 13, 34, 89, 233, …

Both roots land exactly on the Fibonacci–Lucas spins, 2*j*+1 = *Fk* with *k* odd. The first proper member is *j* = 2, where the selector is K = (C − 6I)(C − 30I) and keeps 47 of 125 dimensions.

Recomputes every landing spin below 101000 from the Pell classes, in exact integers.

TheoremE0

## The Moment Ladder theorem

On the carrier H = V*j*⊗*n* with total Casimir *C*, write *c* = *j*(*j*+1) and let μ and σ² be the mean and variance of spec *C* under the normalized trace. The moment selector is Kmom = (*C* − (μ−σ)I)(*C* − (μ+σ)I), and the corpus lemma gives μ = *nc*, σ² = (2*n*(*n*−1)/3) *c*². A root *lands* when it equals a Casimir value *J*(*J*+1) of a sector present in *H*.

I

### The ladder E0 · P1

σ is rational exactly when *n* = (*x*+1)/2 with *x*² − 6*y*² = 1. The rungs are n = 1, 3, 25, 243, 2401, 23763, … and there σ = *y c*. Off the ladder no root is rational, so Kmom is invertible on every carrier.

(*x*, *y*) = (1, 0), (5, 2), (49, 20), (485, 198), (4801, 1960), … *x* + *y*√6 = (5 + 2√6)*k*

II

### The chain E0 · P2

On rung *k* the roots are *s**k*−1 *c* and *s**k* *c*, where *s**k* = *n**k* + *y**k* = (1 + *u**k*)/2 and *v*√2 + *u*√3 = (√2 + √3)2*k*+1. The upper root of each rung is the lower root of the next.

*s* = 1, 5, 45, 441, 4361, 43165, 427285, 4229681, …

III

### Where both roots land E0 · P3–P5E1

Both roots land, giving a kernel of two whole sectors, on rung 1 (*n* = 3) exactly when 2*j*+1 = *Fk* with *k* odd. On rungs 2, 3 and 4 (*n* = 25, 243, 2401) it never happens for *j* > 0. On every rung *k* ≥ 2 it happens for at most finitely many spins, and on rungs 5 to 9 for none with 2*j*+1 \< 101000.

IV

### The count E0 · P6

On the Fibonacci–Lucas family the upper sector has multiplicity *F**k*−2, so the kernel has dimension *Fk*² + *F**k*−2*Lk*. On the cube that is 47 = 5² + 2·11, and along the family *Fk* · Ω(*k*) → 3/φ.

Live instrumentE1 · exact integers in this browser

## Weigh any carrier

Pick a spin and a number of factors. The page builds the Casimir census of V*j*⊗*n* from the character (1 + *q* + ⋯ + *q*2*j*)*n* in exact integers, reads μ and σ² off it, checks them against the lemma, and tests whether each root lands on a sector.

Spin j

2

Factors n

Computed at load.

Carrier dimension1255³

μ · mean Casimir18n · j(j+1)

σ · spread12σ² = 144 · rational

Lower root μ − σ6 → lands at J = 25 copies of V₂ · 25 dimensions

Upper root μ + σ30 → lands at J = 52 copies of V₅ · 22 dimensions

dim ker Kmom · Ω47 of 125Ω = 47/125 = 0.376

Theorem part IVE0 · P6E1 replay

## Why 47 = 5² + 2·11

47 = 5² + 2·11

On the cube the lower root keeps the spin-2 sector, five copies of V2, and the upper root keeps the spin-5 sector, two copies of V5. Across the family both counts are Fibonacci numbers: *Fk* copies of V*j* below and *F**k*−2 copies of V*J* above.

The fraction kept falls like 3/(φ *Fk*). The cube keeps the most of any proper member.

| k | 2j+1 = Fk | 2J+1 = Lk | copies of VJ | dim ker | carrier | Ω | Fk·Ω |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | 2 | 4 | 1 | 8 | 8 | 1 | 2.0000 |
| 5 | 5 | 11 | 2 | 47 | 125 | 0.376 | 1.8800 |
| 7 | 13 | 29 | 5 | 314 | 2197 | 0.14292 | 1.8580 |

3/φ = 1.8541019662… · multiplicities replayed from the exact census for k ≤ 13.

ProofsE0

## Six short proofs

P1

### Rational σ lives on a Pell ladder

σ/*c* = √(2*n*(*n*−1)/3). If this is rational, then 6*n*(*n*−1) = 9(σ/*c*)² is an integer that is a rational square, hence an integer square *r*². Since 3 divides *r*², write *r* = 3*y*, so 2*n*(*n*−1) = 3*y*². Put *x* = 2*n* − 1; then *x*² − 1 = 4*n*(*n*−1) = 6*y*².

*x*² − 6*y*² = 1, *x* + *y*√6 = (5 + 2√6)*k*, σ = *y c*

Off the ladder μ ± σ is irrational while every Casimir value *J*(*J*+1) is rational, so no root lands.∎

P2

### Each upper root is the next lower root

Consecutive solutions satisfy (*xk*, *yk*) = (5*x**k*−1 + 12*y**k*−1, 2*x**k*−1 + 5*y**k*−1). Then

*nk* − *yk* = (*x**k*−1 + 2*y**k*−1 + 1)/2 = *n**k*−1 + *y**k*−1

so the lower root μ − σ on rung *k* is the upper root μ + σ of rung *k* − 1. Since (√2 + √3)² = 5 + 2√6, the coefficients are *sk* = (1 + *uk*)/2 with *u* = 1, 9, 89, 881, 8721, …∎

P3

### n = 25: the 9 : 1 obstruction

The roots are 5*c* and 45*c*, so a double landing needs *J*₂(*J*₂+1) = 9 *J*₁(*J*₁+1). With *B* = 2*J*+1 this is

9*B*₁² − *B*₂² = 8, (3*B*₁ − *B*₂)(3*B*₁ + *B*₂) = 8

Both factors are positive with equal parity, and the larger is at least 4. The only split is 2 · 4, which gives *B*₁ = *B*₂ = 1, so *J*₁ = *J*₂ = 0 and *c* = 0.∎

P4

### n = 243 and 2401: the 441 wall

The coefficient 441 = 21² is the upper root of rung 3 and the lower root of rung 4. With *a* = 2*j*+1, the equation *J*(*J*+1) = 441 *j*(*j*+1) reads

(21*a*)² − *B*² = 440, (21*a* − *B*)(21*a* + *B*) = 440

For *a* ≥ 2 the factor 21*a* + *B* is at least 43. The even splits of 440 above that, 2·220, 4·110 and 10·44, give 42*a* = 222, 114 and 54, none divisible by 42. So this root never lands for *j* > 0, and neither rung can land twice.∎

P5

### Genus zero on the cube, genus one above it

A double landing on rung *k* is an integer point on two quadrics, with *s* = *s**k*−1 and *s*′ = *sk*:

*b*² − *s a*² = 1 − *s*, *d*² − *s*′*a*² = 1 − *s*′

Their pencil degenerates at 0, ∞, −*s*′/*s* and −(*s*′−1)/(*s*−1). These are distinct whenever *s*, *s*′ ∉ {0, 1} and *s* ≠ *s*′, which holds on every rung *k* ≥ 2. The curve is then smooth of genus one, and Siegel’s theorem leaves finitely many integer points. On the cube *s* = 1: the first quadric splits into *b* = ±*a* (the lower root always lands, at *J* = *j*), and what remains is the conic *b*² − 5*a*² = −4 of genus zero, whose integer points are the Fibonacci–Lucas pairs.∎

The obstruction above the cube is integrality. The curves carry rational points of infinite order (rank 1 on rungs 2 and 3, rank 2 on rungs 4 and 5, by PARI 2-descent, E1), and on rung 2 the rational spin *j* = 98/1501 lands both roots, at 2*J*+1 = 2321/1501 and 5519/1501.

P6

### The Fibonacci count

In V*j*⊗3 = V*j* ⊗ (V0 ⊕ ⋯ ⊕ V2*j*), a spin *J* with *j* ≤ *J* ≤ 3*j* occurs once for each *L* with *J* − *j* ≤ *L* ≤ 2*j*, so 3*j* − *J* + 1 times, and spin *j* occurs 2*j*+1 times. With 2*j*+1 = *Fk*, 2*J*+1 = *Lk* and *Lk* = *Fk* + 2*F**k*−1:

3*j* − *J* + 1 = (3*Fk* − *Lk*)/2 = *F**k*−2, dim ker = *Fk*² + *F**k*−2*Lk*

For odd *k*, *F**k*−2*Lk* = *F*2*k*−2 + 1, so *Fk*Ω = 1 + (*F*2*k*−2 + 1)/*Fk*² → 1 + √5/φ² = 3/φ.∎

Question the proofClaude · uses this page’s exact engine

## Ask about any step

Claude reads the theorem and proofs above and can run this page’s exact arithmetic, weighing a carrier or re-searching a rung, before it answers. Questions run on your own Claude account.

Your question

Connecting to Claude…

Evidence boundary

## What is proved, what is computed, what is open

E0 · proved

- The ladder: rational σ exactly on the Pell orders (P1).
- The chain of roots and its closed form (P2).
- No double landing on *n* = 25, 243, 2401 (P3, P4).
- Finitely many on every rung *k* ≥ 2; infinitely many, all Fibonacci–Lucas, on the cube (P5).
- The count *Fk*² + *F**k*−2*Lk* and the 3/φ limit (P6).

E1 · computed exactly

- Rungs 5–9: no double landing with 2*j*+1 \< 101000, searched from both roots.
- Pell classes from the LMM algorithm, checked against brute force for 2*j*+1 ≤ 20000.
- μ and σ² read off exact characters at *n* = 3, 25, 243, 2401.
- Elliptic ranks 1, 1, 2, 2 on rungs 2–5 by PARI 2-descent.

Open

- Rungs 5 and up above the search bound. Siegel’s theorem is ineffective; a complete answer per rung needs linear forms in logarithms. Conjecture: no rung above the cube ever lands twice.
- The moment rule is a chosen selector. The theorem says where it can act, not that it is the only natural rule.
- No physical identification is claimed.

MC-E47-MOMENT-LADDER/1.0 · research/e47/validation/e47_moment_ladder_certificate.py18 / 18 PASS · recorded run, 16 Oct 2026

- ladder: rational σ iff Pell, brute force to n = 300000
- σ = y·c on every rung
- upper root of rung k is lower root of rung k+1
- s = (1 + u)/2 and s = u·x factorisation
- moment lemma read off exact characters, n = 3, 25, 243, 2401
- n = 25, j = 2: kernel is the spin-5 sector only
- n = 25: the 9 : 1 proof, as a computation
- n = 243, 2401: the 441 = 21² wall
- every rung k ≥ 2 has genus one; the cube has genus zero
- Pell class enumeration equals brute force to 20000
- rungs 2–9: no double landing below 10¹⁰⁰⁰, both sides
- rational spin 98/1501 lands both roots on rung 2
- upper multiplicity F₍ₖ₋₂₎ from characters, k = 3…15
- dim ker = F_k² + F₍ₖ₋₂₎L_k to k = 121; 47 = 5² + 2·11
- F_k·Ω → 3/φ to 45 digits

```
python3 research/e47/validation/e47_moment_ladder_certificate.py            # rungs ≤ 6, about 10 s
python3 research/e47/validation/e47_moment_ladder_certificate.py --rungs 9  # rungs ≤ 9, about 2½ min
```

Built on the E47 corpus

## The way back

[Moment Selector theoremThe Fibonacci–Lucas carriers and the open boundary this page closes](https://github.com/nicholaskouns-create/E47-Kartekeya/blob/304116d156c7ebc784175eea095faed62dc97ef3/research/e47/E47_Moment_Selector_Theorem.md) [Casimir censusm = (1, 3, 5, 4, 3, 2, 1) and the unique two-sector selection of dimension 47](https://github.com/nicholaskouns-create/E47-Kartekeya/blob/304116d156c7ebc784175eea095faed62dc97ef3/research/e47/E47_Casimir_Census_Theorem.md) [Moment dynamicsThe cube contracts fastest: rate 15/17, five-step termination](https://github.com/nicholaskouns-create/E47-Kartekeya/blob/304116d156c7ebc784175eea095faed62dc97ef3/research/e47/E47_Moment_Dynamics_Theorem.md) [Selector certificateMC-E47-MOMENT-SELECTOR/1.0 · 13/13 PASS, re-run for this page](https://github.com/nicholaskouns-create/E47-Kartekeya/blob/304116d156c7ebc784175eea095faed62dc97ef3/research/e47/validation/e47_moment_selector_certificate.py) [E47 Flight DeckThe 125-dimensional state contracting onto the 47](https://e47-flight-deck.nicholaskouns.chatgpt.site/) [The Mathematical CityThe main portal: districts, labs, research index](https://nicholaskouns-create.github.io/website/)

The Moment Ladder · E47 corpus of Nicholas Shane Kouns · theorem, proofs and instrument by Claude, 16 October 2026.

Finite algebra and number theory only. Every figure on this page is recomputed in exact integer arithmetic when the page loads or when you ask.