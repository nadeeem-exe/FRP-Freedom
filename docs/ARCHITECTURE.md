# Technical Architecture

## Runtime components

- **Desktop presentation:** PySide6 event loop and custom dark/red UI.
- **Application services:** Python modules for detection, diagnostics, recovery guidance, reporting, and logging.
- **Local persistence:** SQLite in `%USERPROFILE%\\.frp_freedom\\data\\frp_freedom.db`.
- **Optional API:** FastAPI on loopback `127.0.0.1:8765`.
- **Android communication:** ADB and Fastboot subprocesses with fixed arguments and 8-second timeouts.

## Detection flow

1. Resolve `adb` and `fastboot` through the system PATH.
2. Run `adb devices -l`.
3. For `device` state, run read-only `adb getprop` properties.
4. Run `fastboot devices`.
5. Normalize serial and connection mode.
6. Persist selected metadata and update last-seen timestamps.

## Security controls

- Fixed allow-list of read-only Android properties and commands.
- Input validation for Fastboot variable names.
- Subprocess timeout and executable-not-found handling.
- Loopback-only API binding.
- Authorization confirmation represented by an explicit Pydantic boolean.
- Destructive command implementation is intentionally absent.
- Reports and logs remain in the local user profile.

## Failure behavior

- Missing Platform Tools: service returns availability errors and the GUI remains usable.
- Unauthorized ADB state: device is listed with its state, but properties are not requested.
- Unsupported FRP metadata: a diagnostic finding explains that protection status cannot be verified.
- Export failure: displayed explicitly to the user and logged in the operation history.
