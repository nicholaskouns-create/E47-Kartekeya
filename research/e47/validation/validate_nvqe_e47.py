#!/usr/bin/env python3
"""First-Principles N-VQE / E47 Hilbert-Lifted Multiradix & Buoy Validator (32/32 PASS)."""
from __future__ import annotations

import argparse
import json
from fractions import Fraction
from pathlib import Path

import numpy as np

DIGITS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz+/"
DIGIT_TO_VAL = {ch: idx for idx, ch in enumerate(DIGITS)}
EXPECTED_C = np.array([0, 2, 6, 12, 20, 30, 42], dtype=int)
EXPECTED_MULT = np.array([1, 9, 25, 28, 27, 22, 13], dtype=int)
EXPECTED_K2_POS = np.array([11664, 12544, 19600, 32400, 186624], dtype=int)
SPECTRAL_GAP_K = 108
EPSILON_STAR = Fraction(1, 99144)
RHO_STAR = Fraction(15, 17)
TOL = 1e-8


def int_to_base(n: int, base: int) -> str:
    if not 2 <= base <= 64:
        raise ValueError("base must lie in [2, 64]")
    if n == 0:
        return "0"
    sign = "-" if n < 0 else ""
    n = abs(n)
    out: list[str] = []
    while n:
        n, r = divmod(n, base)
        out.append(DIGITS[r])
    return sign + "".join(reversed(out))


def base_to_int(s: str, base: int) -> int:
    if not 2 <= base <= 64:
        raise ValueError("base must lie in [2, 64]")
    if not s:
        raise ValueError("empty digit string")
    sign = -1 if s[0] == "-" else 1
    body = s[1:] if s[0] in "+-" else s
    if not body:
        raise ValueError("missing digits")
    val = 0
    for ch in body:
        d = DIGIT_TO_VAL.get(ch, -1)
        if d < 0 or d >= base:
            raise ValueError(f"invalid digit {ch!r} for base {base}")
        val = val * base + d
    return sign * val


def build_spin2_generators() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    j = 2
    m = np.arange(j, -j - 1, -1, dtype=float)
    d = 2 * j + 1
    jz = np.diag(m).astype(complex)
    jp = np.zeros((d, d), dtype=complex)
    for col in range(1, d):
        mm = m[col]
        jp[col - 1, col] = np.sqrt(j * (j + 1) - mm * (mm + 1))
    jm = jp.conj().T
    return (jp + jm) / 2.0, (jp - jm) / (2.0j), jz


def kron3(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> np.ndarray:
    return np.kron(np.kron(a, b), c)


def build_e47_operators() -> dict[str, np.ndarray]:
    jx, jy, jz = build_spin2_generators()
    i5 = np.eye(5, dtype=complex)
    jx_t = kron3(jx, i5, i5) + kron3(i5, jx, i5) + kron3(i5, i5, jx)
    jy_t = kron3(jy, i5, i5) + kron3(i5, jy, i5) + kron3(i5, i5, jy)
    jz_t = kron3(jz, i5, i5) + kron3(i5, jz, i5) + kron3(i5, i5, jz)
    c = jx_t @ jx_t + jy_t @ jy_t + jz_t @ jz_t
    i125 = np.eye(125, dtype=complex)
    k = (c - 6 * i125) @ (c - 30 * i125)
    h = k @ k
    return {
        "Jx": jx_t,
        "Jy": jy_t,
        "Jz": jz_t,
        "C": c,
        "K": k,
        "H": h,
        "I": i125,
    }


def validate_algebra_and_spectrum(
    ops: dict[str, np.ndarray], p47: np.ndarray
) -> tuple[dict[str, object], dict[str, bool]]:
    jx, jy, jz, c, k, h = ops["Jx"], ops["Jy"], ops["Jz"], ops["C"], ops["K"], ops["H"]

    comm_err = max(
        float(np.linalg.norm((jx @ jy - jy @ jx) - 1j * jz, ord=2)),
        float(np.linalg.norm((jy @ jz - jz @ jy) - 1j * jx, ord=2)),
        float(np.linalg.norm((jz @ jx - jx @ jz) - 1j * jy, ord=2)),
    )
    c_herm_err = float(np.linalg.norm(c - c.conj().T, ord=2))

    c_eval = np.linalg.eigvalsh(c)
    c_rounded = np.rint(c_eval).astype(int)
    c_uniq, c_mult = np.unique(c_rounded, return_counts=True)
    c_max_int_err = float(np.max(np.abs(c_eval - c_rounded)))

    k_eval = np.linalg.eigvalsh(k)
    k_nonzero = np.abs(k_eval[np.abs(k_eval) > TOL])
    gap_k = float(np.min(k_nonzero))

    h_eval = np.linalg.eigvalsh(h)
    h_pos = h_eval[h_eval > TOL]
    h_pos_rounded = np.rint(h_pos).astype(int)
    h_pos_uniq = np.unique(h_pos_rounded)
    h_pos_int_err = float(np.max(np.abs(h_pos - h_pos_rounded)))

    rank_p47 = int(np.rint(np.real(np.trace(p47))))
    coherence_frac = float(np.real(np.trace(p47)) / 125.0)

    checks = {
        "algebra: su(2) total spin commutation": comm_err <= TOL,
        "algebra: Casimir C is Hermitian": c_herm_err <= TOL,
        "spectrum: C eigenvalues == [0,2,6,12,20,30,42]": (
            c_max_int_err <= TOL and np.array_equal(c_uniq, EXPECTED_C)
        ),
        "spectrum: C multiplicities == [1,9,25,28,27,22,13]": np.array_equal(
            c_mult, EXPECTED_MULT
        ),
        "spectrum: dim ker(H) == rank(P47) == 47": rank_p47 == 47,
        "spectrum: coherence fraction Tr(P47)/125 == 0.376": abs(coherence_frac - 0.376) <= TOL,
        "spectrum: spectral gap min |lambda(K) != 0| == 108": abs(gap_k - SPECTRAL_GAP_K) <= TOL,
        "spectrum: positive H=K^2 eigenvalues match EXPECTED_K2_POS": (
            h_pos_int_err <= TOL and np.array_equal(h_pos_uniq, EXPECTED_K2_POS)
        ),
    }
    summary = {
        "comm_err": comm_err,
        "C_eigenvalues": c_uniq.tolist(),
        "C_multiplicities": c_mult.tolist(),
        "rank_P47": rank_p47,
        "coherence_fraction": coherence_frac,
        "spectral_gap_K": gap_k,
        "K2_positive_eigenvalues": h_pos_uniq.tolist(),
    }
    return summary, checks


def validate_richardson_contraction(
    ops: dict[str, np.ndarray], p47: np.ndarray
) -> tuple[dict[str, object], dict[str, bool]]:
    h = ops["H"]
    i125 = ops["I"]
    lam_min = int(EXPECTED_K2_POS[0])
    lam_max = int(EXPECTED_K2_POS[-1])

    eps_exact = Fraction(2, lam_min + lam_max)
    rho_exact = Fraction(lam_max - lam_min, lam_max + lam_min)

    proj_err = max(
        float(np.linalg.norm(p47 @ p47 - p47, ord=2)),
        float(np.linalg.norm(p47 - p47.conj().T, ord=2)),
    )

    m_op = i125 - float(EPSILON_STAR) * h
    fix_err = float(np.linalg.norm(m_op @ p47 - p47, ord=2))
    rho_num = float(np.linalg.norm(m_op - p47, ord=2))

    n_steps = 20
    m_pow = np.linalg.matrix_power(m_op, n_steps)
    pow_err = float(np.linalg.norm(m_pow - p47, ord=2))
    pow_target = float(RHO_STAR) ** n_steps

    checks = {
        "projector: P47^2 == P47 and P47 == P47^dagger": proj_err <= TOL,
        "contraction: 2/(lam_min + lam_max) == EPSILON_STAR (1/99144)": eps_exact == EPSILON_STAR,
        "contraction: (lam_max - lam_min)/(lam_max + lam_min) == RHO_STAR (15/17)": (
            rho_exact == RHO_STAR
        ),
        "contraction: (I - eps* H) P47 == P47": fix_err <= TOL,
        "contraction: ||(I - eps* H) - P47||_2 == 15/17": abs(rho_num - float(RHO_STAR)) <= TOL,
        "contraction: ||(I - eps* H)^20 - P47||_2 == (15/17)^20": abs(pow_err - pow_target) <= TOL,
    }
    summary = {
        "epsilon_star": str(eps_exact),
        "rho_star": str(rho_exact),
        "rho_numerical": rho_num,
        "power20_error": pow_err,
        "power20_target": pow_target,
    }
    return summary, checks


def validate_multiradix_hilbert_lift(
    p47: np.ndarray,
) -> tuple[dict[str, object], dict[str, bool]]:
    test_vals = [0, 1, -1, 47, -47, 108, 125, 11664, 99144, 186624]
    roundtrip_ok = True
    for base in range(2, 65):
        for val in test_vals:
            if base_to_int(int_to_base(val, base), base) != val:
                roundtrip_ok = False
                break

    invalid_base_rejected = True
    for bad_base in (0, 1, 65, -5):
        try:
            int_to_base(47, bad_base)
            invalid_base_rejected = False
        except ValueError:
            pass

    # Base-5 3-digit Hilbert lift: x in [0, 124] -> |d0> (x) |d1> (x) |d2> in V_2^(x3)
    i5 = np.eye(5, dtype=complex)
    lifted = np.zeros((125, 125), dtype=complex)
    for x in range(125):
        digits = int_to_base(x, 5).zfill(3)
        d0, d1, d2 = (DIGIT_TO_VAL[ch] for ch in digits)
        lifted[:, x] = np.kron(np.kron(i5[:, d0], i5[:, d1]), i5[:, d2])
    lift_iso_err = float(np.linalg.norm(lifted.conj().T @ lifted - np.eye(125), ord=2))

    proj_norms_sq = np.sum(np.abs(p47 @ lifted) ** 2, axis=0)
    proj_trace = float(np.sum(proj_norms_sq))

    rep_47_ok = (
        int_to_base(47, 2) == "101111"
        and int_to_base(47, 5) == "142"
        and int_to_base(47, 16) == "2F"
        and int_to_base(47, 47) == "10"
        and int_to_base(47, 64) == "l"
    )
    rep_gap_ok = (
        int_to_base(125, 5) == "1000"
        and int_to_base(108, 5) == "413"
        and int_to_base(11664, 5) == "333124"
    )

    checks = {
        "multiradix: round-trip exact across all bases [2, 64]": roundtrip_ok,
        "multiradix: out-of-range bases raise ValueError": invalid_base_rejected,
        "multiradix: base-5 3-digit Hilbert lift into V_2^(x3) is isometric": lift_iso_err <= TOL,
        "multiradix: sum_x ||P47 |x>_5||^2 == 47": abs(proj_trace - 47.0) <= TOL,
        "multiradix: canonical base-{2,5,16,47,64} encodings of 47": rep_47_ok,
        "multiradix: base-5 encodings of 125, 108, and 11664": rep_gap_ok,
    }
    summary = {
        "lift_isometry_err": lift_iso_err,
        "projected_norm_sq_sum": proj_trace,
        "base5_samples": {
            "47": int_to_base(47, 5),
            "108": int_to_base(108, 5),
            "125": int_to_base(125, 5),
            "11664": int_to_base(11664, 5),
        },
    }
    return summary, checks


def validate_buoy_transfer(
    k: np.ndarray,
    p47: np.ndarray,
    seed: int,
    epsilons: tuple[float, ...] = (1.0, 10.0, 50.0),
) -> tuple[dict[str, object], dict[str, bool]]:
    delta = float(SPECTRAL_GAP_K)
    half_gap = delta / 2.0
    rng = np.random.default_rng(seed + 101)
    raw = rng.normal(size=k.shape) + 1j * rng.normal(size=k.shape)
    herm_noise = 0.5 * (raw + raw.conj().T)
    herm_noise /= np.linalg.norm(herm_noise, ord=2)

    sweep: dict[str, object] = {}
    checks: dict[str, bool] = {}

    for eps in epsilons:
        a_hat = k + eps * herm_noise
        ah_eval, ah_vec = np.linalg.eigh(a_hat)
        buoy_mask = np.abs(ah_eval) < half_gap
        rank_hat = int(np.sum(buoy_mask))
        v_hat = ah_vec[:, buoy_mask]
        p_hat = v_hat @ v_hat.conj().T

        tilt = float(np.linalg.norm(p_hat - p47, ord=2))
        tilt_bound = eps / (delta - eps)
        t_enter = 1.0 / ((delta - eps) ** 2)
        t_exit = 1.0 / (eps ** 2)
        t_mid = float(np.sqrt(t_enter * t_exit))

        def flow_err(t: float) -> float:
            u_t = ah_vec @ np.diag(np.exp(-t * (ah_eval ** 2))) @ ah_vec.conj().T
            return float(np.linalg.norm(u_t - p_hat, ord=2))

        def flow_bound(t: float) -> float:
            return float(max(1.0 - np.exp(-t * (eps ** 2)), np.exp(-t * ((delta - eps) ** 2))))

        err_mid = flow_err(t_mid)
        bnd_mid = flow_bound(t_mid)
        err_late = flow_err(10.0 * t_exit)

        label = f"eps={eps:g}"
        checks[f"buoy [{label}] rank(P_hat) == 47"] = rank_hat == 47
        checks[f"buoy [{label}] subspace tilt <= eps/(108-eps)"] = tilt <= tilt_bound + TOL
        checks[f"buoy [{label}] window flow error <= bound"] = err_mid <= bnd_mid + TOL
        checks[f"buoy [{label}] late flow drifts to {{0}}"] = err_late > 0.95
        sweep[label] = {
            "rank_P_hat": rank_hat,
            "tilt": tilt,
            "tilt_bound": tilt_bound,
            "err_mid": err_mid,
            "bnd_mid": bnd_mid,
            "err_late": err_late,
        }

    return sweep, checks


def run_all(seed: int = 47, epsilons: tuple[float, ...] = (1.0, 10.0, 50.0)) -> dict[str, object]:
    ops = build_e47_operators()
    h_eval, h_vec = np.linalg.eigh(ops["H"])
    zero = np.isclose(h_eval, 0.0, atol=TOL)
    v0 = h_vec[:, zero]
    p47 = v0 @ v0.conj().T

    alg_summary, alg_checks = validate_algebra_and_spectrum(ops, p47)
    ric_summary, ric_checks = validate_richardson_contraction(ops, p47)
    mrx_summary, mrx_checks = validate_multiradix_hilbert_lift(p47)
    buoy_sweep, buoy_checks = validate_buoy_transfer(ops["K"], p47, seed=seed, epsilons=epsilons)

    all_checks: dict[str, bool] = {}
    all_checks.update(alg_checks)
    all_checks.update(ric_checks)
    all_checks.update(mrx_checks)
    all_checks.update(buoy_checks)

    passed = sum(bool(v) for v in all_checks.values())
    total = len(all_checks)
    return {
        "status": "PASS" if passed == total else "FAIL",
        "passed": passed,
        "total": total,
        "seed": seed,
        "algebra_spectrum": alg_summary,
        "richardson_contraction": ric_summary,
        "multiradix_hilbert_lift": mrx_summary,
        "buoy_sweep": buoy_sweep,
        "checks": all_checks,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="First-Principles N-VQE / E47 Hilbert-Lifted Multiradix & Buoy Validator"
    )
    parser.add_argument("--seed", type=int, default=47, help="RNG seed for Hermitian noise")
    parser.add_argument(
        "--epsilons",
        type=float,
        nargs="+",
        default=[1.0, 10.0, 50.0],
        help="Perturbation amplitudes (must be < 54)",
    )
    parser.add_argument("--out", type=Path, default=None, help="Optional path to write JSON report")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    report = run_all(seed=args.seed, epsilons=tuple(args.epsilons))
    payload = json.dumps(report, indent=2)
    if args.out is not None:
        args.out.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    if report["passed"] != report["total"]:
        raise SystemExit(1)
