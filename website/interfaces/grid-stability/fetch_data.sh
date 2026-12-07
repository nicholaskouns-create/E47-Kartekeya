#!/usr/bin/env bash
# Fetch the public inputs used by validate_grid.py into ./data (not committed; ~105 MB).
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p data; cd data
# WRI Global Power Plant Database v1.3.0 (same dataset as Earth Engine WRI/GPPD/power_plants, EE copy is v1.1.0).
curl -fsSL -o gppd_github.csv https://raw.githubusercontent.com/wri/global-power-plant-database/master/output_database/global_power_plant_database.csv
# NESO (GB) historic system frequency, 1 s resolution, August 2019 (NESO Open Data Licence).
curl -fsSL -o neso_f-2019-8.csv https://api.neso.energy/dataset/cb1cc925-ecd8-4406-b021-3a3f368196e1/resource/819a0821-cc6d-4909-a1ea-7dba5cab0c33/download/f-2019-8.csv
# MATPOWER test cases (BSD-3-Clause).
curl -fsSL -o case14.m  https://raw.githubusercontent.com/MATPOWER/matpower/master/data/case14.m
curl -fsSL -o case118.m https://raw.githubusercontent.com/MATPOWER/matpower/master/data/case118.m
sha256sum gppd_github.csv neso_f-2019-8.csv case14.m case118.m
