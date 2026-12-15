import json
from datetime import datetime, timezone
from pathlib import Path

from app.config import REPORT_DIR
from app.database import db_session
from app.models import DiagnosticReport

def export_report(report: DiagnosticReport) -> str:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = REPORT_DIR / f"frp_report_{report.serial}_{timestamp}.json"
    payload = report.model_dump()
    payload["generated_at"] = timestamp
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    with db_session() as connection:
        connection.execute(
            "INSERT INTO reports(title,format,file_path,created_at) VALUES(?,?,?,?)",
            ("FRP Diagnostic Report", "json", str(path), datetime.now(timezone.utc).isoformat()),
        )
    return str(path)
