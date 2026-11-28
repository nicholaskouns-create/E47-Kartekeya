# CERN Spectral certificate: record 545 / Dimuon_DoubleMu.csv (dimuon_doublemu)

- Generated: 2026-11-28T13:05:02-08:00 (America/Los_Angeles)
- Record: opendata.cern.ch/record/545: Datasets derived from the Run2011A SingleElectron, SingleMu, DoubleElectron, and DoubleMu primary datasets; DOI: none listed in record metadata; license {'attribution': 'CC0-1.0'}
- File: https://opendata.cern.ch/eos/opendata/cms/Run2011A/DoubleMu/CSV/12Oct2013-v1/Dimuon_DoubleMu.csv (13935840 bytes); adler32:5b87a72a (matches catalog: True); sha256 58caa45c580f8bcf4b457281c8525a56de0e0b8eb0e0b29e86a9b655a8e64d35
- Embedding: x=log10 M bin [0.3,300] GeV, y=rapidity bin [-2.4,2.4], z=phi bin [-pi,pi); pi=25x+5y+z; events 100000; clipped M 24
- Occupancy: 125/125 sites populated; min 64, median 481.0, max 3409; entropy 6.281/6.966 bits
  - marginals logM [6090, 19206, 48580, 20474, 5650], rapidity [7337, 25701, 34346, 25515, 7101], phi [20039, 19867, 19877, 19798, 20419]
- Spectral weights of f: constant 0.4626, gap modes 0.3811, E47 (internal) 0.1515 (vs Omega_c 47/125 = 0.376)
- Headline gamma = (15-3*sqrt5)/2 = 4.145898033750 (FCC Laplacian gap, numeric 4.145898033750)

| state | max step ratio (checked) | bound exp(-gamma dt) | tail rate | fit rate | pass |
|---|---|---|---|---|---|
| product_state | rel excess -9.64e-08 | 0.8127799245 | 4.1458991 | 4.1459022 | True |
| diagonal_state | rel excess -1.03e-06 | 0.8127799245 | 4.1459084 | 4.1459338 | True |

- Discrete internal map Gamma = I - K^2/99144: max ratio 0.8823519372 vs 15/17 = 0.8823529412; pass True
- Other gap conventions: cubic (5-sqrt5)/2 = 1.3819660113; gamma_fcc / gamma_cubic = 3.000000; lambda_min(Q^T L_cubic Q) = 1.7571797866; lambda_min(Q^T L_fcc Q) = 4.8040247459. gamma_fcc = 3*(5-sqrt5)/2 exactly because the FCC gap modes w have a=3 directions s in S with w.s = +-1 mod 5, each contributing 2(1-cos 2pi/5); it is a different graph (12 neighbours), not a rescaling of the cubic L. Q^T L Q (approx 1.7572 for cubic L) is the E47-compressed Laplacian in the site==internal-basis identification; it is NOT the gap of D = L(x)I + I(x)B, whose gap is the bare spatial gap. Headline bound uses gamma_fcc.
- **Verdict: PASS.** Numeric floating-point check that the observed per-step residual ratios never exceed exp(-gamma*dt) (and 15/17 for the discrete internal map). It instantiates a theorem already proved in the repo; it is not a proof, and passing it says nothing physical about the CMS data, which only sets the initial state.
- Code: /workspace/cern-spectral/run_filter.py sha256 e867c779be8b667a538ee9455e42087d80e696dd36e359f2d1bfd2096146439a; module /workspace/cern-spectral/z5lattice.py sha256 eecdcd25a0b50be7936127a4168a3e0400e872d0302718bb277d817542826e1e
- Sources: {'repo': 'nicholaskouns-create/E47-Kartekeya', 'commit': 'e9be2deefb3e188b2a552be235ab73af173433bf', 'gamma_def': 'website/interfaces/fcc-e47-spatial-lift/index.html (+ fcc_e47_validation.py)', 'gamma_citizen': 'website/citizens/citizens.json civic_id 12 (machine_validated=false)', 'Gamma_discrete': 'E47-Foundry-Lifetime-Intersection research/e47-invariant-transport-gradient-2026-11-20.md @ 0c6062a2'}
