"""z5cube: shared Z5^3 (125-site) character / circulant / E47 tools.

Conventions (match Nick's repos and the Spectral Fabric agent):
  * sites = itertools.product(range(5), repeat=3), lexicographic, index i = 25*x1+5*x2+x3
    (= C-order reshape to (5,5,5)).
  * characters chi_k(x) = 125^(-1/2) exp(2*pi*i k.x/5)  (citizens.json #13).
  * internal carrier V2⊗V2⊗V2: site digit x_i <-> spin-2 weight m_i = 2 - x_i
    (commutant.py convention; the m -> -m reflection commutes with C, so P47 is
    identical under Spectral Fabric's k = m+2 convention).
  * coupled operator D = L_FCC ⊗ I125 + I125 ⊗ K^2 on 125x125 (space first, internal second).
"""
from .characters import sites, site_index, character_table, to_characters, from_characters
from .circulant import (circulant_matrix, symbol, apply_circulant, fcc_kernel,
                        fcc_laplacian, fcc_spectrum_exact, is_translation_invariant)
from .projectors import (casimir, selector_K, P47, P_const, E47_basis, project_const_E47,
                         residual_const_E47, residual_internal, apply_D, rayleigh_D, heat_residual_curve,
                         GAP_K2, LAMBDA_MAX_K2, RHO_STAR, GAP_FCC, GAP_D)
__version__ = "0.1.0"
