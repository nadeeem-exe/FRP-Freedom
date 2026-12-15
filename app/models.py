from pydantic import BaseModel, Field

class AuthorizationConfirmation(BaseModel):
    confirmed: bool = Field(description="User attests that they own or are authorized to manage the device")

class DeviceInfo(BaseModel):
    serial: str
    mode: str
    manufacturer: str | None = None
    model: str | None = None
    android_version: str | None = None
    build_number: str | None = None
    security_patch: str | None = None
    usb_debugging: str | None = None
    bootloader_status: str | None = None

class DiagnosticFinding(BaseModel):
    code: str
    severity: str
    title: str
    description: str
    action: str

class DiagnosticReport(BaseModel):
    serial: str
    summary: str
    findings: list[DiagnosticFinding]
    authorization_confirmed: bool
