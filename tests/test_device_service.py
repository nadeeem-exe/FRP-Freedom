from app.device_service import DeviceService


def test_detects_adb_and_fastboot_without_duplicate_serial(monkeypatch):
    service = DeviceService(adb_path="adb.exe", fastboot_path="fastboot.exe")

    def fake_run(executable, *args):
        if executable == "adb.exe":
            if args == ("devices", "-l"):
                return 0, "List of devices attached\nABC123 device usb:1-1", ""
            if args[-2:] == ("getprop", "ro.product.manufacturer"):
                return 0, "Example", ""
            if args[-2:] == ("getprop", "ro.product.model"):
                return 0, "Phone 1", ""
            if args[-2:] == ("getprop", "ro.build.version.release"):
                return 0, "15", ""
            if args[-2:] == ("getprop", "ro.build.display.id"):
                return 0, "TEST15", ""
            if args[-2:] == ("getprop", "ro.build.version.security_patch"):
                return 0, "2025-10-01", ""
            if args[-2:] == ("getprop", "ro.boot.verifiedbootstate"):
                return 0, "green", ""
        if executable == "fastboot.exe" and args == ("devices",):
            return 0, "ABC123 fastboot", ""
        return 1, "", "unexpected"

    monkeypatch.setattr(service, "_run", fake_run)
    devices = service.detect_devices()

    assert len(devices) == 1
    assert devices[0].serial == "ABC123"
    assert devices[0].mode == "adb"
    assert devices[0].android_version == "15"


def test_fastboot_variable_name_is_allowlisted(monkeypatch):
    service = DeviceService(adb_path="adb.exe", fastboot_path="fastboot.exe")
    monkeypatch.setattr(service, "_run", lambda *_: (0, "", "product: test"))
    assert service.fastboot_getvar("SERIAL", "product") == "test"

    try:
        service.fastboot_getvar("SERIAL", "product;erase")
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid Fastboot variable was accepted")
