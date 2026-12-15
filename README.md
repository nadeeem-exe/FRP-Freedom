<p align="center">
  <a href="https://github.com/nadeeem-exe/FRP-Freedom">
    <img src="docs/banner.svg" alt="FRP Freedom — Android FRP diagnostics and authorized recovery guidance" width="100%">
  </a>
</p>

# FRP Freedom – Android FRP Recovery & Diagnostics Tool

FRP Freedom is a Windows desktop application for authorized Android technicians and repair professionals. It provides read-only ADB/Fastboot detection, device metadata diagnostics, ownership guidance, official recovery resources, local operation history, and exportable diagnostic reports.

## Safety boundaries

- No credential collection or account-password handling.
- No Google FRP bypass or account verification circumvention.
- No Android security exploit or bootloader exploit automation.
- No flashing, erasing, unlocking, or other destructive commands.
- Recovery workflows require explicit ownership authorization.
- Fastboot use is limited to `getvar`; ADB use is limited to read-only `devices`, `-l`, and `getprop`.

## Quick start

### Live demo

Try the browser-only preview at **https://nadeeem-exe.github.io/FRP-Freedom/**. It uses synthetic sample data and does not access USB devices, run ADB/Fastboot, or send data to a backend.

```powershell
py -3.12 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
python -m app
```

Install Android SDK Platform Tools and add `adb.exe` and `fastboot.exe` to `PATH`, or set `FRP_FREEDOM_ADB` and `FRP_FREEDOM_FASTBOOT` environment variables before launch.

For the API:

```powershell
python run_api.py
```

Open `http://127.0.0.1:8765/docs`.

## Test

```powershell
pip install -r requirements-dev.txt
pytest
```
