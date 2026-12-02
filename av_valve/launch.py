from pathlib import Path
import sys,runpy
root=Path(__file__).resolve().parent
# Isolate this run from the Conda environment's pre-existing editable AFSI finder.
sys.meta_path[:]=[f for f in sys.meta_path if '_editable_skbc_afsic' not in type(f).__module__]
sys.path.insert(0,str(root/'afsi/afsic/src'))
if len(sys.argv)>1 and sys.argv[1]=='--check':
 import dolfinx,petsc4py,mpi4py,afsic
 print('Runtime',dolfinx.__version__,petsc4py.__version__,mpi4py.__version__,afsic.__file__)
else:
 runpy.run_path(str(root/'afsi/afsic/demo/semilunar_valve/main.py'),run_name='__main__')
