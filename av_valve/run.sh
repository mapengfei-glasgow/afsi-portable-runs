#!/usr/bin/env bash
# Aortic (semilunar) valve AFSI, trial r3: FE-weighted transfer, incremental pressure, midpoint coupling,
# fixed Brinkman wall, 2 mmHg sine inlet pressure held at -2 mmHg from 0.75 s, T=1.5 s at dt=1e-4,
# 16x16x64 fluid grid (H=0.25 cm). Units: CGS.
# Usage: NP=16 ./run.sh [out_dir]       RESUME=1 NP=16 ./run.sh [out_dir] continues from out_dir/checkpoint.npz
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
: "${CONDA_PREFIX:?activate the env from ../setup_env.sh first}"
np=${NP:-16}
out=${1:-full_1p5s}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 XDG_CACHE_HOME="$PWD/jit-cache"
export DT=0.0001 FIXED_BRINKMAN_WALL=1 IB_DIRECT_LOAD=1 FE_WEIGHTED_TRANSFER=1 SKEW_CONVECTION=1 CONVECTION_SCALE=1 INCREMENTAL_PRESSURE=1 COUPLING_MIDPOINT=1
export MESH_DIR="$PWD/mesh" RESUME=${RESUME:-0} NX=16 NY=16 NZ=64 H=0.25 NATIVE_Q2_SNAPSHOTS=1
export P_AMPLITUDE_MMHG=2 T_END=${T_END:-1.5} STEPS=${STEPS:-15000} OUTPUT_EVERY=${OUTPUT_EVERY:-250} CHECKPOINT_EVERY=50 HISTORY_EVERY=${HISTORY_EVERY:-50}
export OUTPUT_PATH="$PWD/$out"
mpiexec -n "$np" python -u launch.py 2>&1 | tee -a "$out.log"
python analyze_trial.py "$out" > "$out.metrics.log"
