#!/usr/bin/env bash
# Create the conda env used by both runs and build afsic from upstream AFSI pinned at 99df0ff.
# Usage: ./setup_env.sh [env_name]   (default env name: afsi-runs; linux-64 only)
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
env_name=${1:-afsi-runs}
source "$(conda info --base)/etc/profile.d/conda.sh"

conda create -y -n "$env_name" --file environment-explicit.txt
conda activate "$env_name"
python -m pip install -r requirements-pip.txt

git submodule update --init afsi
export CMAKE_BUILD_PARALLEL_LEVEL=${CMAKE_BUILD_PARALLEL_LEVEL:-8}
python -m pip install --no-build-isolation -v ./afsi/afsic

python -c 'import dolfinx, afsic; print("DOLFINx", dolfinx.__version__, "| afsic OK")'
echo "Done. Activate with: conda activate $env_name"
