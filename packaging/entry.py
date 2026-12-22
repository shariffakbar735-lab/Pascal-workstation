"""Both packaged programs use the same bundled modules and assets."""

import sys
from pathlib import Path

if Path(sys.executable).stem.lower() == "pascal":
    from pascal.cli import main

    raise SystemExit(main())
else:
    from pascal.desktop import launch

    launch()
