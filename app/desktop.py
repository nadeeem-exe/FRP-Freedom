from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QApplication, QWidget, QMainWindow, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QStackedWidget, QFrame, QTableWidget, QTableWidgetItem,
    QHeaderView, QTextEdit, QCheckBox, QScrollArea, QMessageBox, QLineEdit,
)

from app.config import APP_NAME, APP_VERSION
from app.database import db_session
from app.device_service import DeviceService
from app.frp_service import FrpDiagnosticService
from app.recovery_service import ownership_checklist, manufacturer_guidance
from app.report_service import export_report

STYLESHEET = """
QMainWindow, QWidget { background: #09090a; color: #ececec; font-family: "Segoe UI"; }
#Sidebar { background: #111113; border-right: 1px solid #2b0b0e; min-width: 230px; }
#Logo { color: #ff3038; font-size: 20px; font-weight: 800; letter-spacing: 1px; }
#Version { color: #777; font-size: 11px; }
QPushButton { background: #171719; border: 1px solid #343437; border-radius: 6px; padding: 10px 14px; text-align:left; }
QPushButton:hover { border-color: #d61f28; background: #1d1517; }
QPushButton:checked { background: #8f1118; border-color: #ff3038; }
QPushButton#Primary { background: #b61b23; border: none; text-align:center; font-weight:700; }
QPushButton#Primary:hover { background: #d52a33; }
QFrame#Card { background: #121214; border: 1px solid #29292d; border-radius: 10px; }
QFrame#RedCard { background: #171012; border: 1px solid #7e151b; border-radius: 10px; }
QLabel#Title { font-size: 28px; font-weight:800; }
QLabel#Subtitle { color:#9d9da3; font-size:13px; }
QLabel#Metric { color:#ff3038; font-size:30px; font-weight:800; }
QLabel#Section { font-size:16px; font-weight:700; }
QTableWidget { background:#111113; alternate-background-color:#151517; gridline-color:#29292d; border:1px solid #29292d; border-radius:8px; }
QHeaderView::section { background:#1b1b1e; color:#d7d7da; border:none; border-bottom:1px solid #353538; padding:8px; }
QTextEdit, QLineEdit { background:#111113; border:1px solid #343437; border-radius:7px; padding:8px; }
QCheckBox { spacing:8px; }
"""

class Card(QFrame):
    def __init__(self, red: bool = False) -> None:
        super().__init__()
        self.setObjectName("RedCard" if red else "Card")

class BasePage(QWidget):
    def __init__(self, title: str, subtitle: str) -> None:
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(28, 24, 28, 24)
        self.layout.setSpacing(16)
        heading = QLabel(title)
        heading.setObjectName("Title")
        sub = QLabel(subtitle)
        sub.setObjectName("Subtitle")
        self.layout.addWidget(heading)
        self.layout.addWidget(sub)

class WelcomePage(BasePage):
    def __init__(self) -> None:
        super().__init__("FRP Freedom", "Android FRP Recovery & Diagnostics Tool")
        hero = Card(red=True)
        hero_layout = QVBoxLayout(hero)
        hero_layout.setContentsMargins(30, 30, 30, 30)
        status = QLabel("AUTHORIZED DIAGNOSTICS PLATFORM")
        status.setStyleSheet("color:#ff3038;font-weight:800;letter-spacing:2px")
        heading = QLabel("Diagnose safely. Recover officially.")
        heading.setStyleSheet("font-size:24px;font-weight:800")
        text = QLabel("Read-only ADB and Fastboot discovery, ownership guidance, and exportable professional reports.")
        text.setWordWrap(True)
        hero_layout.addWidget(status)
        hero_layout.addWidget(heading)
        hero_layout.addWidget(text)
        self.layout.addWidget(hero)
        warning = QLabel("Warning: Only manage devices you own or are explicitly authorized to service.")
        warning.setStyleSheet("color:#ffb3b6;background:#211315;padding:12px;border-radius:6px")
        warning.setWordWrap(True)
        self.layout.addWidget(warning)
        self.layout.addStretch()

class DashboardPage(BasePage):
    def __init__(self, app_window: "MainWindow") -> None:
        super().__init__("Professional Dashboard", "Live device monitoring and operation overview")
        self.app_window = app_window
        metrics = QHBoxLayout()
        self.device_metric = self._metric("0", "CONNECTED DEVICES")
        self.status_metric = self._metric("STANDBY", "SYSTEM STATUS")
        self.report_metric = self._metric("0", "REPORTS")
        for widget in (self.device_metric, self.status_metric, self.report_metric):
            metrics.addWidget(widget)
        holder = QWidget()
        holder.setLayout(metrics)
        self.layout.addWidget(holder)
        self.layout.addWidget(self._recent_activity())
        self.layout.addStretch()

    def _metric(self, value: str, label: str) -> Card:
        card = Card()
        layout = QVBoxLayout(card)
        value_label = QLabel(value)
        value_label.setObjectName("Metric")
        layout.addWidget(value_label)
        layout.addWidget(QLabel(label))
        return card

    def _recent_activity(self) -> Card:
        card = Card()
        layout = QVBoxLayout(card)
        layout.addWidget(QLabel("Recent Activity"))
        self.activity = QTextEdit()
        self.activity.setReadOnly(True)
        self.activity.setMaximumHeight(180)
        layout.addWidget(self.activity)
        return card

    def refresh(self) -> None:
        try:
            with db_session() as connection:
                reports = connection.execute("SELECT COUNT(*) AS c FROM reports").fetchone()["c"]
                activity = connection.execute(
                    "SELECT operation,status,created_at FROM operation_history ORDER BY id DESC LIMIT 8"
                ).fetchall()
            self.report_metric.findChild(QLabel, "Metric").setText(str(reports))
            self.status_metric.findChild(QLabel, "Metric").setText("ONLINE")
            self.activity.setPlainText("\n".join(
                f"{row['created_at']}  {row['operation']}  [{row['status']}]" for row in activity
            ) or "No recorded operations.")
        except Exception:
            self.status_metric.findChild(QLabel, "Metric").setText("LOCAL")

class DeviceDetectionPage(BasePage):
    def __init__(self, app_window: "MainWindow") -> None:
        super().__init__("Device Detection", "USB, ADB, and Fastboot connection diagnostics")
        self.app_window = app_window
        toolbar = QHBoxLayout()
        self.scan_button = QPushButton("SCAN DEVICES")
        self.scan_button.setObjectName("Primary")
        self.scan_button.clicked.connect(self.scan)
        toolbar.addWidget(self.scan_button)
        toolbar.addStretch()
        holder = QWidget()
        holder.setLayout(toolbar)
        self.layout.addWidget(holder)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Serial", "Mode", "Manufacturer", "Model", "Status"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.layout.addWidget(self.table)

    def scan(self) -> None:
        devices = self.app_window.service.detect_devices()
        self.table.setRowCount(len(devices))
        for row, device in enumerate(devices):
            values = [device.serial, device.mode, device.manufacturer or "-", device.model or "-", "Connected"]
            for column, value in enumerate(values):
                self.table.setItem(row, column, QTableWidgetItem(value))
        self.app_window.devices = devices
        self.app_window.dashboard.device_metric.findChild(QLabel, "Metric").setText(str(len(devices)))
        self.app_window.log_message(f"Device scan completed: {len(devices)} device(s)")

class DeviceInfoPage(BasePage):
    def __init__(self, app_window: "MainWindow") -> None:
        super().__init__("Device Information", "Authorized read-only Android properties")
        self.app_window = app_window
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.layout.addWidget(self.output)
        refresh = QPushButton("REFRESH DEVICE PROPERTIES")
        refresh.setObjectName("Primary")
        refresh.clicked.connect(self.refresh)
        self.layout.addWidget(refresh)

    def refresh(self) -> None:
        devices = self.app_window.devices or self.app_window.service.detect_devices()
        self.app_window.devices = devices
        if not devices:
            self.output.setPlainText("No authorized ADB or Fastboot device detected.")
            return
        lines = []
        for device in devices:
            lines.extend([
                f"Serial: {device.serial}",
                f"Connection mode: {device.mode}",
                f"Manufacturer: {device.manufacturer or 'Not accessible'}",
                f"Model: {device.model or 'Not accessible'}",
                f"Android version: {device.android_version or 'Not accessible'}",
                f"Build number: {device.build_number or 'Not accessible'}",
                f"Security patch: {device.security_patch or 'Not accessible'}",
                f"USB debugging: {device.usb_debugging or 'Unknown'}",
                f"Bootloader status: {device.bootloader_status or 'Not accessible'}",
                "-" * 50,
            ])
        self.output.setPlainText("\n".join(lines))

class FrpDiagnosticsPage(BasePage):
    def __init__(self, app_window: "MainWindow") -> None:
        super().__init__("FRP Diagnostics", "Read-only protection-state assessment")
        self.app_window = app_window
        card = Card(red=True)
        layout = QVBoxLayout(card)
        self.authorization = QCheckBox("I confirm that I own this device or am authorized to manage it.")
        layout.addWidget(self.authorization)
        layout.addWidget(QLabel("FRP protection status is only reported when the connected mode provides supported metadata."))
        self.layout.addWidget(card)
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.layout.addWidget(self.output)
        run = QPushButton("RUN SAFE DIAGNOSTIC")
        run.setObjectName("Primary")
        run.clicked.connect(self.run_diagnostic)
        self.layout.addWidget(run)

    def run_diagnostic(self) -> None:
        authorized = self.authorization.isChecked()
        devices = self.app_window.devices or self.app_window.service.detect_devices()
        if not devices:
            QMessageBox.warning(self, "No Device", "Connect a device and run detection first.")
            return
        blocks = []
        for device in devices:
            report = FrpDiagnosticService().diagnose(device, authorized)
            blocks.append(f"[{device.serial}] {report.summary}")
            for finding in report.findings:
                blocks.append(f"{finding.severity.upper()} • {finding.title}\n{finding.description}\nAction: {finding.action}")
            if authorized:
                try:
                    path = export_report(report)
                    blocks.append(f"Report exported: {path}")
                except Exception as exc:
                    blocks.append(f"Report export failed: {exc}")
            blocks.append("-" * 50)
        self.output.setPlainText("\n\n".join(blocks))

class RecoveryAssistantPage(BasePage):
    def __init__(self, app_window: "MainWindow") -> None:
        super().__init__("Recovery Assistant", "Official account and ownership recovery guidance")
        self.app_window = app_window
        checklist = Card()
        layout = QVBoxLayout(checklist)
        layout.addWidget(QLabel("Ownership Verification Checklist"))
        for item in ownership_checklist():
            layout.addWidget(QLabel(f"<b>{item.title}</b><br>{item.description}<br><i>{item.action}</i>"))
        self.layout.addWidget(checklist)
        manufacturer = QLineEdit()
        manufacturer.setPlaceholderText("Manufacturer (for example: Samsung)")
        self.layout.addWidget(manufacturer)
        output = QTextEdit()
        output.setReadOnly(True)
        self.layout.addWidget(output)
        search = QPushButton("SHOW OFFICIAL RECOVERY GUIDANCE")
        search.setObjectName("Primary")
        search.clicked.connect(lambda: output.setPlainText("\n\n".join(
            f"{item['provider']}\n{item['guidance']}\n{item['note']}"
            for item in manufacturer_guidance(manufacturer.text().strip() or None)
        )))
        self.layout.addWidget(search)

class LogsPage(BasePage):
    def __init__(self, app_window: "MainWindow") -> None:
        super().__init__("Diagnostic Logs", "Local application and operation history")
        self.app_window = app_window
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.layout.addWidget(self.output)
        refresh = QPushButton("REFRESH LOGS")
        refresh.setObjectName("Primary")
        refresh.clicked.connect(self.refresh)
        self.layout.addWidget(refresh)

    def refresh(self) -> None:
        with db_session() as connection:
            rows = connection.execute(
                "SELECT operation,device_serial,status,details,created_at FROM operation_history ORDER BY id DESC LIMIT 200"
            ).fetchall()
        self.output.setPlainText("\n".join(
            f"{row['created_at']} | {row['operation']} | {row['status']} | {row['device_serial'] or '-'}"
            for row in rows
        ) or "No operation history.")

class SettingsPage(BasePage):
    def __init__(self, app_window: "MainWindow") -> None:
        super().__init__("Settings", "Local privacy and diagnostic configuration")
        self.app_window = app_window
        card = Card()
        layout = QVBoxLayout(card)
        layout.addWidget(QCheckBox("Store only sanitized device metadata locally"))
        layout.addWidget(QCheckBox("Mask serial numbers in exported reports"))
        layout.addWidget(QCheckBox("Require authorization confirmation for every diagnostic"))
        layout.addWidget(QLabel("Platform tools are discovered from the system PATH."))
        self.layout.addWidget(card)
        self.layout.addStretch()

class AboutPage(BasePage):
    def __init__(self) -> None:
        super().__init__("About FRP Freedom", f"Version {APP_VERSION}")
        card = Card(red=True)
        layout = QVBoxLayout(card)
        layout.addWidget(QLabel("FRP Freedom – Android FRP Recovery & Diagnostics Tool"))
        layout.addWidget(QLabel("Purpose: authorized Android device diagnostics and official recovery assistance"))
        layout.addWidget(QLabel("Security: read-only discovery, no credential collection, no bypass automation"))
        layout.addWidget(QLabel("Google, Android, Samsung, and manufacturer names belong to their respective owners."))
        self.layout.addWidget(card)
        self.layout.addStretch()

class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} – {APP_VERSION}")
        self.resize(1280, 780)
        self.setStyleSheet(STYLESHEET)
        self.service = DeviceService()
        self.devices = []
        root = QWidget()
        self.setCentralWidget(root)
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(18, 20, 18, 20)
        sidebar_layout.setSpacing(6)
        logo = QLabel("FRP FREEDOM")
        logo.setObjectName("Logo")
        version = QLabel(f"ENTERPRISE TOOL • v{APP_VERSION}")
        version.setObjectName("Version")
        sidebar_layout.addWidget(logo)
        sidebar_layout.addWidget(version)
        sidebar_layout.addSpacing(20)

        self.stack = QStackedWidget()
        pages = [
            ("WELCOME", WelcomePage()),
            ("DASHBOARD", None),
            ("DEVICE DETECTION", None),
            ("DEVICE INFORMATION", None),
            ("FRP DIAGNOSTICS", None),
            ("RECOVERY ASSISTANT", None),
            ("DIAGNOSTIC LOGS", None),
            ("SETTINGS", None),
            ("ABOUT", AboutPage()),
        ]
        self.dashboard = DashboardPage(self)
        pages[1] = ("DASHBOARD", self.dashboard)
        pages[2] = ("DEVICE DETECTION", DeviceDetectionPage(self))
        pages[3] = ("DEVICE INFORMATION", DeviceInfoPage(self))
        pages[4] = ("FRP DIAGNOSTICS", FrpDiagnosticsPage(self))
        pages[5] = ("RECOVERY ASSISTANT", RecoveryAssistantPage(self))
        pages[6] = ("DIAGNOSTIC LOGS", LogsPage(self))
        pages[7] = ("SETTINGS", SettingsPage(self))

        for index, (name, page) in enumerate(pages):
            button = QPushButton(name)
            button.setCheckable(True)
            button.clicked.connect(lambda checked=False, i=index: self.stack.setCurrentIndex(i))
            sidebar_layout.addWidget(button)
            self.stack.addWidget(page)
            if index == 0:
                button.setChecked(True)
        sidebar_layout.addStretch()
        layout.addWidget(sidebar)
        layout.addWidget(self.stack, 1)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.dashboard.refresh)
        self.timer.start(5000)

    def log_message(self, message: str) -> None:
        with db_session() as connection:
            connection.execute(
                "INSERT INTO operation_history(operation,device_serial,status,details,created_at) VALUES(?,?,?,?,?)",
                ("Desktop diagnostic", None, "success", message, datetime.utcnow().isoformat()),
            )

def run_desktop() -> int:
    app = QApplication.instance() or QApplication([])
    window = MainWindow()
    window.show()
    return app.exec()
