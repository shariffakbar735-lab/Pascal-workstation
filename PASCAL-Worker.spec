# Standalone console distribution, no webview, desktop or shell.
from pathlib import Path
root=Path(SPECPATH)
a=Analysis([str(root / "packaging/worker_entry.py")],pathex=[str(root)],
    binaries=[],datas=[],hiddenimports=[],excludes=["pascal.extensions","pascal.market","pascal_sdk","playwright","pytest","webview","pascal.studio","pascal.durable","pascal.desktop","pascal.cli","pascal.native","winpty","pascal.lab","pascal.netprobe","pascal.netobserve","pascal.security","pascal.security_reports","reportlab","pascal.security_checks","pascal.security_files","pascal.security_dependencies","pascal.security_crypto","pascal.infrastructure","paramiko","boto3","botocore","pascal.development","pascal.dev_files","pascal.dev_process","pascal.dev_debug","pascal.dev_services","pascal.dev_state","pg8000","pymysql","yaml","pascal.packets"],noarchive=False)
pyz=PYZ(a.pure)
cli=EXE(pyz,a.scripts,[],exclude_binaries=True,name="pascal-worker",console=True,icon=str(root/"packaging/pascal.ico"),upx=False)
bundle=COLLECT(cli,a.binaries,a.datas,name="PASCAL-Worker",upx=False)
