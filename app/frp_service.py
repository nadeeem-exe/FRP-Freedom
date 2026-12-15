from app.models import DeviceInfo, DiagnosticFinding, DiagnosticReport

class FrpDiagnosticService:
    def diagnose(self, device: DeviceInfo, authorized: bool) -> DiagnosticReport:
        findings: list[DiagnosticFinding] = []
        if not authorized:
            findings.append(DiagnosticFinding(
                code="AUTH_REQUIRED",
                severity="blocked",
                title="Ownership authorization required",
                description="FRP recovery workflows require proof of authorization.",
                action="Confirm ownership or authorized technician status before continuing.",
            ))
        else:
            findings.append(DiagnosticFinding(
                code="GOOGLE_FRP_INFO",
                severity="info",
                title="Google Factory Reset Protection",
                description="FRP is an Android anti-theft feature that requires the previously associated account after a reset.",
                action="Use Google Account Recovery or the device manufacturer's official recovery service.",
            ))
            if device.mode.startswith("adb"):
                findings.append(DiagnosticFinding(
                    code="ADB_DIAGNOSTIC",
                    severity="ok",
                    title="Authorized ADB diagnostics available",
                    description="The device is visible in a diagnostic ADB state.",
                    action="Continue with read-only device information checks.",
                ))
            elif device.mode == "fastboot":
                findings.append(DiagnosticFinding(
                    code="FASTBOOT_DIAGNOSTIC",
                    severity="warning",
                    title="Fastboot mode detected",
                    description="Bootloader modes expose limited FRP-related information.",
                    action="Do not flash or unlock the bootloader without documented authorization.",
                ))
            else:
                findings.append(DiagnosticFinding(
                    code="STATE_UNSUPPORTED",
                    severity="warning",
                    title="FRP state cannot be verified",
                    description="The current connection state does not provide a supported protection-status API.",
                    action="Use official recovery channels and do not attempt security bypass procedures.",
                ))

        summary = "Authorization required" if not authorized else "Read-only FRP diagnostic completed"
        return DiagnosticReport(serial=device.serial, summary=summary, findings=findings,
                                authorization_confirmed=authorized)
