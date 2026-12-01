#!/usr/bin/env python3
"""
E47 framework plate: code-emitted rebuild of "Unified Operator-Theoretic
Framework for Invariant Subspaces".

Every curve is computed on the 125-dimensional carrier V2⊗V2⊗V2 with
P = P47, the projector onto ker (C−6)(C−30). Every numeral is emitted by
this file; none is transcribed.

Run:  python3 research/e47/plates/e47_framework_plate.py
Needs: numpy scipy matplotlib fonttools playwright (+ Chrome)
"""
import datetime
import os
import hashlib
import math
import re
import subprocess
import sys
from fractions import Fraction as Fr
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from fontTools.ttLib import TTFont
from scipy.linalg import expm

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
SHA = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
STAMP = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
CHECKS = []
SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def check(name, ok):
    CHECKS.append((name, bool(ok)))


def sci(x, sig=3):
    e = int(math.floor(math.log10(abs(x))))
    m = f"{x / 10 ** e:.{sig - 1}f}"
    if m.startswith("10"):
        e += 1
        m = f"{x / 10 ** e:.{sig - 1}f}"
    return f"{m}×10{str(e).translate(SUP)}".replace("-", "−")


# ── carrier ─────────────────────────────────────────────────────────────
def spin_ops(j):
    m = np.arange(j, -j - 1, -1, dtype=float)
    Jp = np.diag(np.sqrt(j * (j + 1) - m[1:] * (m[1:] + 1)), k=1)
    return [(Jp + Jp.T) / 2, (Jp - Jp.T) / 2j, np.diag(m)]


I5 = np.eye(5)


def site(op, k):
    mats = [I5, I5, I5]
    mats[k] = op
    return np.kron(np.kron(mats[0], mats[1]), mats[2])


jx, jy, jz = spin_ops(2)
Jt = [sum(site(o, k) for k in range(3)) for o in (jx, jy, jz)]
C = sum(A @ A for A in Jt).real
lam, V = np.linalg.eigh(C)
lam_r = np.round(lam).astype(int)
P = V[:, np.isin(lam_r, [6, 30])] @ V[:, np.isin(lam_r, [6, 30])].T
I = np.eye(125)
Q = I - P
vals, dims = np.unique(lam_r, return_counts=True)
check("spectrum {0,2,6,12,20,30,42}, dims (1,9,25,28,27,22,13)",
      vals.tolist() == [0, 2, 6, 12, 20, 30, 42] and dims.tolist() == [1, 9, 25, 28, 27, 22, 13])
check("rank P = 47, P² = P", round(np.trace(P)) == 47 and np.abs(P @ P - P).max() < 1e-12)


def leak(T):
    return float(np.linalg.svd(Q @ T @ P, compute_uv=False)[0])


# ── leakage classes ─────────────────────────────────────────────────────
deltas = np.logspace(-4, -0.5, 15)
Ax, Ay, Az = site(jx, 0), site(jy, 0), site(jz, 0)
coll = [leak(expm(-1j * d * Jt[0])) for d in deltas]
single = [leak(expm(-1j * d * Ax)) for d in deltas]
loop = [leak(expm(-1j * d * Ax) @ expm(-1j * d * Az) @ expm(1j * d * Ax) @ expm(1j * d * Az)) for d in deltas]
c1 = leak(Ax)                     # ‖(I−P) J_x⁽¹⁾ P‖
c2 = leak(Ay)                     # ‖(I−P) J_y⁽¹⁾ P‖, the loop's δ² coefficient
small = deltas <= 1e-2
s1 = np.polyfit(np.log(deltas[small]), np.log(np.array(single)[small]), 1)[0]
s2 = np.polyfit(np.log(deltas[small]), np.log(np.array(loop)[small]), 1)[0]
r1 = single[0] / (deltas[0] * c1)
r2 = loop[0] / (deltas[0] ** 2 * c2)
check("collective rotation: Δ at machine zero", max(coll) < 1e-13)
check("single-site rotation: slope 1, Δ/δ → ‖(I−P)J_x⁽¹⁾P‖", abs(s1 - 1) < 1e-3 and abs(r1 - 1) < 1e-6)
check("rotation loop: slope 2, Δ/δ² → ‖(I−P)J_y⁽¹⁾P‖", abs(s2 - 2) < 1e-3 and abs(r2 - 1) < 1e-3)
check("loop is I − δ²[A,B] + O(δ³) with [J_x⁽¹⁾, J_z⁽¹⁾] = −iJ_y⁽¹⁾", np.abs(Ax @ Az - Az @ Ax + 1j * Ay).max() < 1e-12)
check("first-order term of the collective rotation vanishes: (I−P)J_xP = 0", leak(Jt[0]) < 1e-12)

# ── contraction ─────────────────────────────────────────────────────────
K = (C - 6 * I) @ (C - 30 * I)
Gm = I - K @ K / 99144
ns = list(range(0, 221, 10))
pw, Gn, conv = 0, I.copy(), []
for n in ns:
    while pw < n:
        Gn = Gn @ Gm
        pw += 1
    conv.append(float(np.linalg.svd(Gn - P, compute_uv=False)[0]))
exact = [float(Fr(15, 17) ** n) for n in ns]
check("‖Γⁿ − P₄₇‖₂ = (15/17)ⁿ for n = 0…220 (matrix powers)",
      all(abs(a - b) <= 1e-2 * b + 1e-15 for a, b in zip(conv[1:], exact[1:])))
q111, q220 = float(Fr(15, 17) ** 111), float(Fr(15, 17) ** 220)
copies = [d // (2 * J + 1) for J, d in zip(range(7), dims.tolist())]
commutant = copies[2] ** 2 + copies[5] ** 2
check("E₄₇ ≅ 5V₂ ⊕ 2V₅, commutant dim 5² + 2² = 29 (Schur)", (copies[2], copies[5], commutant) == (5, 2, 29))

# ── figures ─────────────────────────────────────────────────────────────
GREEN, MAGENTA, GRAY, GOLD = "#3f8e5e", "#b44a7f", "#9a958b", "#8a6a1f"
plt.rcParams.update({"font.family": ["TeX Gyre Termes", "DejaVu Serif"], "mathtext.fontset": "stix", "font.size": 11})


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors="#333")
    ax.grid(True, which="major", color="#d9d6ce", lw=0.6)


fig, ax = plt.subplots(figsize=(6.4, 4.6))
ax.loglog(deltas, single, "o-", color=GREEN, ms=4, lw=1.6, label="single-site rotation  (slope %.3f)" % s1)
ax.loglog(deltas, loop, "s-", color=MAGENTA, ms=4, lw=1.6, label="rotation loop  (slope %.3f)" % s2)
ax.loglog(deltas, np.maximum(coll, 1e-17), "^-", color=GRAY, ms=4, lw=1.2, label="collective rotation  (machine zero)")
ax.set_xlabel("perturbation δ")
ax.set_ylabel("leakage Δ = ‖(I − P)T P‖₂")
ax.set_ylim(1e-17, 3)
style(ax)
ax.legend(frameon=False, fontsize=9.5, loc="upper left")
fig.savefig(OUT / "leakage.png", dpi=300, transparent=True, bbox_inches="tight")
plt.close(fig)

fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 3.6), gridspec_kw={"width_ratios": [1, 1.25]})
cols = [GREEN if J == 2 else MAGENTA if J == 5 else GRAY for J in range(7)]
a1.bar(range(7), dims, color=cols, width=0.68)
for J, d in enumerate(dims):
    a1.text(J, d + 0.8, str(d), ha="center", fontsize=9, color="#333")
a1.set_xticks(range(7), [f"{J}" for J in range(7)])
a1.set_xlabel("J  (λ = J(J + 1))")
a1.set_ylabel("dim of the λ-eigenspace")
a1.set_ylim(0, 33)
style(a1)
a2.semilogy(ns, conv, "o", color=GREEN, ms=3.5, label="‖Γⁿ − P₄₇‖₂, matrix powers")
a2.semilogy(ns, exact, "-", color=GOLD, lw=1.2, label="(15/17)ⁿ")
for n, q in [(111, q111), (220, q220)]:
    a2.annotate(f"n = {n}: {sci(q)}", (n, q), textcoords="offset points", xytext=(-112 if n == 220 else 8, 6),
                fontsize=9, color="#333")
a2.set_xlabel("iterations n")
style(a2)
a2.legend(frameon=False, fontsize=9, loc="lower left")
fig.tight_layout()
fig.savefig(OUT / "core.png", dpi=300, transparent=True, bbox_inches="tight")
plt.close(fig)

# ── plate ───────────────────────────────────────────────────────────────
CSS = """
*{box-sizing:border-box}
body{margin:0;background:#f6f5f1}
.page{width:1500px;margin:0 auto;padding:40px 58px 30px;background:#fbfaf7;border:1px solid #c8c8c8;
 font-family:"TeX Gyre Termes","DejaVu Serif","DejaVu Math TeX Gyre",serif;color:#1b1b1b}
sub{font-size:.7em;vertical-align:-.3em;line-height:0}
.top{display:flex;justify-content:space-between;align-items:baseline;border-bottom:2px solid #222;padding-bottom:10px}
.mark{color:#8a6a1f;font-weight:700;letter-spacing:.2em;font-size:20px}
.series{font-style:italic;letter-spacing:.22em;color:#555;font-size:16px}
.stamp{color:#555;font-size:15px}
h1{text-align:center;font-size:56px;margin:34px 0 6px;font-weight:700;letter-spacing:.01em}
.sub{text-align:center;font-size:27px;margin:0}
.tag{text-align:center;font-style:italic;color:#666;font-size:19px;margin:10px 0 18px}
.rule{width:34%;margin:0 auto 26px;border-top:1px solid #bbb}
.object{border:2px solid #222;background:#f3f2ee;padding:20px 26px;display:grid;gap:18px;align-items:center;margin-bottom:22px}
h3{color:#8a6a1f;letter-spacing:.2em;font-size:16px;margin:0 0 12px;font-weight:700}
.lines div{font-size:22px;line-height:1.62}
.key{color:#8a6a1f;font-weight:700}
.fig img{width:100%;display:block}
.cards{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:4px}
.card{background:#fff;border:1px solid #cfcfcf;border-left:5px solid #8a6a1f;padding:16px 22px 12px;display:flex;flex-direction:column}
.card .body{flex:1}
.card .body div{font-size:19px;line-height:1.55}
.chk{display:flex;justify-content:space-between;gap:16px;border-top:1px solid #ccc;margin-top:12px;padding-top:8px;font-size:16px}
.chk .l{font-style:italic;color:#777}.chk .r{color:#2f5d3a;text-align:right}
.closing{border-top:2px solid #222;border-bottom:2px solid #222;margin-top:28px;padding:18px 40px;text-align:center;font-weight:700;font-size:27px;line-height:1.35}
.summary{display:grid;grid-template-columns:repeat(6,1fr);margin-top:16px}
.summary .k{font-style:italic;color:#777;font-size:15px}.summary .v{font-weight:700;font-size:20px}
.prov{font-style:italic;color:#777;font-size:13.5px;margin-top:12px}
"""


def card(title, lines, right):
    body = "".join(f"<div>{x}</div>" for x in lines)
    return (f'<div class="card"><h3>{title}</h3><div class="body">{body}</div>'
            f'<div class="chk"><span class="l">check</span><span class="r">{right}</span></div></div>')


def box(title, lines, img, cols):
    body = "".join(f"<div>{x}</div>" for x in lines)
    return (f'<div class="object" style="grid-template-columns:{cols}"><div><h3>{title}</h3>'
            f'<div class="lines">{body}</div></div><div class="fig"><img src="{img}"></div></div>')


boxes = [
    box("THE DIAGNOSTIC",
        ["Δ(T) ≔ ‖(I − P)TP‖₂ on ℋ = V₂ ⊗ V₂ ⊗ V₂, P = P₄₇",
         "T = T₀ + δV + δ²W + …, [T₀, P] = 0",
         "⇒ Δ = δ‖(I − P)VP‖₂ + O(δ²)",
         '<span class="key">Δ = O(δ²) ⟺ (I − P)VP = 0; Δ ≡ 0 ⟸ [T, P] = 0</span>'],
        "leakage.png", "1fr 1.05fr"),
    box("THE E₄₇ CORE",
        ["spec C = {0, 2, 6, 12, 20, 30, 42}",
         "E₄₇ = ker (C − 6)(C − 30) ≅ 5V₂ ⊕ 2V₅, dim 47",
         "Γ = I − K²/99144",
         '<span class="key">‖Γⁿ − P₄₇‖₂ = (15/17)ⁿ</span>'],
        "core.png", "0.8fr 1.2fr"),
]
cards = [
    card("COLLECTIVE ROTATION", ["T = exp(−iδJ<sub>x</sub>), J<sub>x</sub> = Σ<sub>k</sub> J<sub>x</sub>⁽ᵏ⁾",
                                 "[J<sub>x</sub>, C] = 0 ⇒ [T, P] = 0 ⇒ Δ = 0 for every δ"],
         f"max Δ over the sweep = {sci(max(coll), 2)}"),
    card("SINGLE-SITE ROTATION", ["T = exp(−iδJ<sub>x</sub>⁽¹⁾): one carrier rotates alone",
                                  f"Δ = δ‖(I − P)J<sub>x</sub>⁽¹⁾P‖₂ + O(δ²), coefficient {c1:.6f}"],
         f"slope {s1:.4f}, Δ/δ at δ = 10⁻⁴: {single[0] / deltas[0]:.6f}"),
    card("ROTATION LOOP", ["T = e<sup>−iδA</sup>e<sup>−iδB</sup>e<sup>iδA</sup>e<sup>iδB</sup>, A = J<sub>x</sub>⁽¹⁾, B = J<sub>z</sub>⁽¹⁾",
                           "T = I − δ²[A, B] + O(δ³), [A, B] = −iJ<sub>y</sub>⁽¹⁾",
                           f"Δ = δ²‖(I − P)J<sub>y</sub>⁽¹⁾P‖₂ + O(δ³), coefficient {c2:.6f}"],
         f"slope {s2:.4f}"),
    card("CONTRACTION", ["off E₄₇, |1 − K²/99144| ≤ 15/17, with equality at λ = 12 and 42",
                         f"n = 111: {sci(q111)}; n = 220: {sci(q220)}"],
         "matrix powers match (15/17)ⁿ for n = 0…220"),
    card("MODULE AND ALGEBRA", ["E₄₇ ≅ 5V₂ ⊕ 2V₅ is a 47-dimensional module",
                                f"End<sub>su(2)</sub>(E₄₇) ≅ M₅(ℂ) ⊕ M₂(ℂ) is its {commutant}-dimensional commutant"],
         "Schur: dim = 5² + 2² = 29"),
    card("THE STATED EXAMPLES", ["bismuth A7 hinge modes, stated Δ ∝ δ²: the loop class,",
                                 "so their first-order term (I − P)VP must vanish",
                                 "woven ferroelectric domains, stated Δ ∝ ε: the generic class"],
         "their curves need their own models; none is plotted here"),
]
summary = [("dim ℋ", "125"), ("dim E₄₇", "47"), ("collective", "Δ = 0"), ("single site", f"slope {s1:.3f}"),
           ("loop", f"slope {s2:.3f}"), ("(15/17)²²⁰", sci(q220))]
summ = "".join(f'<div><div class="k">{k}</div><div class="v">{v}</div></div>' for k, v in summary)
prov = (f"Generated by e47_framework_plate.py · SHA-256 {SHA[:28]}… · {STAMP} · computed on the 125-dimensional carrier "
        "with P = P₄₇ · every numeral is emitted by this file; none is transcribed.")
html = (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="page">'
        '<div class="top"><span class="mark">E47</span><span class="series">MATHEMATICAL CITY · FRAMEWORK PLATE</span>'
        f'<span class="stamp">{STAMP}</span></div>'
        '<h1>THE LEAKAGE DIAGNOSTIC</h1>'
        '<p class="sub">How far an operator carries an invariant subspace out of itself</p>'
        '<p class="tag">Every curve is computed on the E₄₇ carrier. The first-order term decides the class: zero, linear or quadratic.</p>'
        f'<div class="rule"></div>{"".join(boxes)}<div class="cards">{"".join(cards)}</div>'
        '<div class="closing">Leakage is linear unless its first-order term vanishes; then it is quadratic. '
        'With a symmetry it is zero.</div>'
        f'<div class="summary">{summ}</div><div class="prov">{prov}</div></div></body></html>')


def font_file(name):
    return subprocess.run(["fc-match", "-f", "%{file}", name], capture_output=True, text=True).stdout


cmaps = [set(TTFont(font_file(n), fontNumber=0).getBestCmap().keys())
         for n in ("TeX Gyre Termes", "DejaVu Serif", "DejaVu Math TeX Gyre")]
text = re.sub(r"<[^>]+>", "", re.sub(r"<style>.*?</style>", "", html, flags=re.S))
miss = sorted({ch for ch in text if ord(ch) > 32 and not any(ord(ch) in c for c in cmaps)})
check("every glyph present in the font stack", not miss)
(OUT / "E47_framework_plate.html").write_text(html, encoding="utf-8")

from playwright.sync_api import sync_playwright  # noqa: E402

with sync_playwright() as pw:
    exe = os.environ.get("CHROME") or ("/usr/bin/google-chrome" if Path("/usr/bin/google-chrome").exists() else None)
    br = pw.chromium.launch(executable_path=exe, args=["--no-sandbox"])
    pg = br.new_page(viewport={"width": 1560, "height": 1200}, device_scale_factor=1.6)
    pg.goto((OUT / "E47_framework_plate.html").as_uri())
    pg.wait_for_timeout(400)
    pg.locator(".page").screenshot(path=str(OUT / "E47_framework_plate.png"))
    br.close()

print("\n".join(f"  {'✓' if ok else '✗'}  {n}" for n, ok in CHECKS))
if miss:
    print("missing glyphs:", miss)
print(f"{sum(ok for _, ok in CHECKS)}/{len(CHECKS)} checks pass · c1={c1:.6f} c2={c2:.6f} s1={s1:.5f} s2={s2:.5f}")
sys.exit(0 if all(ok for _, ok in CHECKS) else 1)
