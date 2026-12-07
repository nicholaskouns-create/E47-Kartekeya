# Bound ⑨ — nonlinear Casimir–Lagrangian grid bridge

Theorem sources: [GridBounds.lean](GridBounds.lean), [GridBounds.v](GridBounds.v), [ConcreteE47.lean](ConcreteE47.lean), [ConcreteE47.v](ConcreteE47.v). [Pinned compiler runs](https://github.com/nicholaskouns-create/E47-Kartekeya/actions/workflows/grid-concrete-e47.yml).

## Composed invariant
Let P=P47, Q=I-P, K=(C-6I)(C-30I), Gamma=I-K²/99144, q=15/17. For a nonlinear step N and rho_next=Gamma N(rho), define V=||Q rho||², U=||Q N(rho)||². Require U-V=-D omega²+r, r<=D omega². From the exact concrete filter certificate, V_next<=q² U<=q² V. Hence V_n<= (225/289)^n V_0, e_n<=q^n e_0 for e=||Q rho||, and e_0=0 implies e_n=0. For a calibrated readout |Fpost-Ftarget|<=c e with c>=0, the corresponding envelope is c q^n e_0. Physical hypotheses from ①–③ and ⑤–⑦ must hold at every certified sample; the composed theorem proves ④ and ⑧/⑧′ along the trajectory. It does not derive persistence of every physical hypothesis from an initial grid point.

| Obligation | Lean / Coq identifier |
|---|---|
| Physical premise record and all conditional conclusions | GridHyp, GridSafe, grid_physical_bounds |
| Nonlinear dissipation and geometric energy | nonlinear_casimir_energy_bridge |
| Norm and zero leakage | nonlinear_casimir_norm_bridge |
| Physical bounds, energy, norm, flow readout, limit and zero leakage | nonlinear_casimir_lagrangian_bridge |
| Exact certified Casimir filter (no externally supplied q inequality) | ConcreteE47.grid_filter_step |
| Concrete 78-amplitude realization | ConcreteE47.concrete_nonlinear_grid_bridge, concrete_nonlinear_energy_bridge |

Lean core has rational amplitudes and the norm formulation explicitly takes a nonnegative square-root representative; the squared-energy formulation needs no square root. Coq uses real amplitudes. The original concrete mode certificate is retained. The nonlinear balance is an assumption on a calibrated physical lift, not a consequence of generic Lyapunov monotonicity or a frequency-only time series. No claim is made that arbitrary nonlinear torsion or gravitational dynamics meet it. Kernel confinement does not freeze the protected component; conservation of P rho requires a separate preservation identity for N.

## Executed witness
[Python and eight-qubit simulation receipt](nonlinear-python-receipt.json). Independent exact rational synthetic grid points satisfy the original physical hypotheses and the composed envelope. In all 125 spectral coordinates use N(rho)=P rho+Q rho/(1+||Q rho||²). The eight-qubit unitary simulates Gamma after classical nonlinear preprocessing, not a nonlinear quantum gate.

## Telemetry and publication
NESO, ERCOT and GPPD observations retain their existing independent bounds. Recovery certification remains NOT_ESTABLISHED until the lift, nonlinear balance and readout comparison are supplied for a physical model, with provenance and parameter units. A finite measured trace alone does not prove an infinite-horizon envelope. Existing warnings remain distinct from certified conditional bounds. [Instrument](../index.html) · [Observed Dynamics](../observatory.html) · [Bridge laboratory](../bridge.html).

The prior build logs and receipts are historical snapshots. The current bridge compilation receipt and SHA-256 manifest identify the exact extended source revision. This is a proof-carrying architecture research artifact, not an operational grid security guarantee or a submitted funding application.

## Executed dual-prover closure

[Source-pinned dual compiler receipt](nonlinear-dual-receipt.json) · [Lean output](build_nonlinear_lean.log) · [Coq output](build_nonlinear_coq.log) · [SHA-256 manifest](BRIDGE_SHA256SUMS). Both pinned compilers and the Python witness passed in run 47942403409. The additional explicit Euler realization uses a bounded nonlinear gain and a nonexpansive Euler step under 0<=h<=2M/D; `ConcreteE47.explicit_euler_grid_bridge` composes that stage with the checked filter. `protectedStage_preserves` separately checks the protected-stage identity for that realization. The user-defined physical premises and readout calibration remain required.

## Explicit Euler specialization

`GridBounds.euler_factor_nonexpansive`, `nonlinearEuler_energy_le` and `euler_lyapunov_implies_e47_contraction` derive the single-step estimate from M,D>0, 0≤h≤2M/D and a state-dependent gain a(x)=min(1,|x|), not an assumed error recurrence. `ConcreteE47.explicit_euler_grid_bridge` composes the actual 78 complementary modal factors with the nonlinear Euler update, physical premise record and calibrated flow readout; `protectedStage_preserves` explicitly copies the protected coordinates. Both pinned compilers passed on revision 9de1db5a0e602e15f04fb167aecf284468d73424. [Dual-prover receipt](nonlinear-dual-receipt.json) · [Expanded numerical receipt](nonlinear-python-receipt.json) · [Manifest](BRIDGE_SHA256SUMS).

The explicit gain is a constructed normalized-coordinate update; its nonlinear dissipative balance does not identify it with arbitrary physical-grid, metric or torsion dynamics. For an actual physical model M,D,h and the lift/readout must be justified in matching units.
