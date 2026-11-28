# CERN Spectral certificate: record 5200 / 4mu_2012.csv (higgs4mu_2012)

- Generated: 2026-11-28T13:06:19-08:00 (America/Los_Angeles)
- Record: opendata.cern.ch/record/5200: Higgs candidate events from CMS 2011 and 2012 open data release selected in the Higgs-to-four-lepton analysis example; DOI: 10.7483/OPENDATA.CMS.YGG7.333M; license {'attribution': 'CC0-1.0'}
- File: https://opendata.cern.ch/eos/opendata/cms/derived-data/run1-physics-candidates/higgs/13424-v5/4mu_2012.csv (28664 bytes); adler32:d176e9e1 (matches catalog: True); sha256 0e0fb5a9159e30491b18b6b7888871e394386827f966d502a2e3cc40bf09065d
- Embedding: x=log10 M bin [0.3,300] GeV, y=rapidity bin [-2.4,2.4], z=phi bin [-pi,pi); pi=25x+5y+z; events 95; clipped M 12
- Occupancy: 21/125 sites populated; min 0, median 0.0, max 8; entropy 4.175/6.966 bits
  - marginals logM [0, 0, 0, 0, 95], rapidity [9, 20, 30, 32, 4], phi [21, 20, 14, 21, 19]
- Spectral weights of f: constant 0.1325, gap modes 0.3063, E47 (internal) 0.4073 (vs Omega_c 47/125 = 0.376)
- Headline gamma = (15-3*sqrt5)/2 = 4.145898033750 (FCC Laplacian gap, numeric 4.145898033750)

| state | max step ratio (checked) | bound exp(-gamma dt) | tail rate | fit rate | pass |
|---|---|---|---|---|---|
| product_state | rel excess -9.10e-08 | 0.8127799245 | 4.1458989 | 4.1459018 | True |
| diagonal_state | rel excess -8.54e-07 | 0.8127799245 | 4.1459055 | 4.1459267 | True |

- Discrete internal map Gamma = I - K^2/99144: max ratio 0.8823336405 vs 15/17 = 0.8823529412; pass True
- Other gap conventions: cubic (5-sqrt5)/2 = 1.3819660113; gamma_fcc / gamma_cubic = 3.000000; lambda_min(Q^T L_cubic Q) = 1.7571797866; lambda_min(Q^T L_fcc Q) = 4.8040247459. gamma_fcc = 3*(5-sqrt5)/2 exactly because the FCC gap modes w have a=3 directions s in S with w.s = +-1 mod 5, each contributing 2(1-cos 2pi/5); it is a different graph (12 neighbours), not a rescaling of the cubic L. Q^T L Q (approx 1.7572 for cubic L) is the E47-compressed Laplacian in the site==internal-basis identification; it is NOT the gap of D = L(x)I + I(x)B, whose gap is the bare spatial gap. Headline bound uses gamma_fcc.
- **Verdict: PASS.** Numeric floating-point check that the observed per-step residual ratios never exceed exp(-gamma*dt) (and 15/17 for the discrete internal map). It instantiates a theorem already proved in the repo; it is not a proof, and passing it says nothing physical about the CMS data, which only sets the initial state.
- Code: /workspace/cern-spectral/run_filter.py sha256 e867c779be8b667a538ee9455e42087d80e696dd36e359f2d1bfd2096146439a; module /workspace/cern-spectral/z5lattice.py sha256 eecdcd25a0b50be7936127a4168a3e0400e872d0302718bb277d817542826e1e
- Sources: {'repo': 'nicholaskouns-create/E47-Kartekeya', 'commit': 'e9be2deefb3e188b2a552be235ab73af173433bf', 'gamma_def': 'website/interfaces/fcc-e47-spatial-lift/index.html (+ fcc_e47_validation.py)', 'gamma_citizen': 'website/citizens/citizens.json civic_id 12 (machine_validated=false)', 'Gamma_discrete': 'E47-Foundry-Lifetime-Intersection research/e47-invariant-transport-gradient-2026-11-20.md @ 0c6062a2'}
