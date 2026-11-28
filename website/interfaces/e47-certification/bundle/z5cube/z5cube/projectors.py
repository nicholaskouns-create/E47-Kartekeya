"""E47 = ker K, K = (C-6)(C-30), C = total spin Casimir on V2⊗V2⊗V2 (125 = Z5^3 digits),
and the coupled kernel  ker D = constants ⊗ E47,  D = L_FCC ⊗ I + I ⊗ K^2.
Sources: auth-kernel/e47-spectral-kernel/README.md L9-17; E47-Kartekeya
research/e47/E47_Einstein_Full_Executable_Closure_Certificate.md L8,22; website/citizens/citizens.json L141,165."""
from functools import lru_cache
from math import sqrt
import numpy as np
from .circulant import fcc_kernel, apply_circulant

GAP_K2 = 11664.0            # lambda_min(K^2 | Q78) = 108^2
LAMBDA_MAX_K2 = 186624.0    # 432^2
RHO_STAR = 15 / 17          # ||Gamma^n - P47|| = (15/17)^n, Gamma = I - K^2/99144
GAP_FCC = (15 - 3 * sqrt(5)) / 2   # lambda_2(L_FCC) ≈ 4.145898
GAP_D = min(GAP_FCC, GAP_K2)       # smallest nonzero eigenvalue of D (multiplicity 376)


def _spin2():
    ms = [2 - x for x in range(5)]  # digit x <-> m = 2 - x
    Jz = np.diag(ms).astype(float); Jp = np.zeros((5, 5))
    for x, m in enumerate(ms):
        if m + 1 <= 2:
            Jp[x - 1, x] = sqrt(6 - m * (m + 1))
    return Jz, Jp, Jp.T


@lru_cache(None)
def casimir():
    Jz, Jp, Jm = _spin2(); I = np.eye(5)
    def slot(M, i):
        ops = [I, I, I]; ops[i] = M
        return np.kron(np.kron(ops[0], ops[1]), ops[2])
    JZ = sum(slot(Jz, i) for i in range(3)); JP = sum(slot(Jp, i) for i in range(3)); JM = JP.T
    C = JZ @ JZ + 0.5 * (JP @ JM + JM @ JP)
    C.setflags(write=False)
    return C


def selector_K():
    C = casimir(); I = np.eye(125)
    return (C - 6 * I) @ (C - 30 * I)


@lru_cache(None)
def _eig():
    w, V = np.linalg.eigh(casimir())
    return np.round(w, 8), V


def E47_basis():
    """(125,47) orthonormal basis of E47 = E6 ⊕ E30 (Casimir eigenvalues 6 and 30)."""
    w, V = _eig()
    return V[:, (np.abs(w - 6) < 1e-6) | (np.abs(w - 30) < 1e-6)]


@lru_cache(None)
def P47():
    B = E47_basis(); P = B @ B.T; P.setflags(write=False); return P


def P_const():
    return np.full((125, 125), 1 / 125)


def project_const_E47(F):
    """Orthogonal projection of F (125 space x 125 internal array, or flat 15625 in kron order)
    onto constants ⊗ E47:  (|u><u| ⊗ P47) F."""
    F = np.asarray(F).reshape(125, 125)
    return np.tile(F.mean(axis=0, keepdims=True), (125, 1)) @ P47().T


def residual_const_E47(F):
    """||F - P F|| / ||F|| for the coupled projector."""
    F = np.asarray(F).reshape(125, 125)
    return float(np.linalg.norm(F - project_const_E47(F)) / np.linalg.norm(F))


def residual_internal(f):
    """||(I-P47) f|| / ||f|| for a single 125-vector read as an element of V2⊗V2⊗V2."""
    f = np.asarray(f)
    return float(np.linalg.norm(f - P47() @ f) / np.linalg.norm(f))


@lru_cache(None)
def _K2():
    K = selector_K(); M = K @ K; M.setflags(write=False); return M


@lru_cache(None)
def _fcc_symbol():
    return np.fft.fftn(fcc_kernel().reshape(5, 5, 5))


def apply_D(F):
    """D F with D = L_FCC ⊗ I + I ⊗ K^2 (space index first; F[x, a], x = site, a = internal)."""
    F = np.asarray(F).reshape(125, 125)
    G = F.reshape(5, 5, 5, 125)
    LF = np.fft.ifftn(_fcc_symbol()[..., None] * np.fft.fftn(G, axes=(0, 1, 2)), axes=(0, 1, 2)).reshape(125, 125)
    if np.isrealobj(F):
        LF = LF.real
    return LF + F @ _K2().T


def rayleigh_D(F):
    F = np.asarray(F).reshape(125, 125)
    return float(np.real(np.vdot(F, apply_D(F))) / np.real(np.vdot(F, F)))


def heat_residual_curve(F, ts):
    """||exp(-tD) F - P0 F|| for t in ts, P0 = |u0><u0| ⊗ P47 (exact spectral formula:
    characters on the space factor, Casimir eigenbasis on the internal factor).
    Theorem (fcc-e47-spatial-lift/index.html): <= exp(-t*GAP_D) * ||F - P0 F||."""
    from .characters import to_characters
    F = np.asarray(F).reshape(125, 125)
    w, V = _eig()
    beta = ((w - 6) * (w - 30)) ** 2
    Fh = np.stack([to_characters(F[:, a]) for a in range(125)], axis=1) @ V   # (k, internal eig)
    lam = np.real(np.fft.fftn(fcc_kernel().reshape(5, 5, 5)).reshape(125))
    rate = lam[:, None] + beta[None, :]
    mask = rate > 1e-9
    w2, r = np.abs(Fh[mask]) ** 2, rate[mask]
    return np.array([np.sqrt(np.sum(w2 * np.exp(-2 * t * r))) for t in np.atleast_1d(ts)])
