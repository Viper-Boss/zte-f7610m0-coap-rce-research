# DATA FLOW — End-to-End Views

中文版本：[DATA_FLOW.zh-CN.md](DATA_FLOW.zh-CN.md)

All flows below are reconstructed from **static code analysis**; runtime execution of
these flows on the audited device was **not observed** (the device had no WAN route
during the audit window — see [LIMITATIONS.md](LIMITATIONS.md)).

## 1. Platform reporting flow (CMCCDPI)

```mermaid
flowchart TB
    subgraph COLLECT["Collection (static-confirmed code)"]
        D1["device info<br/>(model / firmware / CPU / RAM / PON)"]
        D2["WAN traffic & quality stats"]
        D3["LAN terminal list<br/>MAC · IP · name · type · rates"]
        D4["DNS metrics (UDP53 mirror)<br/>per-domain delay, ≤50 cached"]
        D5["dial-test results<br/>(ping/traceroute/http up-down)"]
    end
    subgraph PIPE["Report pipeline"]
        J["JSON builders<br/>(bootmessage / realtime /<br/>alarm / periodicmessage)"]
        K["AES key negotiation<br/>(secretKeyNegotiation, CBC/ECB)"]
        T["30 s environment monitor<br/>CPU-based rule back-off"]
    end
    COLLECT --> J --> K
    T -.->|gates| J
    K --> S["Province server table<br/>(e.g. ZHJ → 112.13.167.152:19081<br/>+ 2 CDN backups)"]
    S --> P["Province soft-probe platform"]
    style S fill:#fff3cd,stroke:#b58900
    style P fill:#fff3cd,stroke:#b58900
```

## 2. Smart-home / app command flow (user-plane)

```mermaid
flowchart LR
    APP["Companion app"] -->|"M2M registration<br/>(open.home.komect.com)"| CLOUD["AndLink cloud"]
    CLOUD -->|"commands"| AL["AndLink bundle<br/>(HTTP/CoAP dispatcher)"]
    AL --> AC["AppCore dispatcher"]
    AC --> WY["WuyouGateway<br/>(speed limit / reboot / reset)"]
    AC --> PUG["other plugins"]
    AL --> AP["child APs<br/>(coap://…:5683/apdevice/…)"]
    style APP fill:#f6f8fa,stroke:#8c959f
```

## 3. Java watchdog (osgid)

```mermaid
flowchart LR
    W["MonitorJavaPro (osgid)<br/>heartbeat ASEND 0x1219"] -->|"ok"| RUN["java runtime"]
    W -->|"6 consecutive failures"| P4["panic log<br/>reason code 4"]
    W -->|"mem over limit after<br/>drop_caches"| P2["reason code 2"]
    P4 & P2 --> KILL["oom_score_adj=999<br/>kill -9 ×10<br/>restart java"]
    KILL --> RUN
    style KILL fill:#f8d7da,stroke:#dc3545
```

## 4. Privacy-control capability matrix (visual)

```mermaid
flowchart LR
    subgraph COMPONENTS
        C1["CMCCDPI"]
        C2["sharedata"]
        C3["AndLink"]
        C4["AppCore"]
        C5["mqttd"]
    end
    subgraph CONTROLS
        U["user-facing switch"]
        S["platform-side config"]
        N["network position<br/>(no WAN route)"]
    end
    C1 -.->|"not found"| U
    C2 -.->|"not found"| U
    C3 -.->|"not found"| U
    C4 -.->|"not found"| U
    C5 -.->|"not found"| U
    C1 -->|"Enable flags, serviceConfig"| S
    C2 -->|"POSTONOFF (default off)"| S
    C3 -->|"apmsconfig.json"| S
    C1 & C2 & C3 & C5 -->|"during audit: blocked all outbound"| N
    style U fill:#d1e7dd,stroke:#198754
    style N fill:#f8d7da,stroke:#dc3545
```

**Reading**: solid arrows = static-confirmed control relationships; dashed = "not
found" (absence evidence). During the audit, the *only* effective brake on outbound
telemetry was the network position (no WAN route); all in-device switches belong to
the platform.
