#!/usr/bin/env bash
# Build this case's modified afsic C++ extension into afsi/afsic/src/afsic/ (launch.py imports from there,
# not from the env-wide afsic). Run once, inside the env from ../setup_env.sh.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
: "${CONDA_PREFIX:?activate the env from ../setup_env.sh first}"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
export CMAKE_BUILD_PARALLEL_LEVEL=${CMAKE_BUILD_PARALLEL_LEVEL:-8}
python -m pip install --no-build-isolation --no-deps --target "$build" -v ./afsi/afsic
cp "$build"/afsic/afsic_ext*.so afsi/afsic/src/afsic/
python launch.py --check
