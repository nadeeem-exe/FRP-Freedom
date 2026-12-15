# System Workflow

```mermaid
flowchart TD
    A[Launch FRP Freedom] --> B[Check Platform Tools]
    B --> C[Scan ADB and Fastboot]
    C --> D{Device detected?}
    D -- No --> E[Show connection diagnostics]
    D -- Yes --> F[Read authorized device properties]
    F --> G[Ownership authorization confirmation]
    G -- Not confirmed --> H[Block recovery workflow]
    G -- Confirmed --> I[Run supported read-only FRP diagnostics]
    I --> J[Generate findings and official guidance]
    J --> K[Export local JSON report]
    K --> L[Record sanitized operation history]
```

The workflow does not issue account credentials, bypass signals, unlock commands, erase commands, or flash commands.
