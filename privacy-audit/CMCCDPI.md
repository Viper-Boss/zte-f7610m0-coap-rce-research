# CMCCDPI — Province-Managed Soft Probe (`HguDpi`)

中文版本：[CMCCDPI.zh-CN.md](CMCCDPI.zh-CN.md)

## Artifact identity

| Item | Value | Evidence level |
|---|---|---|
| JAR | `com.chinamobile.smartgateway.cmccdpi.default.jar` | static-confirmed (manifest) |
| Size / MD5 | 1,597,035 B / `8f25bc849246…` (full hash in [EVIDENCE.md](EVIDENCE.md)) | computed |
| Manifest | `Bundle-Name: HguDpi`, `Bundle-Version: 4.0.1.JiaKuan`, `Bundle-Vendor: ChinaMobile` | static-confirmed |
| Province variant | `cmccdpi.Guangdong.jar` (1,603,401 B, md5 `e66a88ee2c56…`) exists in the same firmware | static-confirmed; which variant a given device loads is **unverified** |
| Key libraries | jsoup, httpcore, commons-net, californium (CoAP), bcprov (AES) | static-confirmed (Bundle-ClassPath) |

## Function: telemetry probe, not traffic interception

The bundle self-identifies as `HguDPI` and reports to REST endpoints under the path
family `/rest/cmcc_softprobe/...`:

| Endpoint (static-confirmed, `dpi/o/f.java`, `dpi/o/g.java`) | Purpose |
|---|---|
| `bootmessage` | boot-time report |
| `realtime` | on-demand/real-time report |
| `alarm` | alarm report |
| `periodicmessage` | periodic report |
| `checkaddress` | address check |

### Per-province server table (static-confirmed, `dpi/o/e.java`)

A hard-coded array maps province codes to three servers (primary + two backups).
The Zhejiang row:

```
ZHJ → 112.13.167.152:19081 (primary), 111.63.81.175:8080, 117.128.5.225:8080
```

These addresses are constants embedded in the distributed firmware (operator
infrastructure), not credentials.

## DNS monitoring subsystem

**Static-confirmed** (`dpi/i/d.java`, `dpi/i/r.java`, `dpi/i/q.java`, `dpi/i/b.java`,
`dpi/d/c/c.java`, `dpi/d/c/e.java`) — DNS processing is gated by **three independent
layers**, so the capability must not be described as an always-on full capture:

1. **Master switch** `r.b` (`setDnsMonitor`), default **false** in `r.java`.
2. **Platform-pushed `serviceConfig[]`** (`dpi/d/c/e.java`): for each `serviceAddress`,
   DNS monitoring is enabled only if that entry's `dnsInfoEnable == "TRUE"`. Entries
   without any enabled flag are stored as `null`. `serviceNumber == 0` clears all state.
3. **Time-bounded mirror task** (`MirrorConfig` in `dpi/d/c/c.java`, implemented in
   `dpi/i/b.java`): a platform `taskID` requests a mirror rule scoped to a given
   `domain` / `srcMac` / `destIP` / `destPort`, with `maxTime` clamped to 15–120 s.
   The rule is auto-cancelled on expiry; duplicate task IDs are ignored. The low-level
   call is `mirror.a(domain, "0", "ALL", "TCP", srcMac, destIP, port)` — note the
   protocol argument is `TCP` at this layer; the DNS parser itself reacts to packets
   whose source **or** destination port is 53 (`i/r.java`).

When all gates are open, a DNS parser extracts `isQuery`, message ID, **`qname`
(queried domain name)** and resolver IP; results are kept in an in-memory map keyed
by domain, **capped at 50 entries** ("there is more than 50 domains, ignore this one").
Per-domain metrics include query/response timestamps, `dnsResponseDelay`,
`dnsParseModel: IPV4` → `dnsWarningInfo` (`dpi/d/c/e.java` requires
`dnsInfoEnable=="TRUE"`; thresholds arrive from platform config).

**Runtime state on the audited device (2026-11-28)**: bundle 14 is OSGi `ACTIVE`,
but the platform-pushed switch values live only in Java heap memory and are **not
readable via read-only device access**; `bundle14/data/` contains only an empty
`blacklist`. Therefore **whether DNS collection actually ran remains unverified**.
No IPv4 capture socket is held by the Java process itself (IPv4 raw sockets belong to
`cspd`), so socket inspection alone cannot prove or disprove capture — the native
mirror service is invoked through OSGi service calls.

**What this does NOT prove**: that a user's full browsing history is uploaded. The
report field `serviceBasicInfo[].dnsInfo` is populated per a platform-configured
service address (`r.a(domain)`) and only when that service's flag is set; whether
arbitrary cached domains leave the device depends on platform-pushed configuration
and report trimming logic — **unverified**.

```mermaid
flowchart LR
    A["LAN / WAN DNS traffic<br/>UDP port 53"] -->|"native mirror rule<br/>(ALL UDP:53)"| B["packet capture"]
    B --> C["DNS parser (dpi/i/r.java)<br/>qname · msgID · resolver · direction"]
    C --> D["in-memory map<br/>keyed by domain, max 50"]
    D --> E["per-domain latency<br/>dnsResponseDelay"]
    E --> F{"platform config<br/>dnsInfoEnable /<br/>dnsWarning*"}
    F -->|per configured service| G["serviceBasicInfo[].dnsInfo<br/>→ periodic / alarm report"]
    F -->|threshold exceeded| H["dnsWarningInfo → alarm"]
    G & H --> I["province soft-probe server<br/>(HTTPS/HTTP REST, AES-wrapped)"]
    style A fill:#f6f8fa,stroke:#8c959f
    style I fill:#fff3cd,stroke:#b58900
```

## Terminal / device inventory collection

**Static-confirmed** JSON fields (from `put(...)` call sites across `dpi/o/`, `dpi/e/`, `dpi/i/`):

- Device: `manufacturer`, `model`, `hardwareVersion`, `firmwareVersion`, `CPU`, `RAM`,
  `flashSize`, `upTime`, `ponInfo`, `pppoeInfo`, `dpiVersionInfo`
- LAN terminals: `Mac`, `IP`, `deviceName`, `deviceType`, `connectType` (WIFI/ETH),
  `WLANRadioType`, `WLANRadioPower`, `SSIDname`, link rates (`averTxRate`, `maxRxRate`, …)
- WAN quality: `upStaticstics`, `downStaticstics`, `tcpConnectTimes`, `tcpConnectSuccessTimes`,
  `successRate`, `PPPOEStatus`, `DNSServers`
- WLAN neighbor APs (2.4G/5G site-survey data, `dpi/e/k.java`) — switch
  `WLANNeighborEnable` **defaults to false**

```mermaid
flowchart LR
    subgraph SOURCES["OSGi service queries (read-only)"]
        S1["DeviceInfoQueryService"]
        S2["LANHostsInfoQueryService"]
        S3["WAN/PPP metrics"]
        S4["WLAN driver (neighbor scan)"]
    end
    subgraph BUILD["JSON report builders"]
        B1["deviceBasicInfo"]
        B2["subDeviceInfo[]<br/>Mac · IP · deviceName ·<br/>connectType · rates"]
        B3["serviceBasicInfo[]<br/>tcp/http/dns per service"]
    end
    S1 --> B1
    S2 --> B2
    S3 --> B3
    S4 -->|only if WLANNeighborEnable| B1
    B1 & B2 & B3 --> R["bootmessage / realtime /<br/>periodicmessage / alarm"]
    R --> DPI["province DPI server table<br/>(AES key negotiation first)"]
    style SOURCES fill:#f6f8fa,stroke:#8c959f
    style DPI fill:#fff3cd,stroke:#b58900
```

## Active measurement (dial-testing) tasks

Task IDs route to test types (`dpi/g/c.java`): ping, traceroute, FTP, HTTP upload
(task 26 `httpUploadTestInfo`), HTTP/OSGi download (task 27), web, video download.
The `url` fields in these reports are **test targets assigned by the platform**,
not user browsing records.

## Packet parsing boundary

`dpi/networkparser/` parses **raw IPv4/TCP/UDP headers only** (IHL, protocol at
offset 9, source IP at offset 12, destination IP at offset 16). No payload content
parsing, no application-signature library, no URL classification was found —
static-confirmed by absence across the decompiled tree.

## Self-protection and lifecycle

- Startup gating (Activator): requires API-right service + network + system time
  (>2017-08-01); **stops itself after ~6 minutes** if the environment never becomes ready.
- CPU protection: 30 s monitor; above a configurable limit (default ~60%) it removes
  monitor rules in stages (TCP/UDP → QOS/HTTP → all), and disables monitoring after
  20 consecutive over-limit checks.
- Empty server address ⇒ refuses to start.

## Encryption of reports

`dpi/secretKeyNegotiation/` contains AES-CBC/ECB implementations and a key-negotiation
state machine — reports are encrypted after key agreement with the platform.
Exact negotiation protocol: **not fully reconstructed**.

## Platform-side switches (no user-facing switch found)

`dpi/d/c/a.java` parses server-pushed JSON:

```
deviceStatusEnable (default true) · wanTrafficDataEnable (default true)
wanDetailsDataEnable (default false) · subDeviceInfoEnable (default true)
potsInfoEnable · ponInfoEnable · WLANNeighborEnable (default false)
autoWLANNeighborEnable · pppoeInfoEnable
```

`dpi/d/c/e.java`: per-service `tcpConnectInfoEnable / httpConnectInfoEnable / dnsInfoEnable`.

**A user-facing privacy control for CMCCDPI: not found** in the web UI tables or DB
schema examined. Collection scope is controlled by the operator's platform.
