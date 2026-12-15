# Installation and PyInstaller Packaging

## Development installation

1. Install Python 3.12 or newer.
2. Install Android SDK Platform Tools.
3. Add the folder containing `adb.exe` and `fastboot.exe` to Windows `PATH`.
4. Open the project in a terminal.

```powershell
py -3.12 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
python -m app
```

## Windows executable

```powershell
pip install pyinstaller
pyinstaller --name "FRP Freedom" --windowed --noconsole --clean --onefile app/__main__.py
```

Bundle Platform Tools separately if the target computer does not already have the Android SDK:

```powershell
pyinstaller --name "FRP Freedom" --windowed --noconsole --clean --onefile --add-binary "C:\Android\platform-tools\adb.exe;." --add-binary "C:\Android\platform-tools\fastboot.exe;." app/__main__.py
```

## Verification

```powershell
python -m pytest
python -m compileall -q app tests
Test-Path ".\dist\FRP Freedom.exe"
Start-Process ".\dist\FRP Freedom.exe"
Get-Process -Name "FRP Freedom"
```

Stop the test process after the window is verified:

```powershell
Get-Process -Name "FRP Freedom" | Stop-Process
```

Verify the executable on a clean Windows VM with a test device and no special user permissions. Code-signing the final executable is recommended for enterprise distribution.
