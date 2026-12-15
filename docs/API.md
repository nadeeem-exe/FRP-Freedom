# API Documentation

Loopback-only API: `http://127.0.0.1:8765`.

## GET /api/v1/health

Returns service health.

## GET /api/v1/devices

Runs read-only ADB and Fastboot detection and stores observed metadata.

## POST /api/v1/devices/{serial}/diagnose

Body:

```json
{"confirmed": true}
```

Returns a `DiagnosticReport`. A false confirmation blocks the recovery workflow and produces authorization findings.

## GET /api/v1/recovery/checklist

Returns ownership verification checklist items.

## GET /api/v1/recovery/guidance?manufacturer=Samsung

Returns official-account and manufacturer guidance references.

## POST /api/v1/reports/export

Exports the supplied diagnostic report as local JSON and returns the file path.
