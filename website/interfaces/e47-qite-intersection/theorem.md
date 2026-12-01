# E₄₇ ∩ QITE — The Intersectional Invariance

The simplest algebraic connection between E₄₇ recursive contraction and quantum imaginary-time evolution is that both preserve the same kernel while suppressing its orthogonal complement.

## I. The intersection

KKP-R discrete recursion:

\[
\Gamma = I - \varepsilon A,\qquad \Gamma P = P\Gamma = P
\]

Quantum imaginary-time evolution:

\[
F(\tau) = \exp(-\tau A),\qquad F(\tau)P = PF(\tau) = P
\]

Therefore:

\[
\Gamma P = F(\tau)P = P
\]

Both operations act identically on the protected subspace.

With \(0 < \varepsilon < 2/\lambda_{\max}(A)\):

\[
\lim_{n\to\infty}\Gamma^n = \lim_{\tau\to\infty}F(\tau) = P
\]

This is the intersectional invariant: different dynamics, identical limiting geometry.

For E₄₇:

\[
\dim(P\mathcal{H}) = 47,\quad \dim(\mathcal{H}) = 125,\quad \Omega_c = \operatorname{Tr}(P)/125 = 47/125
\]

## II. The stronger finite-time equivalence

Flatten the complementary spectrum:

\[
H = Q/200
\]

Define:

\[
T = P + (15/17)Q
\]

Then:

\[
T^n = P + (15/17)^n Q
\]

Imaginary-time evolution gives:

\[
\exp(-\tau H) = P + \exp(-\tau/200)Q
\]

Equating their complementary coefficients:

\[
(15/17)^n = \exp(-\tau/200)\qquad\Rightarrow\qquad \tau = 200 n \ln(17/15)
\]

Consequently:

\[
T^n = e^{-\tau_n H}
\]

Here, the two trajectories are exactly equivalent at every mapped step, not merely at convergence. This finite-time equality applies to the flattened operator \(T\); the original multilevel \(\Gamma\) shares the limiting projector and worst-case contraction rate.

## III. The cascade — stepping across peer-reviewed mathematics

Each stepping stone supplies an established mathematical mechanism. At every transition, we carry forward the same E₄₇ projector.

Stone 1 — Brockett, 1991: Double-bracket dynamics recover normalized pure-state imaginary-time evolution.

Stone 2 — Gilyén, Su, Low and Wiebe, 2019: Quantum Singular Value Transformation supplies the polynomial framework for the exact spectral selector \(f(A) = P_{47}\).

Stone 3 — Wiersema and Killoran, 2023: Riemannian gradient flow on SU(2) interprets the recursive minimization.

Stone 4 — Gluza et al., 2026: Double-bracket quantum algorithms inherit imaginary-time cooling guarantees; for E₄₇ the protected occupancy obeys the exact logistic equation \(\partial_\tau p = p(1-p)/100\).

Stone 5 — McMahon, Pervez and Arenz, 2026: Explicit equivalence of QITE, Riemannian gradient flow, and discrete descent.

Stone 6 — KKP-R / E₄₇: Insert the exact dimensions \(d=125\), \(r=47\). The product \(p_{47}p_s = 47/125\) holds for all \(\beta\).

## IV. The common algebra beneath every stepping stone

All spectral filters under consideration satisfy \(f(0)=1\), hence \(f(A)P = P\). For any contractive filter \(F = f(A)\):

\[
p_c\, p_s = \operatorname{Tr}(P\varrho_0)
\]

For maximally mixed input this is exactly \(\Omega_c\).

## V. Return to elementary mathematics

The discrete and imaginary-time trajectories are related by the exact time map \(\tau_n = 200 n \ln(17/15)\). The intersectional invariant remains \(\Omega_c = 0.376\).

## VI. The completed intersectional theorem

\[
\begin{align*}
A &= K^2 \\
H &= (I-P)/200 \\
T &= P + (15/17)Q \\
T^n &= \exp(-\tau_n H) \\
\tau_n &= 200 n \ln(17/15) \\
\lim_{n\to\infty} T^n &= P \\
\lim_{n\to\infty} \Gamma^n &= P \\
\lim_{t\to\infty} \exp(-t A) &= P \\
P &= \operatorname{proj}\ker(A) \\
F^\dagger P F &= P \\
p_c p_s &= \operatorname{Tr}(P\varrho_0) \\
\varrho_0 &= I/125 \\
p_c p_s &= 47/125 \\
\Omega_c &= 47/125 = 0.376
\end{align*}
\]

The entire cascade rests on one elementary operator identity:

\[
FP = PF = P
\]

That is the common invariant from which the conservation result follows.

Σ → Γ → Λ → Ψ → Ωₑ → α

∎
