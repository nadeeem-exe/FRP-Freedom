# Project Folder Structure

```text
frp-freedom/
├── app/
│   ├── __init__.py
│   ├── __main__.py
│   ├── main.py              # FastAPI application
│   ├── desktop.py           # PySide6 interface
│   ├── config.py            # Local paths
│   ├── database.py          # SQLite schema and sessions
│   ├── logging_setup.py
│   ├── models.py            # Pydantic API and domain models
│   ├── device_service.py    # Read-only ADB/Fastboot integration
│   ├── frp_service.py       # Supported diagnostic assessment
│   ├── recovery_service.py  # Ownership and official guidance
│   └── report_service.py    # JSON report export
├── docs/
├── tests/
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── run_api.py
└── README.md
```
