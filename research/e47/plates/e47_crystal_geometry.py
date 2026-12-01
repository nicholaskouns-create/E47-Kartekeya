#!/usr/bin/env python3
"""
E47 canonical 47-face dual crystal: geometry engine for the code-emitted plates.

The construction rule is reproduced exactly from
  E47-Kartekeya/research/e47/validation/e47_canonical_47face_crystal.py
(labels |J, j12, m>, z = m/(J+1), phi = 2pi[r/mu_J + m/47 + offset_J],
polar dual C47 = {x : n_a . x <= 1}). Everything a plate prints is
computed here; nothing is transcribed.
"""
import math
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull, HalfspaceIntersection

LABELS = [(J, j12, m) for J, js in [(2, range(5)), (5, [3, 4])]
          for j12 in js for m in range(-J, J + 1)]
MU = {2: 5, 5: 2}
ALLOWED = {2: [0, 1, 2, 3, 4], 5: [3, 4]}
OFFSET = {2: 0.0, 5: 1 / 94}


def normal(J, j12, m):
    r = ALLOWED[J].index(j12)
    z = m / (J + 1.0)
    phi = 2 * np.pi * (r / MU[J] + m / 47 + OFFSET[J])
    rr = math.sqrt(1 - z * z)
    return np.array([rr * math.cos(phi), rr * math.sin(phi), z])


def order_face(P, ids, n):
    """Counter-clockwise about the outward normal n."""
    ids = np.asarray(ids, dtype=int)
    p = P[ids]
    c = p.mean(axis=0)
    t = np.array([1.0, 0.0, 0.0]) if abs(n[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    e1 = t - (t @ n) * n
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(n, e1)
    return ids[np.argsort(np.arctan2((p - c) @ e2, (p - c) @ e1))]


def poly_area_vec(pts):
    """Newell vector: |v|/2 = polygon area, direction = oriented normal."""
    s = np.zeros(3)
    for a, b in zip(pts, np.roll(pts, -1, axis=0)):
        s += np.cross(a, b)
    return s / 2


def build():
    N = np.array([normal(*L) for L in LABELS])
    hs = HalfspaceIntersection(np.c_[N, -np.ones(len(N))], np.zeros(3))
    raw = np.asarray(hs.intersections)
    # merge numerically coincident intersections (none expected: all vertices simple)
    P = []
    for v in raw:
        if not any(np.linalg.norm(v - q) < 1e-9 for q in P):
            P.append(v)
    P = np.array(P)
    faces = []
    for a, n in enumerate(N):
        ids = np.where(np.abs(P @ n - 1.0) < 1e-9)[0]
        faces.append(order_face(P, ids, n))
    edges = set()
    for f in faces:
        f = list(map(int, f))
        for p, q in zip(f, f[1:] + f[:1]):
            edges.add(tuple(sorted((p, q))))
    return N, P, faces, sorted(edges)


def metrics(N, P, faces, edges):
    V, E, F = len(P), len(edges), len(faces)
    deg = np.zeros(V, dtype=int)
    for p, q in edges:
        deg[p] += 1
        deg[q] += 1
    sizes = [len(f) for f in faces]
    census = {k: sizes.count(k) for k in sorted(set(sizes))}
    hull = ConvexHull(P)
    vol, area = hull.volume, hull.area
    face_areas = [np.linalg.norm(poly_area_vec(P[f])) for f in faces]
    plane_res = max(float(np.max(np.abs(P[f] @ N[a] - 1))) for a, f in enumerate(faces))
    elen = np.array([np.linalg.norm(P[p] - P[q]) for p, q in edges])
    R = float(np.max(np.linalg.norm(P, axis=1)))
    r_in = float(np.min([1 / np.linalg.norm(n) for n in N]))   # facet planes n·x = 1, |n| = 1
    psi = math.pi ** (1 / 3) * (6 * vol) ** (2 / 3) / area
    return dict(V=V, E=E, F=F, chi=V - E + F, deg=sorted(set(deg.tolist())), census=census,
                sum_deg=sum(sizes), curv=sum(6 - k for k in sizes),
                vol=vol, area=area, face_area_sum=float(sum(face_areas)),
                plane_res=plane_res, R=R, r_in=r_in, psi=psi,
                elen_min=float(elen.min()), elen_max=float(elen.max()), elen_mean=float(elen.mean()),
                farea_min=float(min(face_areas)), farea_max=float(max(face_areas)),
                n_sector={J: sum(1 for L in LABELS if L[0] == J) for J in (2, 5)})


def obj_check(P, faces, obj_path):
    """Compare with the published OBJ (vertex set and facet cycles)."""
    vs, fs = [], []
    for line in Path(obj_path).read_text().splitlines():
        if line.startswith("v "):
            vs.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("f "):
            fs.append([int(x) - 1 for x in line.split()[1:]])
    vs = np.array(vs)
    dev = max(float(np.min(np.linalg.norm(vs - p, axis=1))) for p in P)
    match = {i: int(np.argmin(np.linalg.norm(vs - p, axis=1))) for i, p in enumerate(P)}
    same_faces = all(sorted(match[i] for i in f) == sorted(g) for f, g in zip(faces, fs))
    return dict(n_obj_v=len(vs), n_obj_f=len(fs), max_dev=dev, same_faces=bool(same_faces))


def band(N, P, faces, edges, tol=1e-12):
    """Facets cut by the equatorial plane z = 0."""
    B = [a for a, f in enumerate(faces) if P[f][:, 2].min() < -tol and P[f][:, 2].max() > tol]
    touch = [a for a, f in enumerate(faces) if a not in B and np.min(np.abs(P[f][:, 2])) < tol]
    bv = sorted({int(i) for a in B for i in faces[a]})
    be = sorted({e for a in B for e in zip(list(faces[a]), list(faces[a][1:]) + [faces[a][0]])
                 for e in [tuple(sorted(map(int, e)))]})
    # each band edge borders 1 or 2 band facets
    count = {}
    for a in B:
        f = list(map(int, faces[a]))
        for p, q in zip(f, f[1:] + f[:1]):
            k = tuple(sorted((p, q)))
            count[k] = count.get(k, 0) + 1
    boundary = [k for k, c in count.items() if c == 1]
    sizes = [len(faces[a]) for a in B]
    # equatorial cross-section: 2D halfplane intersection
    hs2 = HalfspaceIntersection(np.c_[N[:, :2], -np.ones(len(N))], np.zeros(2))
    S = np.asarray(hs2.intersections)
    ang = np.arctan2(S[:, 1], S[:, 0])
    S = S[np.argsort(ang)]
    perim = float(sum(np.linalg.norm(a - b) for a, b in zip(S, np.roll(S, -1, axis=0))))
    diam = float(max(np.linalg.norm(a - b) for a, b in combinations(S, 2)))
    # minimum width over edge directions (rotating calipers on a convex polygon)
    width = min(float(np.max(np.abs((S - a) @ np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a))))
                for a, b in zip(S, np.roll(S, -1, axis=0)))
    contrib = [a for a in range(len(N))
               if np.any(np.abs(S @ N[a, :2] - 1) < 1e-9)]
    zs = P[bv][:, 2]
    return dict(facets=B, touching=touch, V=len(bv), E=len(be), F=len(B),
                chi=len(bv) - len(be) + len(B), boundary_edges=len(boundary),
                census={k: sizes.count(k) for k in sorted(set(sizes))},
                sector={J: sum(1 for a in B if LABELS[a][0] == J) for J in (2, 5)},
                section=S, perim=perim, diam=diam, width=width, section_facets=sorted(contrib),
                zmin=float(zs.min()), zmax=float(zs.max()))


# ── sphere <-> pyramid: radial (gauge) map onto a Khufu-proportioned pyramid ──
def pyramid(a=1.0, ratio=(7, 11)):
    """Square pyramid, half-base a, H : base = 7 : 11, origin at its centroid."""
    H = 2 * a * ratio[0] / ratio[1]
    zb, za = -H / 4, 3 * H / 4
    planes = [(np.array([0.0, 0.0, -1.0]), -zb)]
    for sx, sy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        n = np.array([H * sx, H * sy, a])
        planes.append((n, a * za))     # H(±x or ±y) + a z <= a·za
    corners = np.array([[a, a, zb], [-a, a, zb], [-a, -a, zb], [a, -a, zb], [0, 0, za]])
    return planes, corners, H


def gauge(x, planes):
    return max(float(n @ x) / b for n, b in planes)


def radial_map(P, faces, edges, planes):
    Q = np.array([p / gauge(p, planes) for p in P])
    on_surface = max(abs(gauge(q, planes) - 1) for q in Q)
    radial = max(float(np.linalg.norm(np.cross(p, q)) / (np.linalg.norm(p) * np.linalg.norm(q)))
                 for p, q in zip(P, Q))
    inj = min(float(np.linalg.norm(Q[i] - Q[j])) for i, j in combinations(range(len(Q)), 2))
    outward = min(float(poly_area_vec(Q[f]) @ Q[f].mean(axis=0)) for f in faces)
    nonplan = []
    for f in faces:
        X = Q[f] - Q[f].mean(axis=0)
        s = np.linalg.svd(X, compute_uv=False)
        L = np.mean([np.linalg.norm(Q[f][k] - Q[f][(k + 1) % len(f)]) for k in range(len(f))])
        nonplan.append(s[-1] / math.sqrt(len(f)) / L)
    nonplan = np.array(nonplan)
    rr = np.linalg.norm(Q, axis=1) / np.linalg.norm(P, axis=1)
    er = np.array([np.linalg.norm(Q[p] - Q[q]) / np.linalg.norm(P[p] - P[q]) for p, q in edges])
    return Q, dict(on_surface=on_surface, radial=radial, inj=inj, outward=outward,
                   nonplan_rms=float(np.sqrt(np.mean(nonplan ** 2))), nonplan_max=float(nonplan.max()),
                   planar_faces=int(np.sum(nonplan < 1e-9)),
                   rr_min=float(rr.min()), rr_max=float(rr.max()),
                   er_min=float(er.min()), er_max=float(er.max()))


def clip(poly, c):
    """Part of a convex polygon with c·x >= 0 (Sutherland–Hodgman)."""
    out = []
    for k in range(len(poly)):
        p, q = poly[k], poly[(k + 1) % len(poly)]
        sp, sq = float(c @ p), float(c @ q)
        if sp >= 0:
            out.append(p)
        if (sp >= 0) != (sq >= 0):
            out.append(p + sp / (sp - sq) * (q - p))
    return out


def radial_pieces(P, faces, planes):
    """Exact image of each facet under x -> x/g_P(x).

    On the part of a facet where pyramid plane i is the active one
    (c_i·x >= c_j·x for all j, c = n/b), g_P(x) = c_i·x, so the image of
    that part is its central projection onto plane i: a flat polygon.
    """
    cs = [n / b for n, b in planes]
    out = []
    for a, f in enumerate(faces):
        poly0 = [P[v] for v in f]
        for i, ci in enumerate(cs):
            poly = poly0
            for jj, cj in enumerate(cs):
                if jj != i and len(poly) >= 3:
                    poly = clip(poly, ci - cj)
            if len(poly) >= 3 and np.linalg.norm(poly_area_vec(np.array(poly))) > 1e-13:
                poly = np.array(poly)
                img = np.array([x / float(ci @ x) for x in poly])
                out.append((a, i, poly, img))
    return out


def on_boundary(x, P, f, tol=1e-10):
    """Is point x on the boundary of facet f (as opposed to a clip line)?"""
    for k in range(len(f)):
        p, q = P[f[k]], P[f[(k + 1) % len(f)]]
        t = np.clip((x - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1)
        if np.linalg.norm(p + t * (q - p) - x) < tol:
            return True
    return False


if __name__ == "__main__":
    import sys
    N, P, faces, edges = build()
    M = metrics(N, P, faces, edges)
    for k, v in M.items():
        print(f"{k:14s} {v}")
    if len(sys.argv) > 1:
        print("OBJ", obj_check(P, faces, sys.argv[1]))
    b = band(N, P, faces, edges)
    for k, v in b.items():
        if k != "section":
            print(f"band.{k:12s} {v}")
    planes, corners, H = pyramid()
    Qp, R = radial_map(P, faces, edges, planes)
    for k, v in R.items():
        print(f"pyr.{k:12s} {v}")
