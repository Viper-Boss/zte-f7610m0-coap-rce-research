# TR-069 vs OMCI — Two Independent Carrier Management Channels

中文版本：[TR069_OMCI.zh-CN.md](TR069_OMCI.zh-CN.md)

## Summary

Runtime audit (read-only, researcher's own device) found that the TR-069 data plane had
been disabled in three independent layers, **while the GPON OMCI channel remained
active**. These are separate management planes with separate consequences.

## TR-069 state (runtime-confirmed, 2026-11-28)

| Layer | Original value | Audited value |
|---|---|---|
| `MgtServer` ACS URL | carrier ACS host:port | `127.0.0.1:9` (black-hole) |
| `Tr069Enable` | 1 | **0** |
| `PeriodicInformEnable` | 1 | **0** |
| `ConnectionRequestURL` | `…:58000/<token>` | empty string |
| TR-069 WAN connection (VID 4034) | provisioned | `Enable=0`, never acquired IP |

- Process `tr069d` still runs (runtime-confirmed) but has no WAN IP, no default route,
  and zero external connections — functionally inert.
- These changes **survived reboot** (persistent in the user config partition).
- ACS credentials remain in the DB (deliberately kept; removing them would hinder any
  future re-provisioning).

## OMCI is a separate channel (runtime-confirmed activity)

The GPON link and `gpon_omci` traffic were **active** during the audit. OMCI is the
ITU-T G.988 management channel the OLT uses over the PON itself — it does not depend on
TR-069, has **no user-facing switch**, and can be used to push configuration or perform
a factory reset.

**Consequence**: disabling TR-069 does not sever carrier management. The remaining
carrier-management capability over OMCI is a property of the GPON standard and the
operator's network, not of this firmware.

## Firmware schema note

The audited (2022-11-29 build) `MgtServer` table lacks two fields present in a 2023
original-config export (`retryMinWaitInterval`, `RetryIntervalMultiplier`) — build
schema difference, **not** a user modification (static + export comparison).

## Remote-management architecture

```mermaid
flowchart TB
    subgraph CARRIER["Carrier domain"]
        OLT["OLT (CO equipment)"]
        RMS["ACS / RMS platform"]
    end
    subgraph DEVICE["Gateway"]
        GPON["GPON MAC"]
        OMCI["OMCI protocol handler<br/>(no user switch)"]
        TRD["tr069d<br/>(TR-069 client)"]
        CFG["Config DB (sendcmd)"]
    end
    OLT -->|OMCI over PON| GPON
    GPON --> OMCI
    OMCI --> CFG
    RMS -.->|TR-069 (disabled in audit)| TRD
    TRD --> CFG
    style OMCI fill:#fff3cd,stroke:#b58900
    style TRD fill:#d1e7dd,stroke:#198754
```

## Assessment

- TR-069 disabled state: **persistent and effective** for the HTTP/SOAP data plane.
- Carrier management overall: **still possible via OMCI** — users should understand
  this when evaluating remote-management exposure. No vendor-supported OMCI disable
  option exists; the only physical lever is the fiber/registration state itself.
