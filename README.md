# AFSI portable runs

Three immersed fluid–structure interaction (AFSI) cases from euclid34, packaged so they can be rerun on another Linux x86_64 machine:

| Case | Folder | Physics | Original run |
|---|---|---|---|
| PCA-mean left ventricle | `pca_mean_lv/` | HO-PDF myocardium, prescribed endocardial pressure + active tension, 1 s cycle, Q2/Q1 IPCS fluid (N=32), dt=5e-5 | 56 ranks, ~9.7 s/step; stopped by user at t=0.189 s (step 3780 of 20000) |
| Sphere, eqs. 43–44 | `sphere_eq44/` | isochoric neo-Hookean + log-J stabilisation (kappa=100), Chorin fluid (N=32), dt=1e-3 | 48 ranks, T=10 reached in 2.3 h, J in [0.919, 1.137] |
| Aortic valve, trial r3 | `av_valve/` | neo-Hookean leaflets shifted 1 mm off the centreline, fixed Brinkman wall, 2 mmHg sine inlet pressure (held at −2 mmHg from 0.75 s), Chorin fluid 16×16×64, dt=1e-4, CGS units | 16 ranks, T=1.5 s reached in ~7 h, min J 0.349 |

The solver library is upstream [npuheart/afsi](https://github.com/npuheart/afsi), pinned as the `afsi` submodule at `99df0ff`. Case-specific solver modules are copied in next to each driver:

- `pca_mean_lv/code/IPCSSolver_paper.py` comes from upstream commit `25cbace` (branch `feature/av2d-one-cycle`).
- `sphere_eq44/ChorinSolver_75d49d9.py` comes from upstream commit `75d49d9`.

The aortic-valve case is different: it uses its own modified copy of AFSI in `av_valve/afsi/`. That copy is based on `99df0ff`, adds the semilunar-valve driver ported from upstream `demo-semilunar-valve`, and changes the C++ coupling (`IBMesh3D.h`, `main.h`), `ChorinSolver.py` and `utilities.py`. `av_valve/launch.py` imports this copy instead of the env-wide afsic.

The only change from the original run files: `sphere_eq44/run_eq44.py` now reads its mesh from `sphere_eq44/mesh/` instead of an absolute euclid34 path. All other code files match the SHA-256 hashes recorded in `*/reference_results/`.

The valve and wall meshes in `av_valve/mesh/` are the exact files used by r3. They were built by `generate_mesh.py` from the LS-DYNA ICFD example "Advanced: Heart Valve" (https://lsdyna.ansys.com/heartvalve/), with these settings:

```
H=0.125 H_SOLID=0.03125 VALVE_REFINE=1 VALVE_SHIFT=0.1
```

Rerunning the generator now gives a close but not identical wall mesh.

## 1. Install (once per machine)

You need conda (Miniconda or Miniforge) and git, on Linux x86_64.

```bash
git clone --recurse-submodules https://github.com/mapengfei-glasgow/afsi-portable-runs.git
cd afsi-portable-runs
./setup_env.sh            # creates the conda env "afsi-runs" and builds afsic
conda activate afsi-runs
./av_valve/build_afsic.sh # builds the valve case's modified afsic (needed only for av_valve)
```

`environment-explicit.txt` is an exact package list: DOLFINx 0.10.0, PETSc 3.25.6 and MPICH 5.0.1. For other platforms, follow `afsi/install.md` with `fenics-dolfinx=0.10.0` instead.

## 2. Run

Both scripts take the MPI size from `NP`. Run them inside `tmux`/`screen` or under `nohup`, because they take many hours.

```bash
# PCA-mean LV, full 1 s cycle (20000 steps; about 54 h on 56 cores at the original speed)
NP=56 ./pca_mean_lv/run.sh full_cycle
NP=56 ./pca_mean_lv/run.sh full_cycle --resume     # continue from the latest checkpoint after an interruption

# Sphere eqs. 43-44, T=10 (10000 steps; 2.3 h on 48 cores)
NP=48 ./sphere_eq44/launch.sh full_T10
NP=48 ./sphere_eq44/launch.sh full_T10_b full_T10/checkpoints/step_00005000   # restart: same NP as the run that wrote it
```

```bash
# Aortic valve r3, T=1.5 s (15000 steps; about 7 h on 16 cores)
NP=16 ./av_valve/run.sh full_1p5s
RESUME=1 NP=16 ./av_valve/run.sh full_1p5s           # continue from full_1p5s/checkpoint.npz
```

Quick check that everything works (about 1–2 min each):

```bash
NP=8 ./pca_mean_lv/run.sh smoke_pca --steps 3
NP=8 STEPS=5 ./sphere_eq44/launch.sh smoke_sphere
NP=16 STEPS=1 T_END=0.0001 OUTPUT_EVERY=1 HISTORY_EVERY=1 ./av_valve/run.sh smoke_av
```

With `HISTORY_EVERY=1`, the valve smoke test writes a step-1 row to `smoke_av/history.csv`. It should match r3: `max_u=4.888779e-05`, `max_p=1.675325e+00`.

### Outputs

Output folders are git-ignored.

- `pca_mean_lv/<out>/` contains:
  - `monitor.csv`, `status.json` and `latest_checkpoint.json`;
  - the last two MPI checkpoints;
  - P2 solid snapshots `solid_*.npz`;
  - fluid XDMF files.
- `sphere_eq44/<out>/` contains:
  - `monitor.csv`, `completion.json`;
  - `velocity` and `solid_force` XDMF/H5;
  - the last two checkpoints.
- `av_valve/<out>/` contains:
  - `history.csv` and `checkpoint.npz`;
  - `snapshot_*.npz` with native Q2 velocity;
  - pressure XDMF;
  - `<out>.metrics.log`, written by `analyze_trial.py`.

Compare your results against `*/reference_results/monitor.csv` from the original euclid runs.

## 3. Delete this repository afterwards

Deleting the GitHub repo does not remove copies that other people have already cloned or forked while it was public.

1. Web: open https://github.com/mapengfei-glasgow/afsi-portable-runs/settings, scroll to **Danger Zone**, click **Delete this repository**, then type the repo name to confirm.
2. Or with the GitHub CLI: `gh repo delete mapengfei-glasgow/afsi-portable-runs` (needs the `delete_repo` scope, which you can add with `gh auth refresh -s delete_repo`).
3. On each machine where you cloned it: `rm -rf afsi-portable-runs` and `conda env remove -n afsi-runs`.

## License

The code is GPL-3.0, the same as upstream AFSI (see `LICENSE`). The valve geometry is derived from Ansys's public LS-DYNA example, and Ansys's own terms apply to that source.
