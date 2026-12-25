# WarehouseFinder Free 1.0.0 source

To run the portable app, download the Windows ZIP under Releases. This repository contains the standalone source snapshot and its tests. See LICENSE.md for terms.

## Windows x64 development environment

The release was built with CPython 3.14.6 x64 including Tcl/Tk. Use a fresh writable checkout. Exit any running instance before UI tests. Run in PowerShell with a virtual environment activated.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/test_core.py
python src/test_flexible.py
python src/test_speed.py
python src/test_ui.py
python src/main.py
```

The program creates a local data directory. Use fictional records when testing. The UI tests open windows. The optional test_hover.py moves the mouse.

## Local build

Run `.\build.ps1` from the repository root. Output is in dist/v1.0.0/WarehouseFinder. This builds a local application, not the public release ZIP. The release includes additional notices and omits Microsoft redistributable DLLs. Keep build artifacts, local data and configuration out of Git.
