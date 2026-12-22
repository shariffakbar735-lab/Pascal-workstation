# Build with python -m PyInstaller --noconfirm PASCAL.spec
from pathlib import Path
import sys
from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs

root = Path(SPECPATH)
datas = [(str(root / "pascal/adapters" / f),"pascal/adapters") for f in ("node_debug.cjs","python_debug.py")] + [(str(root / "pascal/ui"), "pascal/ui"), (str(root / "LICENSE"), "licenses/PASCAL")]
binaries = []
if sys.platform == "win32":
    datas += collect_data_files("winpty", includes=["*.exe"])
    binaries += collect_dynamic_libs("winpty")

a = Analysis([str(root / "packaging/entry.py")], pathex=[str(root)],
             binaries=binaries, datas=datas, hiddenimports=["keyring.backends.Windows"] if sys.platform=="win32" else [],
             excludes=["playwright","pytest"], noarchive=False)
pyz = PYZ(a.pure)
icon = str(root / "packaging/pascal.ico") if sys.platform=="win32" else None
gui = EXE(pyz,a.scripts,[],exclude_binaries=True,name="PASCAL Workstation",console=False,icon=icon,upx=False)
cli = EXE(pyz,a.scripts,[],exclude_binaries=True,name="pascal",console=True,icon=icon,upx=False)
bundle = COLLECT(gui,cli,a.binaries,a.datas,name="PASCAL",upx=False)
