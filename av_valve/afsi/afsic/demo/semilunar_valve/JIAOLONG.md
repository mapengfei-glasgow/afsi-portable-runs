The debug branch is based on upstream default-branch commit `99df0ff`.
The semilunar driver was ported from upstream `demo-semilunar-valve`.

Use the **original/** (untranslated) directory from
`mesh_64x64x256_shift1mm.zip`: the driver translates the geometry into
the Eulerian box. Run a two-step assembly check before the full 1.5 s:

```sh
NX=16 NY=16 NZ=64 H=0.25 DT=0.0001 T_END=1.5 STEPS=2 OUTPUT_EVERY=1 \
P_AMPLITUDE_MMHG=2 MESH_DIR=/tmp/av3_t12_persistent_input/mesh_64x64x256_shift1mm/original \
OUTPUT_PATH=/tmp/afsi-semilunar-smoke python3 main.py
```

Remove `STEPS=2` for the full 15,000 steps, and use a separate output directory
on a volume with sufficient capacity. The inlet pressure is applied through
Chorin's pressure solve and held at −2 mmHg from 0.75 s. This is not a
discrete equivalence to FDM's pressure boundary implementation. The AFSI
driver retains its original volumetric tether on the wall and leaflet
extensions. The FDM run used a fixed Brinkman wall instead.
