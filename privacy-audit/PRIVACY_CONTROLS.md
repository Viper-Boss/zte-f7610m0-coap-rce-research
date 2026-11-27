# PRIVACY CONTROLS — Capability, Compliance Discussion

中文版本：[PRIVACY_CONTROLS.zh-CN.md](PRIVACY_CONTROLS.zh-CN.md)

## Control-capability matrix

| Component | Collection scope (static-confirmed) | Local storage | Upload capability | User-facing switch | Platform-side switch | Impact of disabling |
|---|---|---|---|---|---|---|
| CMCCDPI (HguDpi 4.0.1) | device info, WAN stats, LAN terminal inventory, DNS-domain metrics (≤50 cache), dial-test; WLAN neighbor (default off) | trace.log only | yes — province REST servers, AES | **not found** | per-field Enable flags (most default true) | none (not core business) |
| sharedata (1.6.2, Jiangsu) | DNS capture, DHCP fingerprint, LAN events | none | channel exists; **POSTONOFF default off**, URL empty | **not found** | POSTONOFF | none (default inactive) |
| AndLink (2.3) | mesh inventory, registration data | none | yes — registration, config pull; logs command-triggered | **not found** | apmsconfig.json | mesh/app management breaks |
| AppCore (3.0.2) | gateway MAC (version report) | memory | yes — plugin platform | **not found** | plugin governance | plugin features break |
| WuyouGateway (5.0.3) | management command data | none | **no independent upload** | follows app plane | — | remote mgmt breaks |
| mqttd (native) | online/offline signaling | none | yes — broker from auth framework | **not found** | provisioning data | signaling channel lost |
| tr069d | device management (TR-069) | logs | yes — ACS | DB fields (non-user UI, but owner-writable with root) | ACS | carrier remote mgmt stops |
| OMCI | carrier OLT management | n/a | n/a (in-PON protocol) | **does not exist** | — | not disableable by user |

## What a user can and cannot control

- **Cannot control (no official entry point found)**: CMCCDPI telemetry scope,
  sharedata activation, AndLink cloud features, mqttd, OMCI.
- **Can control (device-owner level, with consequences)**: TR-069 enable flags (as done
  during this research, persistently). This is not a sanctioned UI setting — it required
  privileged access and may affect operator service compliance.
- **Structural brake**: a routed vs. bridge-mode network decision determines whether
  any of these components can reach the internet at all. (During the audit, bridge-mode
  placement with no WAN route stopped all outbound flows — an observation about that
  window only, not a guarantee.)

## Compliance discussion (neutral, evidence-based)

Framed against widely-recognized privacy principles; **no legal violation is alleged** —
whether any specific deployment is compliant depends on operator disclosures and
jurisdiction, which are outside the scope of this technical audit.

1. **Right to be informed (知情权)**: the firmware collects and can report device,
   terminal-inventory and DNS-quality data to operator platforms. Whether end users are
   adequately informed depends on operator-facing documentation, which this audit did
   not evaluate.
2. **Data minimisation (数据最小化)**: collection granularity is high (per-terminal
   inventory; DNS-domain metrics). Several switches default to `true`
   (`deviceStatusEnable`, `wanTrafficDataEnable`, `subDeviceInfoEnable`…), i.e.
   collection-first defaults; a smaller default footprint would align better with
   minimisation principles.
3. **Transparency of processing (处理透明度)**: from the device side, there is no
   user-visible surface showing what was collected or sent. Log artifacts
   (`trace.log`, `Vlog`) are operator-facing diagnostics, not user disclosures.
4. **Right to turn off non-essential collection (关闭权)**: the audit found **no
   user-facing switch** for any telemetry component; control is exclusively
   platform-side. Whether the operator's customer-service channels can disable these
   per-subscriber was not evaluated.
5. **Terminal-management autonomy (终端设备管理自主权)**: the owner cannot disable
   OMCI at all, and OLT-side management can override local configuration (including
   factory reset). This is inherent to GPON operation, but it means "owning" the
   device does not include full control over its management plane.
6. **Auditability of vendor backend services (可审计性)**: server-side behavior is
   unverifiable from the device. This repository documents the client side only;
   independent verification of what the platform does with received data is impossible
   from here.

## Practical, lawful options for device owners

| Option | Effect | Risk |
|---|---|---|
| Keep the device out of routed mode (current audit state) | telemetry components have no egress | none; changes when network mode changes |
| Disable TR-069 (privileged, persistent) | stops carrier config/firmware push over TR-069 | loss of remote support; OMCI path remains; possible operator non-compliance |
| Ask the operator for data-collection disclosure/opt-out | only channel with a platform-side switch | outcome not guaranteed; untested here |
| Deleting bundles / killing processes | **not recommended** | framework re-install self-healing; possible OMCI-side attention; stability damage |
