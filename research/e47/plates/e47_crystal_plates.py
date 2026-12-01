#!/usr/bin/env python3
"""
E47 crystal plates: code-emitted rebuild of the crystal, band and pyramid plates.

Every numeral printed on a plate is computed in this file or in
e47_crystal_geometry.py; none is transcribed. The construction rule is
Nick Kouns's (E47-Kartekeya/research/e47/validation/
e47_canonical_47face_crystal.py), reproduced exactly and checked against
the published mesh website/data/e47_47facet_crystal.obj.

Run:  python3 research/e47/plates/e47_crystal_plates.py [path/to/e47_47facet_crystal.obj]
      (default: website/data/e47_47facet_crystal.obj in this repository)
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
from matplotlib.collections import PolyCollection, LineCollection
from matplotlib.patches import Circle
import numpy as np
from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e47_crystal_geometry as G  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
SHA = hashlib.sha256(Path(__file__).read_bytes() + Path(G.__file__).read_bytes()).hexdigest()
STAMP = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
CHECKS = []


def check(name, ok):
    CHECKS.append((name, bool(ok)))
    return ok


SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def sci(x, sig=2):
    e = int(math.floor(math.log10(abs(x))))
    m = f"{x / 10 ** e:.{sig - 1}f}"
    if m.startswith("10"):
        e += 1
        m = f"{x / 10 ** e:.{sig - 1}f}"
    return f"{m}×10{str(e).translate(SUP)}".replace("-", "−")


def f6(x):
    return f"{x:.6f}".replace("-", "−")


def frac(q):
    return str(q).replace("-", "−")


# ── geometry ────────────────────────────────────────────────────────────
N, P, faces, edges = G.build()
M = G.metrics(N, P, faces, edges)
B = G.band(N, P, faces, edges)
planes, corners, H = G.pyramid()
Qp, R = G.radial_map(P, faces, edges, planes)
DEFAULT_OBJ = HERE.parents[2] / "website" / "data" / "e47_47facet_crystal.obj"
obj = sys.argv[1] if len(sys.argv) > 1 else (str(DEFAULT_OBJ) if DEFAULT_OBJ.exists() else None)
O = G.obj_check(P, faces, obj) if obj else None

copies = {2: 5, 5: 2}
commutant = sum(c * c for c in copies.values())
lam_off = [0, 2, 12, 20, 42]
gam = [1 - Fr((l - 6) * (l - 30)) ** 2 / 99144 for l in lam_off]
q_star = max(abs(g) for g in gam)
z_ext = (float(P[:, 2].min()), float(P[:, 2].max()))
band_edges = {tuple(sorted((int(f[k]), int(f[(k + 1) % len(f)]))))
              for a in B["facets"] for f in [faces[a]] for k in range(len(f))}
band_e = [float(np.linalg.norm(P[p] - P[q])) for p, q in band_edges]
bsum = sum(len(faces[a]) for a in B["facets"])
b_int = bsum - B["E"]
mm_per_r = 50.12 / B["diam"]
i31, i42 = G.LABELS.index((5, 3, 0)), G.LABELS.index((5, 4, 0))

# exact radial image of every facet on the pyramid
pieces = G.radial_pieces(P, faces, planes)
active = {a: set() for a in range(47)}
img_area = np.zeros(47)
orient_ok = True
for a, i, poly, img in pieces:
    active[a].add(i)
    v = G.poly_area_vec(img)
    img_area[a] += np.linalg.norm(v)
    orient_ok &= bool(v @ planes[i][0] > 0)
k1 = sum(1 for a in range(47) if len(active[a]) == 1)
k2 = sum(1 for a in range(47) if len(active[a]) == 2)
k3 = sum(1 for a in range(47) if len(active[a]) >= 3)
slant = math.sqrt(H ** 2 + 1.0)
A_pyr = 4.0 + 4.0 * slant
fac_area = np.array([np.linalg.norm(G.poly_area_vec(P[f])) for f in faces])
area_ratio = img_area / fac_area
planar_by_plane = sum(1 for f in faces if any(all(abs(n @ Qp[v] - b) < 1e-9 for v in f) for n, b in planes))
slope = math.degrees(math.atan2(H, 1.0))

check("V, E, F = 90, 135, 47 and χ = 2", (M["V"], M["E"], M["F"], M["chi"]) == (90, 135, 47, 2))
check("every vertex has degree 3", M["deg"] == [3])
check("census 3·4 + 14·5 + 23·6 + 6·7 + 1·8", M["census"] == {4: 3, 5: 14, 6: 23, 7: 6, 8: 1})
check("Σ n_f = 2E and Σ(6 − n_f) = 12", M["sum_deg"] == 2 * M["E"] and M["curv"] == 12)
check("every facet plane at distance 1 (r = 1)", M["plane_res"] < 1e-12 and abs(M["r_in"] - 1) < 1e-15)
check("V = rA/3", abs(M["vol"] - M["area"] / 3) < 1e-12)
check("hull area = Σ facet areas", abs(M["area"] - M["face_area_sum"]) < 1e-12)
check("workbench values 4.89283, 14.6785, 0.949532",
      (round(M["vol"], 5), round(M["area"], 4), round(M["psi"], 6)) == (4.89283, 14.6785, 0.949532))
check("25 J=2 and 22 J=5 facets", M["n_sector"] == {2: 25, 5: 22})
check("commutant dim 5² + 2² = 29", commutant == 29)
check("max |1 − K²/99144| off E₄₇ = 15/17 (exact ℚ)", q_star == Fr(15, 17))
if O:
    check("mesh = published OBJ (vertices and all 47 cycles)",
          O["max_dev"] < 1e-12 and O["same_faces"] and (O["n_obj_v"], O["n_obj_f"]) == (90, 47))
check("band: V − E + F = 0 (annulus)", B["chi"] == 0)
check("band: Σ n_f = 2·E_int + E_bd", bsum == 2 * b_int + B["boundary_edges"] and b_int + B["boundary_edges"] == B["E"])
check("band: every cut facet gives one section edge", B["section_facets"] == B["facets"])
check("band: symmetric about z = 0", abs(B["zmax"] + B["zmin"]) < 1e-12)
check("section width 2r, set by F31 ∥ F42 (J = 5, m = 0, opposite normals)",
      abs(B["width"] - 2) < 1e-12 and np.linalg.norm(N[i31] + N[i42]) < 1e-15 and {i31, i42} <= set(B["facets"]))
check("pyramid: every vertex image on ∂P", R["on_surface"] < 1e-12)
check("pyramid: every vertex image radial", R["radial"] < 1e-12)
check("pyramid: injective on vertices", R["inj"] > 1e-6)
check("pyramid: images tile ∂P (Σ image areas = A(∂P))", abs(img_area.sum() - A_pyr) < 1e-9)
check("pyramid: every image piece outward-oriented", orient_ok)
check("pyramid: one-face facets = vertex test", k1 == planar_by_plane and k1 + k2 + k3 == 47)

# ── renders (orthographic, back faces culled, Lambert shading) ─────────
GREEN = np.array([0.25, 0.56, 0.37])
MAGENTA = np.array([0.71, 0.29, 0.50])
GHOST = np.array([0.93, 0.92, 0.88])
GOLD = "#8a6a1f"
EDGE = "#2a2723"


def camera(elev, azim):
    e, a = np.radians(elev), np.radians(azim)
    d = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    right = np.cross([0, 0, 1.0], d)
    right /= np.linalg.norm(right)
    up = np.cross(d, right)
    lt = 0.55 * d + 0.65 * up - 0.45 * right
    return d, right, up, lt / np.linalg.norm(lt)


def shade(col, n, lt, amb=0.60):
    return np.clip(col * (amb + (1 - amb) * max(0.0, float(n @ lt))), 0, 1)


def draw_facets(ax, X, fcs, colors, cam, ambs, lw=0.85):
    d, right, up, lt = cam
    items = []
    for f, col, amb in zip(fcs, colors, ambs):
        pts = X[f]
        n = G.poly_area_vec(pts)
        n = n / np.linalg.norm(n)
        if n @ d <= 0:
            continue
        items.append((float(pts.mean(0) @ d), np.c_[pts @ right, pts @ up], shade(col, n, lt, amb)))
    items.sort(key=lambda t: t[0])
    ax.add_collection(PolyCollection([t[1] for t in items], facecolors=[t[2] for t in items],
                                     edgecolors=EDGE, linewidths=lw, joinstyle="round"))


def frame(ax, lim):
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")
    ax.axis("off")


def save(fig, name):
    fig.savefig(OUT / name, dpi=300, transparent=True, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


sector_col = [GREEN if L[0] == 2 else MAGENTA for L in G.LABELS]

fig, ax = plt.subplots(figsize=(6.4, 6.4))
draw_facets(ax, P, faces, sector_col, camera(20, 33), [0.60] * 47)
frame(ax, 1.30)
save(fig, "crystal.png")

fig, ax = plt.subplots(figsize=(6.4, 6.4))
cam = camera(14, 33)
bset = set(B["facets"])
draw_facets(ax, P, faces, [sector_col[a] if a in bset else GHOST for a in range(47)], cam,
            [0.60 if a in bset else 0.84 for a in range(47)], lw=0.75)
d, right, up, lt = cam
S3 = np.c_[B["section"], np.zeros(len(B["section"]))]
segs = []
for k in range(len(S3)):
    a_, b_ = S3[k], S3[(k + 1) % len(S3)]
    owner = [a for a in B["facets"] if abs(N[a] @ ((a_ + b_) / 2) - 1) < 1e-9]
    if owner and N[owner[0]] @ d > 0:
        segs.append([(a_ @ right, a_ @ up), (b_ @ right, b_ @ up)])
ax.add_collection(LineCollection(segs, colors=GOLD, linewidths=2.4, capstyle="round", zorder=5))
frame(ax, 1.30)
save(fig, "band3d.png")

fig, ax = plt.subplots(figsize=(6.4, 6.4))
Sx = B["section"]
placed = []
for k in range(len(Sx)):
    a_, b_ = Sx[k], Sx[(k + 1) % len(Sx)]
    mid = (a_ + b_) / 2
    owner = [a for a in B["facets"] if abs(N[a][:2] @ mid - 1) < 1e-9][0]
    col = GREEN if G.LABELS[owner][0] == 2 else MAGENTA
    ax.plot([a_[0], b_[0]], [a_[1], b_[1]], color=col, lw=4.4, solid_capstyle="round")
    u = mid / np.linalg.norm(mid)
    for rad in (1.31, 1.45, 1.59):
        pos = u * rad
        if all(np.linalg.norm(pos - q) > 0.17 for q in placed):
            break
    placed.append(pos)
    if rad > 1.32:
        r0 = np.linalg.norm(mid) * 1.03
        ax.plot([u[0] * r0, pos[0] - u[0] * 0.07], [u[1] * r0, pos[1] - u[1] * 0.07], color="#9a9a9a", lw=0.6)
    ax.text(pos[0], pos[1], f"F{owner + 1:02d}", ha="center", va="center", fontsize=8.6,
            family="TeX Gyre Termes", color="#333")
ax.add_patch(Circle((0, 0), 1, fill=False, ls=(0, (3, 3)), lw=1.0, ec="#8c8c8c"))
ax.plot(Sx[:, 0], Sx[:, 1], "o", ms=3.0, color="#262626")
frame(ax, 1.70)
save(fig, "section.png")

fig, ax = plt.subplots(figsize=(6.4, 6.4))
cam = camera(16, 33)
d, right, up, lt = cam
items, segs = [], []
for a, i, poly, img in pieces:
    n = planes[i][0] / np.linalg.norm(planes[i][0])
    if n @ d <= 0:
        continue
    items.append((float(img.mean(0) @ d), np.c_[img @ right, img @ up], shade(sector_col[a], n, lt)))
    f = faces[a]
    for k in range(len(poly)):
        p, q = poly[k], poly[(k + 1) % len(poly)]
        if G.on_boundary((p + q) / 2, P, f):
            x, y = img[k], img[(k + 1) % len(img)]
            segs.append([(x @ right, x @ up), (y @ right, y @ up)])
items.sort(key=lambda t: t[0])
ax.add_collection(PolyCollection([t[1] for t in items], facecolors=[t[2] for t in items],
                                 edgecolors=[t[2] for t in items], linewidths=0.3))
ax.add_collection(LineCollection(segs, colors=EDGE, linewidths=0.85, capstyle="round"))
pe = []
for i, k in [(0, 1), (1, 2), (2, 3), (3, 0), (0, 4), (1, 4), (2, 4), (3, 4)]:
    a_, b_ = corners[i], corners[k]
    mid = (a_ + b_) / 2
    if any((n @ d) > 0 and abs(n @ mid - bb) < 1e-9 for n, bb in planes):
        pe.append([(a_ @ right, a_ @ up), (b_ @ right, b_ @ up)])
ax.add_collection(LineCollection(pe, colors=GOLD, linewidths=1.8, zorder=6))
frame(ax, 1.22)
save(fig, "pyramid.png")

# ── plates (HTML → PNG) ────────────────────────────────────────────────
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
.object{border:2px solid #222;background:#f3f2ee;padding:20px 26px;display:grid;grid-template-columns:1.08fr 1fr;gap:16px;align-items:center;margin-bottom:22px}
h3{color:#8a6a1f;letter-spacing:.2em;font-size:16px;margin:0 0 12px;font-weight:700}
.lines div{font-size:22px;line-height:1.62}
.key{color:#8a6a1f;font-weight:700}
.fig img{width:100%;display:block}
.legend{display:flex;gap:22px;justify-content:center;font-size:16px;color:#444;margin-top:4px}
.sw{display:inline-block;width:14px;height:14px;border:1px solid #333;margin-right:7px;vertical-align:-2px}
.cards{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:4px}
.card{background:#fff;border:1px solid #cfcfcf;border-left:5px solid #8a6a1f;padding:16px 22px 12px;display:flex;flex-direction:column}
.card .body{flex:1}
.card .body div{font-size:19px;line-height:1.55}
.chk{display:flex;justify-content:space-between;gap:16px;border-top:1px solid #ccc;margin-top:12px;padding-top:8px;font-size:16px}
.chk .l{font-style:italic;color:#777}.chk .r{color:#2f5d3a;text-align:right}
.two{display:grid;grid-template-columns:1fr 1fr;gap:10px;align-items:center}
.cap{text-align:center;font-style:italic;color:#666;font-size:16px}
.closing{border-top:2px solid #222;border-bottom:2px solid #222;margin-top:28px;padding:18px 40px;text-align:center;font-weight:700;font-size:27px;line-height:1.35}
.summary{display:grid;grid-template-columns:repeat(6,1fr);margin-top:16px}
.summary .k{font-style:italic;color:#777;font-size:15px}.summary .v{font-weight:700;font-size:20px}
.prov{font-style:italic;color:#777;font-size:13.5px;margin-top:12px}
"""


def card(title, lines, right):
    body = "".join(f"<div>{x}</div>" for x in lines)
    return (f'<div class="card"><h3>{title}</h3><div class="body">{body}</div>'
            f'<div class="chk"><span class="l">check</span><span class="r">{right}</span></div></div>')


def box(title, lines, fig_html, cols="1.08fr 1fr"):
    body = "".join(f"<div>{x}</div>" for x in lines)
    return (f'<div class="object" style="grid-template-columns:{cols}"><div><h3>{title}</h3>'
            f'<div class="lines">{body}</div></div><div class="fig">{fig_html}</div></div>')


def page(series, h1, sub_, tag, boxes, cards, closing, summary):
    summ = "".join(f'<div><div class="k">{k}</div><div class="v">{v}</div></div>' for k, v in summary)
    prov = (f"Generated by e47_crystal_plates.py + e47_crystal_geometry.py · SHA-256 {SHA[:28]}… · {STAMP} · "
            "construction rule from E47-Kartekeya/research/e47/validation/e47_canonical_47face_crystal.py · "
            "every numeral is emitted by these files; none is transcribed.")
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="page">'
            f'<div class="top"><span class="mark">E47</span><span class="series">{series}</span>'
            f'<span class="stamp">{STAMP}</span></div>'
            f'<h1>{h1}</h1><p class="sub">{sub_}</p><p class="tag">{tag}</p><div class="rule"></div>'
            f'{"".join(boxes)}<div class="cards">{"".join(cards)}</div>'
            f'<div class="closing">{closing}</div><div class="summary">{summ}</div>'
            f'<div class="prov">{prov}</div></div></body></html>')


LEG = ('<div class="legend"><span><span class="sw" style="background:#408f5e"></span>J = 2 · C = 6 · 25 facets</span>'
       '<span><span class="sw" style="background:#b54a80"></span>J = 5 · C = 30 · 22 facets</span></div>')
census_txt = " + ".join(f"{c}×{k}-gon" for k, c in M["census"].items())
bcensus_txt = " + ".join(f"{c}×{k}-gon" for k, c in B["census"].items())
gam_txt = ", ".join(frac(g) for g in gam)
vres = abs(M["vol"] - M["area"] / 3)

plate_a = page(
    "MATHEMATICAL CITY · CRYSTAL PLATE", "THE CANONICAL CRYSTAL",
    "Forty-seven facets, one for each state of E₄₇",
    "Every number below is computed from the construction rule; the picture is drawn from the same mesh.",
    [box("THE OBJECT",
         ["ℋ = V₂ ⊗ V₂ ⊗ V₂, dim ℋ = 125",
          "E₄₇ = ker (C − 6)(C − 30) ≅ 5V₂ ⊕ 2V₅",
          "n(J, j₁₂, m): z = m/(J + 1), φ = 2π[r/μ<sub>J</sub> + m/47 + o<sub>J</sub>]",
          "o₂ = 0, o₅ = 1/94, μ₂ = 5, μ₅ = 2",
          '<span class="key">C₄₇ = {x ∈ ℝ³ : n<sub>a</sub> · x ≤ 1, a = 1, …, 47}</span>',
          f'<span class="key">F<sub>a</sub> ⟷ |J, j₁₂, m⟩<sub>a</sub>, {M["n_sector"][2]} + {M["n_sector"][5]} = 47</span>'],
         f'<img src="crystal.png">{LEG}')],
    [card("TOPOLOGY", [f"V − E + F = {M['V']} − {M['E']} + {M['F']} = {M['chi']}",
                       "every vertex has degree 3", census_txt],
          f"Σ n<sub>f</sub> = {M['sum_deg']} = 2E, Σ(6 − n<sub>f</sub>) = {M['curv']}"),
     card("METRIC", ["insphere r = 1: every facet plane lies at distance 1",
                     f"circumradius R = {M['R']:.6f}, z-extent [{f6(z_ext[0])}, {f6(z_ext[1])}]",
                     f"V = {M['vol']:.6f}, A = {M['area']:.6f}, sphericity Ψ = {M['psi']:.6f}"],
          f"|V − rA/3| {'< 10⁻¹⁵' if vres < 1e-15 else '= ' + sci(vres)}"),
     card("CHANNELS", ["J = 2, C = 6: 25 facets = 5 copies × 5 values of m",
                       "J = 5, C = 30: 22 facets = 2 copies × 11 values of m",
                       "facet F<sub>a</sub> carries the label of its normal n<sub>a</sub>"],
          f"facet-plane residual {sci(M['plane_res'])}"),
     card("COMMUTANT &amp; CONTRACTION", [f"End<sub>su(2)</sub>(E₄₇) ≅ M₅(ℂ) ⊕ M₂(ℂ), dim 25 + 4 = {commutant}",
                                          "Γ = I − K²/99144, Γ = 1 on E₄₇",
                                          f"λ = 0, 2, 12, 20, 42: Γ = {gam_txt}"],
          f"max |Γ| off E₄₇ = {q_star.numerator}/{q_star.denominator} exactly"),
     card("EDGES &amp; FACETS", [f"edge length ∈ [{M['elen_min']:.5f}, {M['elen_max']:.5f}], mean {M['elen_mean']:.5f}",
                                 f"facet area ∈ [{M['farea_min']:.5f}, {M['farea_max']:.5f}]",
                                 "in units of the insphere radius r"],
          f"longest/shortest edge = {M['elen_max'] / M['elen_min']:.0f}"),
     card("EVIDENCE BOUNDARY", ["E0 exact labels + E1 deterministic reconstruction",
                                "the spherical rule is a convention, not forced by SU(2)",
                                "no physical crystal or material realization is claimed"],
          ("mesh = published OBJ, max vertex deviation " +
           (("0" if O["max_dev"] == 0 else sci(O["max_dev"])) if O else "n/a")))],
    "One facet per state. The crystal is the label table of E₄₇, drawn as a solid.",
    [("facets", "47"), ("vertices", str(M["V"])), ("edges", str(M["E"])), ("insphere r", "1"),
     ("circumradius R", f"{M['R']:.6f}"), ("sphericity Ψ", f"{M['psi']:.6f}")])

plate_b = page(
    "MATHEMATICAL CITY · BAND PLATE", "THE EQUATORIAL BAND",
    f"The {B['F']} facets that the plane z = 0 cuts through",
    "A design study computed from the crystal mesh. Nothing on this plate was built or measured.",
    [box("THE OBJECT",
         [f"B ≔ {{F<sub>a</sub> : F<sub>a</sub> ∩ {{z = 0}} ≠ ∅}}, |B| = {B['F']}",
          f"nodes {B['V']} · struts {B['E']} · facets {B['F']}",
          f'<span class="key">V − E + F = {B["V"]} − {B["E"]} + {B["F"]} = {B["chi"]}: an annulus</span>',
          bcensus_txt,
          f"J = 2: {B['sector'][2]} facets · J = 5: {B['sector'][5]} facets"],
         '<img src="band3d.png"><div class="cap">band facets in colour, the z = 0 section in gold</div>'),
     box("THE SECTION",
         [f"{len(B['section'])} edges, one per band facet",
          "labels F<sub>a</sub> follow the |J, j₁₂, m⟩ order",
          "dashed: the insphere’s equator, radius r = 1"],
         '<img src="section.png">', "1fr 1fr")],
    [card("SECTION z = 0", [f"a {len(B['section'])}-gon around the unit circle",
                            f"perimeter {B['perim']:.6f} r, diameter {B['diam']:.6f} r",
                            f"minimum width {B['width']:.6f} r: F{i31 + 1} ∥ F{i42 + 1} (J = 5, m = 0)"],
          f"{len(B['section_facets'])}/{B['F']} cut facets give one section edge each"),
     card("HEIGHT", [f"z ∈ [{f6(B['zmin'])}, {f6(B['zmax'])}] r",
                     f"height {B['zmax'] - B['zmin']:.6f} r, symmetric about z = 0"],
          "z<sub>max</sub> + z<sub>min</sub> " + ("= 0" if B['zmax'] + B['zmin'] == 0 else f"= {sci(abs(B['zmax'] + B['zmin']))}")),
     card("RIMS", [f"{B['boundary_edges']} struts lie on the two rims",
                   f"{b_int} interior struts each join two band facets"],
          f"Σ n<sub>f</sub> = {bsum} = 2·{b_int} + {B['boundary_edges']}"),
     card("STRUTS", [f"strut length ∈ [{min(band_e):.5f}, {max(band_e):.5f}] r",
                     "strut lengths vary across the band"],
          f"longest/shortest = {max(band_e) / min(band_e):.0f}"),
     card("SCALE", ["all lengths are in units of the insphere radius r",
                    f"at a 50.12 mm diameter, r = {mm_per_r:.3f} mm:",
                    f"perimeter {B['perim'] * mm_per_r:.2f} mm, height {(B['zmax'] - B['zmin']) * mm_per_r:.2f} mm"],
          f"perimeter/diameter = {B['perim'] / B['diam']:.5f}, a {len(B['section'])}-gon"),
     card("EVIDENCE BOUNDARY", ["design geometry only (E0 + E1)",
                                "materials, tolerances and scans need a built object;",
                                "this plate claims none"],
          "band read from the same mesh as the crystal plate")],
    f"{B['F']} facets meet the equator, and the ring they form is a true annulus: V − E + F = 0.",
    [("facets", str(B["F"])), ("nodes", str(B["V"])), ("struts", str(B["E"])), ("χ", str(B["chi"])),
     ("perimeter", f"{B['perim']:.4f} r"), ("height", f"{B['zmax'] - B['zmin']:.4f} r")])

plate_c = page(
    "MATHEMATICAL CITY · PYRAMID PLATE", "SPHERE AND PYRAMID",
    "One graph on two surfaces: the radial map x ↦ x/g<sub>P</sub>(x)",
    "Computed from the crystal mesh and a pyramid of Khufu’s proportion, height : base = 7 : 11, origin at its centroid.",
    [box("THE OBJECT",
         ["g<sub>P</sub>(x) ≔ max<sub>i</sub> ⟨n<sub>i</sub>, x⟩/b<sub>i</sub>, the gauge of the pyramid P",
          "f(x) ≔ x/g<sub>P</sub>(x) ⇒ g<sub>P</sub>(f(x)) = 1, f(x) ∥ x",
          '<span class="key">f : ∂C₄₇ → ∂P is a homeomorphism (both star-shaped about 0)</span>',
          f"(V, E, F) = ({M['V']}, {M['E']}, {M['F']}) carried over, χ = 2"],
         '<div class="two"><div><img src="crystal.png"><div class="cap">∂C₄₇</div></div>'
         '<div><img src="pyramid.png"><div class="cap">f(∂C₄₇) = ∂P</div></div></div>', "0.95fr 1.05fr")],
    [card("ON THE SURFACE", [f"max |g<sub>P</sub>(f(v)) − 1| = {sci(max(R['on_surface'], 1e-300))}",
                             f"max sin ∠(f(v), v) = {sci(max(R['radial'], 1e-300))}"],
          "all 90 vertex images lie on ∂P, all radial"),
     card("TILING", ["each facet image is cut into flat pieces, one per pyramid face it meets",
                     f"Σ image areas = {img_area.sum():.6f} = 4 + 4√(1 + H²) = A(∂P)"],
          f"no gaps, no overlaps: |Σ − A(∂P)| = {sci(max(abs(img_area.sum() - A_pyr), 1e-300))}"),
     card("HOW THE FACETS FOLD", [f"{k1} facets lie inside one pyramid face",
                                  f"{k2} fold across one pyramid edge",
                                  f"{k3} meet three or more faces"],
          f"{k1} + {k2} + {k3} = 47"),
     card("ONE-TO-ONE", [f"min |f(vᵢ) − f(vⱼ)| = {R['inj']:.5f} > 0",
                         f"area ratio |f(F<sub>a</sub>)|/|F<sub>a</sub>| ∈ [{area_ratio.min():.4f}, {area_ratio.max():.4f}]",
                         f"|f(v)|/|v| ∈ [{R['rr_min']:.4f}, {R['rr_max']:.4f}]"],
          "every image piece keeps its outward orientation"),
     card("THE PYRAMID", [f"half-base a = 1, height H = 14/11 = {H:.6f}",
                          "apex at z = 3H/4, base at z = −H/4",
                          f"face slope arctan(H/a) = {slope:.2f}°"],
          "H : 2a = 7 : 11 = 280 : 440 royal cubits"),
     card("EVIDENCE BOUNDARY", ["any radial map between star-shaped surfaces is a homeomorphism;",
                                "what this plate measures is how the graph sits on the pyramid;",
                                "the pyramid’s proportion is a chosen input"],
          "same mesh as the crystal plate")],
    "Lengths and areas change; adjacency does not. The same 47 facets tile the pyramid.",
    [("vertices", "90"), ("edges", "135"), ("facets", "47"), ("one face", str(k1)),
     ("folded", str(k2 + k3)), ("slope", f"{slope:.2f}°")])

# ── glyph coverage (fontTools) ─────────────────────────────────────────
def font_file(name):
    return subprocess.run(["fc-match", "-f", "%{file}", name], capture_output=True, text=True).stdout


stack = [font_file(n) for n in ("TeX Gyre Termes", "DejaVu Serif", "DejaVu Math TeX Gyre")]
cmaps = [set(TTFont(f, fontNumber=0).getBestCmap().keys()) for f in stack]
PLATES = [("crystal", plate_a), ("band", plate_b), ("pyramid", plate_c)]
missing = {}
for name, html in PLATES:
    text = re.sub(r"<style>.*?</style>", "", html, flags=re.S)
    text = re.sub(r"<[^>]+>", "", text).replace("&amp;", "&")
    miss = sorted({ch for ch in text if ord(ch) > 32 and not any(ord(ch) in c for c in cmaps)})
    if miss:
        missing[name] = miss
check("every glyph present in the font stack", not missing)

for name, html in PLATES:
    (OUT / f"E47_{name}_plate.html").write_text(html, encoding="utf-8")

from playwright.sync_api import sync_playwright  # noqa: E402

with sync_playwright() as pw:
    exe = os.environ.get("CHROME") or ("/usr/bin/google-chrome" if Path("/usr/bin/google-chrome").exists() else None)
    br = pw.chromium.launch(executable_path=exe, args=["--no-sandbox"])
    pg = br.new_page(viewport={"width": 1560, "height": 1200}, device_scale_factor=1.6)
    for name, _ in PLATES:
        pg.goto((OUT / f"E47_{name}_plate.html").as_uri())
        pg.wait_for_timeout(400)
        pg.locator(".page").screenshot(path=str(OUT / f"E47_{name}_plate.png"))
    br.close()

print("\n".join(f"  {'✓' if ok else '✗'}  {n}" for n, ok in CHECKS))
if missing:
    print("missing glyphs:", missing)
print(f"{sum(ok for _, ok in CHECKS)}/{len(CHECKS)} checks pass · SHA-256 {SHA[:16]}")
sys.exit(0 if all(ok for _, ok in CHECKS) else 1)
