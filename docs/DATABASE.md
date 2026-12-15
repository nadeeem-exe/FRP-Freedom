# Database Schema

## devices

| Column | Type | Purpose |
|---|---|---|
| id | INTEGER | Primary key |
| serial | TEXT UNIQUE | Device serial |
| mode | TEXT | `adb`, `adb-unauthorized`, `adb-offline`, or `fastboot` |
| manufacturer | TEXT | Manufacturer metadata |
| model | TEXT | Model metadata |
| android_version | TEXT | Android release |
| build_number | TEXT | Build identifier |
| security_patch | TEXT | Security patch level |
| usb_debugging | TEXT | USB debugging state, where observable |
| bootloader_status | TEXT | Verified boot or mode state |
| first_seen | TEXT | UTC first observation |
| last_seen | TEXT | UTC latest observation |

## diagnostic_runs

Stores summary, full JSON findings, authorization state, device serial, and UTC timestamp.

## operation_history

Stores operation name, optional serial, status, details, and UTC timestamp.

## settings

Stores key/value application preferences.

## reports

Stores report title, format, local file path, and UTC timestamp.
