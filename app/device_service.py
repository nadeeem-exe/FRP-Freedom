from __future__ import annotations

import re
import shutil
import subprocess
import os
from datetime import datetime, timezone
from pathlib import Path

from app.models import DeviceInfo
from app.logging_setup import setup_logging

logger = setup_logging()

class DeviceCommunicationError(RuntimeError):
    pass

class DeviceService:
    def __init__(self, adb_path: str | None = None, fastboot_path: str | None = None) -> None:
        self.adb_path = adb_path or os.getenv("FRP_FREEDOM_ADB") or shutil.which("adb")
        self.fastboot_path = fastboot_path or os.getenv("FRP_FREEDOM_FASTBOOT") or shutil.which("fastboot")

    def _run(self, executable: str | None, *args: str) -> tuple[int, str, str]:
        if not executable:
            return 127, "", "Android SDK Platform Tools executable was not found"
        try:
            result = subprocess.run(
                [executable, *args],
                capture_output=True,
                text=True,
                timeout=8,
                check=False,
            )
            return result.returncode, result.stdout.strip(), result.stderr.strip()
        except (subprocess.TimeoutExpired, OSError) as exc:
            logger.warning("Command execution failed: %s", exc)
            return 126, "", str(exc)

    def detect_devices(self) -> list[DeviceInfo]:
        devices: list[DeviceInfo] = []
        adb_code, adb_out, adb_err = self._run(self.adb_path, "devices", "-l")
        if adb_code == 0:
            for line in adb_out.splitlines()[1:]:
                parts = line.split()
                if len(parts) >= 2:
                    serial, state = parts[0], parts[1]
                    if state != "device":
                        devices.append(DeviceInfo(serial=serial, mode=f"adb-{state}",
                                                  usb_debugging="unknown"))
                        continue
                    devices.append(self._adb_device_info(serial))
        elif adb_code not in (127,):
            logger.error("ADB detection failed: %s", adb_err)

        fastboot_code, fastboot_out, fastboot_err = self._run(self.fastboot_path, "devices")
        if fastboot_code == 0:
            for line in fastboot_out.splitlines():
                parts = line.split()
                if parts:
                    serial = parts[0]
                    if not any(d.serial == serial for d in devices):
                        devices.append(DeviceInfo(serial=serial, mode="fastboot",
                                                  bootloader_status="fastboot reachable"))
        elif fastboot_code not in (127,):
            logger.error("Fastboot detection failed: %s", fastboot_err)
        return devices

    def _adb_read(self, serial: str, prop: str) -> str | None:
        code, out, _ = self._run(self.adb_path, "-s", serial, "shell", "getprop", prop)
        return out if code == 0 and out else None

    def _adb_device_info(self, serial: str) -> DeviceInfo:
        manufacturer = self._adb_read(serial, "ro.product.manufacturer")
        model = self._adb_read(serial, "ro.product.model")
        android = self._adb_read(serial, "ro.build.version.release")
        build = self._adb_read(serial, "ro.build.display.id")
        patch = self._adb_read(serial, "ro.build.version.security_patch")
        return DeviceInfo(
            serial=serial,
            mode="adb",
            manufacturer=manufacturer,
            model=model,
            android_version=android,
            build_number=build,
            security_patch=patch,
            usb_debugging="enabled",
            bootloader_status=self._adb_read(serial, "ro.boot.verifiedbootstate"),
        )

    def fastboot_getvar(self, serial: str, variable: str) -> str | None:
        if not re.fullmatch(r"[a-zA-Z0-9_.:-]+", variable):
            raise ValueError("Invalid fastboot variable")
        code, out, err = self._run(self.fastboot_path, "-s", serial, "getvar", variable)
        output = f"{out}\n{err}"
        match = re.search(rf"{re.escape(variable)}(?:\:|\s)+(.+)", output)
        return match.group(1).strip() if code == 0 and match else None
