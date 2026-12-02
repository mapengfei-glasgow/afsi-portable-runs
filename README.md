# AFSI portable runs

Two immersed fluid–structure interaction (AFSI) cases from euclid34, packaged so they can be rerun on another Linux x86_64 machine:

| Case | Folder | Physics | Original run |
|---|---|---|---|
| PCA-mean left ventricle | `pca_mean_lv/` | HO-PDF myocardium, prescribed endocardial pressure + active tension, 1 s cycle, Q2/Q1 IPCS fluid (N=32), dt=5e-5 | 56 ranks, ~9.7 s/step; stopped by user at t=0.189 s (step 3780 of 20000) |
| Sphere, eqs. 43–44 | `sphere_eq44/` | isochoric neo-Hookean + log-J stabilisation (kappa=100), Chorin fluid (N=32), dt=1e-3 | 48 ranks, T=10 reached in 2.3 h, J in [0.919, 1.137] |

The solver library is upstream [npuheart/afsi](https://github.com/npuheart/afsi), pinned as the `afsi` submodule at `99df0ff`. Case-specific solver modules are copied in next to each driver:

- `pca_mean_lv/code/IPCSSolver_paper.py` comes from upstream commit `25cbace` (branch `feature/av2d-one-cycle`).
- `sphere_eq44/ChorinSolver_75d49d9.py` comes from upstream commit `75d49d9`.

The only change from the original run files: `sphere_eq44/run_eq44.py` now reads its mesh from `sphere_eq44/mesh/` instead of an absolute euclid34 path. All other code files match the SHA-256 hashes recorded in `*/reference_results/`.

## 1. Install (once per machine)

You need conda (Miniconda or Miniforge) and git, on Linux x86_64.

```bash
git clone --recurse-submodules https://github.com/mapengfei-glasgow/afsi-portable-runs.git
cd afsi-portable-runs
./setup_env.sh            # creates the conda env "afsi-runs" and builds afsic
conda activate afsi-runs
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

Quick check that everything works (about 1–2 min each):

```bash
NP=8 ./pca_mean_lv/run.sh smoke_pca --steps 3
NP=8 STEPS=5 ./sphere_eq44/launch.sh smoke_sphere
```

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

Compare your results against `*/reference_results/monitor.csv` from the original euclid runs.

## 3. Delete this repository afterwards

Deleting the GitHub repo does not remove copies that other people have already cloned or forked while it was public.

1. Web: open https://github.com/mapengfei-glasgow/afsi-portable-runs/settings, scroll to **Danger Zone**, click **Delete this repository**, then type the repo name to confirm.
2. Or with the GitHub CLI: `gh repo delete mapengfei-glasgow/afsi-portable-runs` (needs the `delete_repo` scope, which you can add with `gh auth refresh -s delete_repo`).
3. On each machine where you cloned it: `rm -rf afsi-portable-runs` and `conda env remove -n afsi-runs`.

## License

GPL-3.0, the same as upstream AFSI (see `LICENSE`).
