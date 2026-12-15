from app.frp_service import FrpDiagnosticService
from app.models import DeviceInfo


def test_unauthorized_diagnostic_is_blocked():
    device = DeviceInfo(serial="ABC", mode="adb")
    report = FrpDiagnosticService().diagnose(device, authorized=False)
    assert report.authorization_confirmed is False
    assert report.summary == "Authorization required"
    assert report.findings[0].code == "AUTH_REQUIRED"


def test_authorized_diagnostic_returns_read_only_guidance():
    device = DeviceInfo(serial="ABC", mode="adb")
    report = FrpDiagnosticService().diagnose(device, authorized=True)
    assert report.authorization_confirmed is True
    assert any(finding.code == "GOOGLE_FRP_INFO" for finding in report.findings)
