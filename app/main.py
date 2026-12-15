from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.database import initialize_database, db_session
from app.device_service import DeviceService
from app.frp_service import FrpDiagnosticService
from app.models import AuthorizationConfirmation, DeviceInfo, DiagnosticReport
from app.recovery_service import ownership_checklist, manufacturer_guidance
from app.report_service import export_report

initialize_database()
devices = DeviceService()
diagnostics = FrpDiagnosticService()

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

app = FastAPI(
    title="FRP Freedom API",
    version="1.0.0",
    description="Authorized Android FRP diagnostics and recovery guidance. Read-only operations only.",
    lifespan=lifespan,
)
app.add_middleware(CORSMiddleware, allow_origins=["http://127.0.0.1"], allow_methods=["GET", "POST"], allow_headers=["*"])

@app.get("/api/v1/health")
def health():
    return {"status": "healthy", "service": "FRP Freedom"}

@app.get("/api/v1/devices", response_model=list[DeviceInfo])
def list_devices():
    detected = devices.detect_devices()
    with db_session() as connection:
        for device in detected:
            connection.execute(
                """INSERT INTO devices(serial,mode,manufacturer,model,android_version,build_number,
                security_patch,usb_debugging,bootloader_status,first_seen,last_seen)
                VALUES(?,?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(serial) DO UPDATE SET mode=excluded.mode,
                manufacturer=excluded.manufacturer,model=excluded.model,
                android_version=excluded.android_version,build_number=excluded.build_number,
                security_patch=excluded.security_patch,usb_debugging=excluded.usb_debugging,
                bootloader_status=excluded.bootloader_status,last_seen=excluded.last_seen""",
                (device.serial, device.mode, device.manufacturer, device.model,
                 device.android_version, device.build_number, device.security_patch,
                 device.usb_debugging, device.bootloader_status,
                 __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
                 __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat()),
            )
    return detected

@app.post("/api/v1/devices/{serial}/diagnose", response_model=DiagnosticReport)
def diagnose(serial: str, authorization: AuthorizationConfirmation):
    device = next((d for d in devices.detect_devices() if d.serial == serial), None)
    if device is None:
        raise HTTPException(status_code=404, detail="Device is not currently detected")
    report = diagnostics.diagnose(device, authorization.confirmed)
    import datetime
    with db_session() as connection:
        connection.execute(
            "INSERT INTO diagnostic_runs(device_serial,summary,findings,authorization_confirmed,created_at) VALUES(?,?,?,?,?)",
            (serial, report.summary, report.model_dump_json(), int(report.authorization_confirmed),
             datetime.datetime.now(datetime.timezone.utc).isoformat()),
        )
    return report

@app.get("/api/v1/recovery/checklist")
def recovery_checklist():
    return ownership_checklist()

@app.get("/api/v1/recovery/guidance")
def recovery_guidance(manufacturer: str | None = None):
    return manufacturer_guidance(manufacturer)

@app.post("/api/v1/reports/export")
def export_diagnostic_report(report: DiagnosticReport):
    return {"file": export_report(report)}
