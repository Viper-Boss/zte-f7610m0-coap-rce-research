# Privacy & Telemetry Audit — China Mobile OSGi Service Layer

Part of the [F7610M0 CoAP research repository](../README.md).
**Static analysis of firmware V2.3.0P1T10 (Java/OSGi stack) + read-only runtime observations on the researcher's own device.**

[简体中文](README.zh-CN.md)

## Scope and method

- **Decompilation**: CFR 0.152 on portable JRE 17, applied to OSGi bundle JARs extracted from the firmware image (`osgi_img2/bundle/`).
- **Native binaries**: ARM32 disassembly (Capstone) of `/bin/osgid`.
- **Runtime evidence**: read-only queries (`ps`, `netstat`, config table reads, log reads) on the researcher's own authorized device.
- **No firmware, proprietary binaries, decompiled source trees, credentials, or device identifiers are distributed here.** See [EVIDENCE.md](EVIDENCE.md) for the hashing/verification method.

## Evidence classification used throughout

| Label | Meaning |
|---|---|
| **Static-confirmed** | present in decompiled code (class, method, string, call graph) |
| **Runtime-confirmed** | observed on the live device (process, socket, log line) |
| **Inference** | follows from code structure; not directly observed |
| **Unverified** | unknown; requires further work |

> **Important caveat**: the presence of data-collection *code* does not prove that user
> data *leaves the device*. Where upload behavior depends on runtime configuration or
> network reachability, this is stated explicitly.

## Key findings (headline)

1. **CMCCDPI is a province-managed "soft probe"** (`HguDpi` 4.0.1, vendor ChinaMobile).
   Static-confirmed: REST reporting endpoints (`cmcc_softprobe` family) to per-province
   server tables baked into the JAR; device inventory (MAC/IP/model), WAN traffic
   statistics, LAN terminal lists, active measurement tasks (ping/traceroute/HTTP
   up-down), and a **DNS monitoring subsystem** that installs a mirror rule on UDP port 53
   and parses query names (`qname`) with per-domain latency tracking.
2. **DNS collection code ≠ full browsing history upload.** The parser caches up to 50
   domains; which domains actually get reported depends on platform-pushed per-service
   configuration. Actual upload behavior: **unverified**.
3. **sharedata.provider** (cmiot, Jiangsu variant) contains the heaviest collection
   code (jpcap-based packet capture, `DNSParser`, DHCP-fingerprint fields) but ships
   with `POSTONOFF = "off"` and an empty upload URL. Whether a Zhejiang device loads
   this bundle: **unverified**.
4. **AndLink** provides the local smart-home command plane (HTTP/CoAP) and registers
   the device with the China Mobile AndLink cloud (`open.home.komect.com`); log upload
   to a provincial server is **command-triggered**, not periodic.
5. **AppCore** is the plugin host; its plugin-version report includes the **gateway MAC**.
6. **WuyouGateway** executes remote device-management commands (speed limits, scheduled
   reboot, reset) from the companion app; it has **no independent upload path**.
7. **TR-069 and GPON OMCI are independent management channels.** Disabling TR-069 does
   not close the OMCI OLT-side management path.
8. **No user-facing privacy switch was found for any telemetry component.** The only
   control plane is platform-side, server-pushed configuration.
9. **OSGi supervision**: `osgid` watchdogs the Java runtime; heartbeat loss (6 consecutive
   failures) triggers kill-and-restart (`reason code 4`), decoded from ARM32 disassembly.
10. During the observation window the device had **no WAN route**, so no outbound
    telemetry flow was *observed*. This is a statement about the observation window and
    network position only — **not** a claim that the firmware cannot report data in a
    routed configuration.

## Document map

| Document | Content |
|---|---|
| [CMCCDPI.md](CMCCDPI.md) | Soft-probe architecture, DNS mirror mechanism, terminal inventory, reporting endpoints |
| [SHAREDATA.md](SHAREDATA.md) | cmiot data-sharing bundle: DNS capture + DHCP fingerprint, default-off switch |
| [ANDLINK.md](ANDLINK.md) | Smart-home command plane, cloud registration, command-triggered log upload |
| [APPCORE.md](APPCORE.md) | Plugin host, plugin distribution, gateway-MAC version report |
| [MQTT.md](MQTT.md) | Native `mqttd`: signaling client, dynamic broker lookup |
| [WUYOUGATEWAY.md](WUYOUGATEWAY.md) | Remote device-management command executor |
| [TR069_OMCI.md](TR069_OMCI.md) | TR-069 config audit vs. OMCI independence |
| [DATA_FLOW.md](DATA_FLOW.md) | End-to-end data-flow diagrams (DNS, terminal info, platform reporting) |
| [PRIVACY_CONTROLS.md](PRIVACY_CONTROLS.md) | Control capabilities, comparison matrix, compliant options |
| [EVIDENCE.md](EVIDENCE.md) | Artifact hashes, class names, redacted code excerpts |
| [LIMITATIONS.md](LIMITATIONS.md) | Method limits, unverified items, province variants |
| [FINAL_REVIEW.md](FINAL_REVIEW.md) | Final evidence review: OSGi lifecycle states, 3-layer DNS gating, dependency reconciliation, claim corrections |
| [REMEDIATION_RESULT.md](REMEDIATION_RESULT.md) | Remediation result: read-only per-component outcome, supported-switch search, classification (closed / reduced / not closed / n/a), redacted |

## Firmware component map (static, V2.3.0P1T10)

```mermaid
flowchart TB
    subgraph KERNEL["Linux 4.1.25 (aarch64)"]
        PON["PON MAC / OMCI<br/>(OLT management channel)"]
    end
    subgraph NATIVE["Native daemons (ARM)"]
        CSPD["cspd<br/>config + service supervision"]
        TR069["tr069d<br/>TR-069 client"]
        OSGID["osgid<br/>OSGi supervisor + Java watchdog"]
        MQTTD["mqttd<br/>MQTT signaling client"]
    end
    subgraph JAVA["Java / Apache Felix (osgid child)"]
        ANDLINK["AndLink bundle<br/>local HTTP/CoAP + cloud client"]
        CMCCDPI["CMCCDPI bundle (HguDpi)<br/>province soft probe"]
        APPCORE["AppCore bundle<br/>plugin host"]
        WUYOU["WuyouGateway bundle<br/>remote mgmt commands"]
        SHARE["sharedata bundle<br/>(province variant, default off)"]
    end
    subgraph EXT["External endpoints (static strings)"]
        ACS["ACS / RMS<br/>(TR-069)"]
        DPI["Province DPI servers<br/>(cmcc_softprobe REST)"]
        KOMEC["komect.com / provincial<br/>AndLink infra"]
        MGW["MQTT broker<br/>(address via device auth framework)"]
    end
    PON --> CSPD
    CSPD --> TR069 & OSGID
    OSGID --> JAVA
    TR069 --> ACS
    CMCCDPI --> DPI
    ANDLINK --> KOMEC
    APPCORE --> KOMEC
    MQTTD --> MGW
    WUYOU --> APPCORE
    ANDLINK -->|CoAP 5683| CMCCDPI
```

## Ethics and legal statement

- All runtime observations were made on the **researcher's own device**, in read-only
  fashion, with no exploitation performed during the privacy audit.
- This repository presents **static code facts and clearly-labeled inferences**. It does
  **not** allege legal violations by any vendor; see the compliance discussion in
  [PRIVACY_CONTROLS.md](PRIVACY_CONTROLS.md).
- Reporting endpoint addresses quoted here are **constants embedded in the distributed
  firmware** (operator infrastructure), not credentials or private data.
