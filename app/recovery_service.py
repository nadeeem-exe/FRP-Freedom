from app.models import DiagnosticFinding

def ownership_checklist() -> list[DiagnosticFinding]:
    return [
        DiagnosticFinding(code="OWNERSHIP_RECEIPT", severity="info",
                          title="Proof of purchase",
                          description="Original receipt or retailer record showing the serial number.",
                          action="Keep private proof in your possession; never upload it to untrusted services."),
        DiagnosticFinding(code="OWNERSHIP_ACCOUNT", severity="info",
                          title="Associated account access",
                          description="Prior Google or manufacturer account information.",
                          action="Use Google's official account recovery flow."),
        DiagnosticFinding(code="OWNERSHIP_ID", severity="info",
                          title="Identity verification",
                          description="Identity may be required by an authorized service center.",
                          action="Contact an official manufacturer or carrier service center."),
    ]

def manufacturer_guidance(manufacturer: str | None) -> list[dict[str, str]]:
    base = [
        {"provider": "Google", "guidance": "https://accounts.google.com/signin/recovery",
         "note": "Use official account recovery only."},
        {"provider": "Samsung", "guidance": "https://account.samsung.com",
         "note": "Samsung account recovery and authorized service options."},
    ]
    if manufacturer:
        base.append({"provider": manufacturer, "guidance": "Official manufacturer support",
                     "note": "Verify support links on the manufacturer's official domain."})
    return base
