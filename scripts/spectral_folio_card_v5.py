#!/usr/bin/env python3
"""Spectral Folio link-share card, v5 (15 December 2026).

Same grammar as the v4 renderer (scripts/spectral_folio_card.py): 1200 x 630, ivory field with a
hairline frame, deep-teal illustration field on the right, AIMS masthead, serif title, teal deck,
collection / Spectral Folio imprint.  v5 adds what the bespoke cards (Phonon, Inertial Cryptography)
already had: reviewed text instead of truncated descriptions, a panel kicker and foot, and a schematic
drawn for the page's own subject.  The panel drawings are schematic unless their foot says otherwise.

  python scripts/spectral_folio_card_v5.py scripts/spectral_folio_texts/cards-v5-2026-12-15.json OUT_DIR [key ...]

Needs cairocffi and Pillow, and the DejaVu fonts the v4 renderer uses; fontTools, when installed, checks that every
string on a card has a glyph in its face. Each key's PNG is written to OUT_DIR/<file> as named in the JSON.
"""
import math, sys, unicodedata
from pathlib import Path
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
PAPER, INK, TEAL, MINT, APRICOT, RULE, DIM = '#f6f4ed', '#152727', '#103b3c', '#99f4cc', '#ffad68', '#b5c0b7', '#49716c'
SOFT, FAINT = '#a9c9bd', '#24585a'
DJ = Path('/usr/share/fonts/truetype/dejavu')
SANS, SERIF, MONO, MATH = DJ / 'DejaVuSans.ttf', DJ / 'DejaVuSerif.ttf', DJ / 'DejaVuSansMono.ttf', DJ / 'DejaVuMathTeXGyre.ttf'
PX, PY0, PX1, PY1 = 790, 36, 1163, 593          # panel
CX, CY = 977, 296                               # panel drawing centre


def rgb(h, a=1.0):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


_cmap = {}
def covers(path, text):
    """Characters of text that the face at path cannot draw (empty when fontTools is not installed)."""
    if path not in _cmap:
        try:
            from fontTools.ttLib import TTFont
        except ImportError:
            _cmap[path] = None
        else:
            _cmap[path] = set(TTFont(str(path)).getBestCmap())
    if _cmap[path] is None:
        return []
    return [c for c in text if not c.isspace() and ord(c) not in _cmap[path]]


# ───────────────────────── panel drawings (cairo) ─────────────────────────
def stroke(cr, col, w=2.0, a=1.0):
    cr.set_source_rgba(*rgb(col, a)); cr.set_line_width(w); cr.stroke()


def dot(cr, x, y, r, col, a=1.0):
    cr.arc(x, y, r, 0, math.tau); cr.set_source_rgba(*rgb(col, a)); cr.fill()


def wave(cr, x0, x1, y, amp, k, ph, n=240):
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        cr.line_to(x, y + amp * math.sin(k * (x - x0) + ph)) if i else cr.move_to(x, y + amp * math.sin(ph))


def m_crossed(cr, L):
    # two fermion lines with a crossed pair of exchange lines (schematic crossed kernel)
    for y in (CY - 95, CY + 95):
        cr.move_to(CX - 140, y); cr.line_to(CX + 140, y); stroke(cr, SOFT, 2)
        for x in (CX - 105, CX + 105):  # arrows
            cr.move_to(x - 7, y - 6); cr.line_to(x + 5, y); cr.line_to(x - 7, y + 6); stroke(cr, SOFT, 2)
    a, b = (CX - 70, CY - 95), (CX + 70, CY + 95)
    c, d = (CX + 70, CY - 95), (CX - 70, CY + 95)
    for (x0, y0), (x1, y1), col in ((a, b, APRICOT), (c, d, MINT)):
        ln = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / ln, (y1 - y0) / ln
        for i in range(161):
            t = i / 160; s = 7 * math.sin(t * 9 * math.tau)
            x, y = x0 + (x1 - x0) * t - uy * s, y0 + (y1 - y0) * t + ux * s
            cr.line_to(x, y) if i else cr.move_to(x, y)
        stroke(cr, col, 2.2)
    for x, y in (a, b, c, d):
        dot(cr, x, y, 6.5, PAPER)
    cr.arc(CX, CY - 20, 128, math.radians(205), math.radians(335)); stroke(cr, DIM, 1.4, .9)


def m_census(cr, L, lit=47, cols=11):
    for j in range(125):
        x = CX - 130 + (j % cols) * 26; y = CY - 145 + (j // cols) * 24
        on = (j * 47) % 125 < lit
        if on:
            dot(cr, x, y, 6.2, MINT)
        else:
            cr.arc(x, y, 5.2, 0, math.tau); stroke(cr, APRICOT, 1.6, .85)


def m_qsp(cr, L):
    ys = {'sig': CY - 70, 'reg': CY + 10, 'lcu': CY + 100}
    x0, x1 = 866, 1140
    for k, y in ys.items():
        if k == 'reg':
            for dy in (-4, 0, 4):
                cr.move_to(x0, y + dy); cr.line_to(x1, y + dy)
            stroke(cr, SOFT, 1.1)
        else:
            cr.move_to(x0, y); cr.line_to(x1, y); stroke(cr, SOFT, 1.6)
    x = 888; step = 30.5
    for i in range(9):
        cx = x + i * step
        if i % 2 == 0:   # Z(phi) on the signal ancilla
            cr.rectangle(cx - 11, ys['sig'] - 11, 22, 22); cr.set_source_rgba(*rgb(TEAL)); cr.fill_preserve(); stroke(cr, APRICOT, 2)
        else:            # W(A) on signal + register
            cr.rectangle(cx - 10, ys['sig'] - 14, 20, ys['reg'] - ys['sig'] + 28); cr.set_source_rgba(*rgb(MINT, .92)); cr.fill()
    for cx in (874, 1132):   # LCU ancilla Hadamards and controls
        cr.rectangle(cx - 10, ys['lcu'] - 10, 20, 20); cr.set_source_rgba(*rgb(TEAL)); cr.fill_preserve(); stroke(cr, SOFT, 1.6)
    for cx in (x + 2 * step, x + 6 * step):
        dot(cr, cx, ys['lcu'], 5.5, APRICOT); cr.move_to(cx, ys['lcu']); cr.line_to(cx, ys['reg'] + 6); stroke(cr, APRICOT, 1.6)


SECTORS = [(0, 1), (2, 9), (6, 25), (12, 28), (20, 27), (30, 22), (42, 13)]
def m_sectors(cr, L):
    base = CY + 118
    for i, (lam, n) in enumerate(SECTORS):
        x = CX - 132 + i * 44
        lit = lam in (6, 30)
        for k in range(n):
            y = base - k * 8.6
            if lit: dot(cr, x, y, 3.4, MINT)
            else: dot(cr, x, y, 2.6, DIM, 1)
        cr.move_to(x - 14, base + 14); cr.line_to(x + 14, base + 14); stroke(cr, SOFT if lit else DIM, 1.4)


def m_rain(cr, L):
    pass   # glyphs are typeset with the text pass


def m_decagon(cr, L):
    pts = [(CX + 118 * math.cos(-math.pi / 2 + i * math.tau / 10), CY - 6 + 118 * math.sin(-math.pi / 2 + i * math.tau / 10)) for i in range(10)]
    for i, (x, y) in enumerate(pts):
        x2, y2 = pts[(i + 3) % 10]; cr.move_to(x, y); cr.line_to(x2, y2); stroke(cr, FAINT, 1.3)
    for i, (x, y) in enumerate(pts):
        x2, y2 = pts[(i + 1) % 10]; cr.move_to(x, y); cr.line_to(x2, y2); stroke(cr, DIM, 1.6)
        cr.move_to(x, y); cr.line_to(CX, CY - 6); stroke(cr, MINT if i % 2 == 0 else APRICOT, 1.4, .75)
    for i, (x, y) in enumerate(pts):
        dot(cr, x, y, 8, TEAL); cr.arc(x, y, 8, 0, math.tau); stroke(cr, MINT if i % 2 == 0 else APRICOT, 2)
    dot(cr, CX, CY - 6, 9, PAPER)


def m_qec(cr, L):
    cr.save(); cr.translate(CX, CY - 4); cr.scale(1.0, .78)
    cr.arc(0, 0, 150, 0, math.tau); cr.restore(); stroke(cr, SOFT, 1.4)
    cr.save(); cr.translate(CX - 28, CY + 6); cr.scale(1.0, .66)
    cr.arc(0, 0, 82, 0, math.tau); cr.restore(); cr.set_source_rgba(*rgb(MINT, .18)); cr.fill_preserve(); stroke(cr, MINT, 2)
    p, q = (CX - 40, CY + 2), (CX + 92, CY - 70)
    cr.move_to(*p); cr.curve_to(CX + 0, CY - 60, CX + 40, CY - 86, q[0] - 10, q[1] + 2); stroke(cr, APRICOT, 2.4)
    cr.move_to(q[0] - 18, q[1] - 6); cr.line_to(q[0] - 2, q[1]); cr.line_to(q[0] - 16, q[1] + 11); stroke(cr, APRICOT, 2.4)
    cr.move_to(*q); cr.curve_to(CX + 130, CY + 30, CX + 40, CY + 70, p[0] + 12, p[1] + 9); stroke(cr, MINT, 2.4)
    cr.move_to(p[0] + 22, p[1] + 20); cr.line_to(p[0] + 8, p[1] + 8); cr.line_to(p[0] + 26, p[1] + 4); stroke(cr, MINT, 2.4)
    dot(cr, *p, 7, PAPER); dot(cr, *q, 6, APRICOT)


def m_pipeline(cr, L):
    ys = [CY - 150 + i * 72 for i in range(5)]
    for i, y in enumerate(ys):
        if i < 4:
            cr.move_to(CX, y + 22); cr.line_to(CX, ys[i + 1] - 22); stroke(cr, DIM, 1.8)
            cr.move_to(CX - 6, ys[i + 1] - 30); cr.line_to(CX, ys[i + 1] - 22); cr.line_to(CX + 6, ys[i + 1] - 30); stroke(cr, DIM, 1.8)
        col = [SOFT, MINT, APRICOT, MINT, APRICOT][i]
        cr.rectangle(CX - 120, y - 20, 240, 40); cr.set_source_rgba(*rgb(TEAL)); cr.fill_preserve(); stroke(cr, col, 1.8)


def m_chain(cr, L):
    n = 12
    xs = [CX - 143 + i * 26 for i in range(n)]
    amp = [math.sin(6 * math.pi * (i + 1) / 13) for i in range(n)]
    cr.move_to(CX - 160, CY + 60); cr.line_to(CX + 160, CY + 60); stroke(cr, DIM, 1.4)
    for i, x in enumerate(xs):
        p = amp[i] ** 2
        g = cairo.RadialGradient(x, CY + 60, 0, x, CY + 60, 8 + 26 * p)
        g.add_color_stop_rgba(0, *rgb(MINT, .95)); g.add_color_stop_rgba(1, *rgb(MINT, 0))
        cr.arc(x, CY + 60, 8 + 26 * p, 0, math.tau); cr.set_source(g); cr.fill()
        dot(cr, x, CY + 60, 4.2, PAPER)
    for i in range(241):
        t = i / 240 * 13
        x = CX - 143 - 26 + t * 26; y = CY - 50 - 62 * math.sin(6 * math.pi * t / 13)
        cr.line_to(x, y) if i else cr.move_to(x, y)
    stroke(cr, APRICOT, 2.2)
    for i, x in enumerate(xs):
        y = CY - 50 - 62 * amp[i]
        cr.move_to(x, CY - 50); cr.line_to(x, y); stroke(cr, SOFT, 1, .6); dot(cr, x, y, 3.6, APRICOT)
    cr.move_to(CX - 160, CY - 50); cr.line_to(CX + 160, CY - 50); stroke(cr, FAINT, 1.2)


def m_monorail(cr, L):
    pts = [(CX - 150 + i * 6, CY - 10 - 70 * math.sin(i / 50 * math.pi) * .9 + 20 * math.sin(i / 50 * math.tau)) for i in range(51)]
    cr.move_to(CX - 160, CY + 150); cr.line_to(CX + 160, CY + 150); stroke(cr, DIM, 1.4)
    for i in range(0, 51, 10):
        x, y = pts[i]; cr.move_to(x, y + 8); cr.line_to(x, CY + 150); stroke(cr, FAINT, 3)
    for i, (x, y) in enumerate(pts):
        cr.line_to(x, y) if i else cr.move_to(x, y)
    stroke(cr, SOFT, 5)
    for i, (x, y) in enumerate(pts):
        cr.line_to(x, y + 6) if i else cr.move_to(x, y + 6)
    stroke(cr, FAINT, 2)
    stations = [0, 12, 25, 38, 50]
    for j, i in enumerate(stations):
        x, y = pts[i]; dot(cr, x, y, 8, APRICOT if j in (0, 4) else MINT)
        bx, by = x - 16, CY + 82 - (j % 2) * 34
        cr.rectangle(bx, by, 32, 22); cr.set_source_rgba(*rgb(TEAL)); cr.fill_preserve(); stroke(cr, MINT, 1.4)
        cr.move_to(x, y + 9); cr.line_to(x, by); stroke(cr, DIM, 1, .8)
        if j:
            px = pts[stations[j - 1]][0] - 16 + 32; py = CY + 82 - ((j - 1) % 2) * 34 + 11
            cr.move_to(px, py); cr.line_to(bx, by + 11); stroke(cr, APRICOT, 1.3, .9)


BANDS = [0, 2, 6, 12, 20, 30, 42]
def m_prism(cr, L):
    for i, lam in enumerate(BANDS):
        y = CY - 150 + i * 50
        lit = lam in (6, 30)
        wave(cr, CX - 105, CX + 150, y, 10 + 2 * i, (0.04 + 0.012 * i), i * .7)
        stroke(cr, MINT if lit else '#6f9a91', 2.4 if lit else 1.6, 1 if lit else .85)


def m_nested(cr, L):
    # 125 → 47 → 5, one dot per dimension
    for j in range(125):
        x = CX - 144 + (j % 25) * 12; y = CY - 150 + (j // 25) * 12
        dot(cr, x, y, 3.1, SOFT, .55)
    for j in range(47):
        r = j // 12; c = j % 12
        x = CX - 121 + c * 22 + (11 if r % 2 else 0) * 0; y = CY - 44 + r * 20
        dot(cr, x, y, 5.2, MINT)
    for j in range(5):
        dot(cr, CX - 104 + j * 52, CY + 112, 10, APRICOT)
    for y0, y1 in ((CY - 88, CY - 60), (CY + 30, CY + 92)):
        cr.move_to(CX, y0); cr.line_to(CX, y1); stroke(cr, SOFT, 1.6)
        cr.move_to(CX - 6, y1 - 8); cr.line_to(CX, y1); cr.line_to(CX + 6, y1 - 8); stroke(cr, SOFT, 1.6)


def m_relation(cr, L):
    cr.arc(CX - 74, CY - 10, 66, 0, math.tau); stroke(cr, APRICOT, 2.2)
    cr.arc(CX + 74, CY - 10, 66, 0, math.tau); stroke(cr, MINT, 2.2)
    cr.move_to(CX - 8, CY - 10); cr.line_to(CX + 8, CY - 10); stroke(cr, PAPER, 2)
    dot(cr, CX, CY - 10, 8, PAPER)


def m_sealed(cr, L):
    x0, x1, ys = CX - 150, CX + 150, CY + 110
    cr.move_to(x0, ys); cr.line_to(x1, ys); stroke(cr, DIM, 1.4)
    seal = CX - 40
    cr.set_dash([5, 5]); cr.move_to(seal, CY - 150); cr.line_to(seal, ys); stroke(cr, SOFT, 1.4); cr.set_dash([])
    cr.rectangle(CX + 70, CY - 150, 66, ys - (CY - 150)); cr.set_source_rgba(*rgb(MINT, .10)); cr.fill()
    hist = [(x0 + i * 3, CY + 10 + 34 * math.sin(i * .11) + 10 * math.sin(i * .37)) for i in range(int((seal - x0) / 3) + 1)]
    for i, (x, y) in enumerate(hist):
        cr.line_to(x, y) if i else cr.move_to(x, y)
    stroke(cr, SOFT, 2)
    sx, sy = hist[-1]
    for k, (col, dy) in enumerate(((MINT, -38), (APRICOT, -12), ('#d7e6dd', 14), ('#6f9a91', 36))):
        cr.move_to(sx, sy)
        cr.curve_to(sx + 60, sy + dy * .3, CX + 60, sy + dy * .8, CX + 103, sy + dy)
        if k == 3: cr.set_dash([4, 4])
        stroke(cr, col, 2); cr.set_dash([])
    dot(cr, CX + 103, sy + 2, 7, PAPER)
    cr.arc(seal, CY - 150, 13, 0, math.tau); cr.set_source_rgba(*rgb(TEAL)); cr.fill_preserve(); stroke(cr, APRICOT, 2)
    dot(cr, seal, CY - 150, 4, APRICOT)


def m_fingerprint(cr, L):
    for k, (col, amp, f, ph) in enumerate(((MINT, 42, .030, .2), (APRICOT, 30, .046, 1.4), (PAPER, 22, .061, 2.2))):
        wave(cr, CX - 150, CX + 150, CY - 70 + k * 46, amp, f, ph); stroke(cr, col, 2.2, .95 if col != PAPER else .9)
    for i in range(13):
        x = CX - 144 + i * 24
        cr.move_to(x, CY - 165); cr.line_to(x, CY + 140); stroke(cr, FAINT, 1)
    for i in range(7):
        x = CX - 132 + i * 44; dot(cr, x, CY + 128, 5, APRICOT)


LEDGER = [('CORE', 9), ('SPECTRAL', 10), ('INSTRUMENTS', 13), ('MANTA', 3), ('FLIGHT', 8), ('NETWORK', 4), ('EXTERNAL', 1), ('SOURCE', 1)]
def m_ledger(cr, L):
    y = CY - 158
    for i, (name, n) in enumerate(LEDGER):
        cr.move_to(CX - 150, y + 14); cr.line_to(CX + 152, y + 14); stroke(cr, FAINT, 1)
        for k in range(n):
            x = CX - 28 + k * 13.5
            cr.rectangle(x, y + 1, 9, 9); cr.set_source_rgba(*rgb(MINT if i % 2 == 0 else APRICOT, .95)); cr.fill()
        y += 38


def m_mosaic(cr, L):
    groups = L.get('groups', [])
    y = CY - 164; s = 13.2
    for g, n in enumerate(groups):
        col = [MINT, APRICOT, SOFT][g % 3]
        x = CX - 148
        for k in range(n):
            if x > CX + 140: x = CX - 148; y += s
            cr.rectangle(x, y, s - 3.4, s - 3.4); cr.set_source_rgba(*rgb(col, .95)); cr.fill(); x += s
        y += s + 7


MOTIFS = dict(crossed=m_crossed, census=m_census, qsp=m_qsp, sectors=m_sectors, rain=m_rain, decagon=m_decagon, qec=m_qec,
              pipeline=m_pipeline, chain=m_chain, monorail=m_monorail, prism=m_prism, nested=m_nested, relation=m_relation,
              sealed=m_sealed, fingerprint=m_fingerprint, ledger=m_ledger, mosaic=m_mosaic)


# ───────────────────────── text (PIL) ─────────────────────────
def F(path, size):
    return ImageFont.truetype(str(path), size)


def spaced(d, xy, text, font, fill, track=0.0, anchor_center=None):
    w = sum(d.textlength(c, font=font) for c in text) + track * (len(text) - 1)
    x, y = xy
    if anchor_center is not None: x = anchor_center - w / 2
    for c in text:
        d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + track
    return w


def wrap(d, text, font, width):
    lines, line = [], ''
    for word in text.split():
        t = (line + ' ' + word).strip()
        if d.textlength(t, font=font) <= width: line = t
        else:
            if line: lines.append(line)
            line = word
    if line: lines.append(line)
    return lines


def T(d, xy, text, font=None, fill=None):
    miss = covers(Path(font.path), text)
    assert not miss, ('missing glyphs in panel label', text, miss, font.path)
    d.text(xy, text, font=font, fill=fill)


def panel_labels(d, L):
    motif = L['motif']
    if motif == 'qsp':
        f = F(MONO, 14)
        for txt, y in (('sig', CY - 80), ('ℂ¹²⁵', CY + 0), ('lcu', CY + 90)):
            T(d, (814, y), txt, font=f, fill=SOFT)
    if motif == 'sectors':
        f = F(MONO, 14); g = F(MONO, 15)
        for i, (lam, n) in enumerate(SECTORS):
            x = CX - 132 + i * 44
            T(d, (x - d.textlength(str(lam), font=f) / 2, CY + 140), str(lam), font=f, fill=SOFT)
            pv = '1' if lam in (6, 30) else '0'
            top = CY + 118 - (n - 1) * 8.6
            T(d, (x - d.textlength(pv, font=g) / 2, top - 30), pv, font=g, fill=MINT if pv == '1' else '#6f9a91')
        T(d, (CX - 150, CY - 182), 'p(λ)', font=F(MONO, 14), fill=SOFT)
    if motif == 'decagon':
        f = F(MONO, 14)
        for i in range(10):
            a = -math.pi / 2 + i * math.tau / 10
            x, y = CX + 146 * math.cos(a), CY - 6 + 146 * math.sin(a)
            t = f'{i + 1:02d}'; T(d, (x - d.textlength(t, font=f) / 2, y - 9), t, font=f, fill=SOFT)
    if motif == 'pipeline':
        f = F(MONO, 15)
        for i, t in enumerate(['spin-2 carrier · 125', 'Casimir K · E₄₇ kernel', 'keyed conjugate Pσ', 'ML-KEM · AEAD · RLWE', 'SHOE dual-residual gate']):
            y = CY - 150 + i * 72
            T(d, (CX - d.textlength(t, font=f) / 2, y - 10), t, font=f, fill=PAPER)
    if motif == 'qec':
        f = F(SERIF, 20)
        T(d, (CX - 98, CY + 34), 'E₄₇', font=f, fill=MINT)
        T(d, (CX + 18, CY - 120), 'E', font=F(SERIF, 22), fill=APRICOT)
        T(d, (CX + 112, CY + 22), 'R', font=F(SERIF, 22), fill=MINT)
        T(d, (CX + 104, CY - 150), 'ℋ', font=F(MATH, 26), fill=SOFT)
    if motif == 'prism':
        f = F(MONO, 14)
        for i, lam in enumerate(BANDS):
            y = CY - 150 + i * 50
            T(d, (CX - 150, y - 9), f'{lam:>2}', font=f, fill=MINT if lam in (6, 30) else SOFT)
    if motif == 'nested':
        f = F(MONO, 14)
        for t, y in (('125', CY - 158), ('47', CY - 50), ('5', CY + 104)):
            T(d, (CX + 150 - d.textlength(t, font=f), y - 22 if t == '125' else y - 24), t, font=f, fill=SOFT)
        T(d, (CX + 10, CY - 84), 'P', font=F(SERIF, 18), fill=SOFT)
        T(d, (CX + 10, CY + 46), 'Π', font=F(SERIF, 18), fill=SOFT)
    if motif == 'relation':
        g = F(SERIF, 26); s = F(SANS, 12)
        for x, w, lab, col in ((CX - 74, 'χαρά', 'JOY', APRICOT), (CX + 74, 'λύπη', 'SORROW', MINT)):
            T(d, (x - d.textlength(w, font=g) / 2, CY - 34), w, font=g, fill=PAPER)
            spaced(d, (0, CY + 4), lab, s, SOFT, 1.6, anchor_center=x)
    if motif == 'sealed':
        f = F(MONO, 13)
        T(d, (CX - 40 - d.textlength('seal', font=f) / 2, CY - 132), 'seal', font=f, fill=APRICOT)
        T(d, (CX + 72, CY + 118), 'target', font=f, fill=SOFT)
        T(d, (CX - 150, CY + 118), 'history', font=f, fill=SOFT)
    if motif == 'fingerprint':
        f = F(MONO, 13)
        T(d, (CX - 150, CY + 146), '7 projections', font=f, fill=SOFT)
        T(d, (CX + 150 - d.textlength('13 regions', font=f), CY - 190), '13 regions', font=f, fill=SOFT)
    if motif == 'ledger':
        f = F(MONO, 13)
        y = CY - 158
        for name, n in LEDGER:
            T(d, (CX - 150, y - 2), name, font=f, fill=SOFT)
            T(d, (CX - 54, y - 2), f'{n:02d}', font=f, fill=PAPER)
            y += 38
    if motif == 'monorail':
        pass
    if motif == 'rain':
        f = F(MONO, 22); glyphs = 'ΣΓΛΨΩα0147ΣΓΛΨΩα2563'
        cols = 11
        for c in range(cols):
            x = 812 + c * 31
            length = 6 + (c * 7) % 9; head = 4 + (c * 5) % 12
            for k in range(length):
                row = head - k
                if row < 0: continue
                y = 92 + row * 27
                if y > 448: continue
                g = glyphs[(c * 3 + row * 5) % len(glyphs)]
                fade = 1 - k / length
                col = PAPER if k == 0 else (MINT if (c + k) % 4 else APRICOT)
                if k:
                    r, gg, b = [int(v * 255) for v in rgb(col)[:3]]
                    tr, tg, tb = [int(v * 255) for v in rgb(TEAL)[:3]]
                    col = '#%02x%02x%02x' % tuple(int(t + (v - t) * (0.25 + 0.75 * fade)) for v, t in ((r, tr), (gg, tg), (b, tb)))
                T(d, (x, y), g, font=f, fill=col)


def render(key, L, out):
    sf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    cr = cairo.Context(sf)
    cr.set_source_rgba(*rgb(PAPER)); cr.paint()
    cr.rectangle(35.5, 35.5, 1129, 559); stroke(cr, RULE, 1)
    cr.rectangle(PX, PY0, PX1 - PX, PY1 - PY0); cr.set_source_rgba(*rgb(TEAL)); cr.fill()
    cr.move_to(68, 110.5); cr.line_to(752, 110.5); stroke(cr, RULE, 1)
    cr.move_to(68, 526.5); cr.line_to(752, 526.5); stroke(cr, RULE, 1)
    cr.move_to(PX + 24, PY1 - 86.5); cr.line_to(PX1 - 24, PY1 - 86.5); stroke(cr, FAINT, 1)
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    MOTIFS[L['motif']](cr, L)
    sf.flush()
    im = Image.frombuffer('RGBA', (W, H), bytes(sf.get_data()), 'raw', 'BGRA', sf.get_stride()).convert('RGB')
    d = ImageDraw.Draw(im)
    # masthead
    d.text((68, 67), 'AIMS RESEARCH INSTITUTE', font=F(SANS, 22), fill=TEAL)
    # title
    title = L['title']
    for size in (72, 66, 62, 58, 54, 50, 46):
        tf = F(SERIF, size); tl = wrap(d, title, tf, 676)
        if len(tl) <= 2: break
    assert len(tl) <= 2, (key, 'title too long')
    y = 140
    for line in tl:
        d.text((68, y), line, font=tf, fill=INK); y += int(size * 1.17)
    # deck
    df = F(SANS, 27); dl = wrap(d, L['deck'], df, 664)
    assert len(dl) <= 3, (key, 'deck too long', dl)
    y += 16
    for line in dl:
        d.text((68, y), line, font=df, fill=TEAL); y += 38
    assert y <= 476, (key, 'deck collides with facts', y)
    # facts
    ff = F(MONO, 17)
    assert d.textlength(L['facts'], font=ff) <= 680, (key, 'facts too long')
    d.text((68, 486), L['facts'], font=ff, fill='#3d6663')
    # imprint
    spaced(d, (68, 545), L['collection'] + '  /  SPECTRAL FOLIO', F(SANS, 17), TEAL, 1.2)
    # panel text
    kf = F(SANS, 14)
    spaced(d, (PX + 24, 58), L['kicker'], kf, SOFT, 1.8)
    ffoot = F(SANS, 18)
    d.text((CX - d.textlength(L['foot'], font=ffoot) / 2, PY1 - 70), L['foot'], font=ffoot, fill=PAPER)
    spaced(d, (0, PY1 - 40), L['sub'], F(SANS, 11), '#7fa79b', 1.6, anchor_center=CX)
    panel_labels(d, L)
    # glyph audit: every string must be covered by its face (no tofu)
    for txt, face in ((title, SERIF), (L['deck'], SANS), (L['facts'], MONO), (L['kicker'], SANS), (L['foot'], SANS), (L['sub'], SANS)):
        miss = covers(face, txt)
        assert not miss, (key, 'missing glyphs', miss, txt)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    return out


if __name__ == '__main__':
    import json
    specs = json.load(open(sys.argv[1], encoding='utf-8'))
    outdir = Path(sys.argv[2]); keys = sys.argv[3:]
    for k, L in specs.items():
        if k.startswith('_') or (keys and k not in keys):
            continue
        print(render(k, L, outdir / L.get('file', k + '.png')))
