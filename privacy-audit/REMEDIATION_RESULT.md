# Privacy Remediation Result — F7610M0

Part of the [F7610M0 CoAP research repository](../README.md).
Read-only runtime re-check on the researcher's own device, 2026-11-28 04:13–04:20 GMT+8.

[简体中文](REMEDIATION_RESULT.zh-CN.md)

> **Headline**: On this device there is **no vendor-supported, user-reachable switch**
> to turn off the non-essential collection features. No configuration, binary, DB field,
> bundle or process was changed. Nothing is reported as "disabled" unless independently
> verified. This is a result document, not a new analysis report.

## 0. Scope & discipline

- Session: `root` telnet (`uid=0`), **read-only throughout**. No reboot, no file/permission
  changes, no flash writes, no watchdog changes, no bundle/process changes, no A/B change.
- **Not executed, per the operator's explicit instruction**: encrypted DNS (DoH/DoT) and
  **any** action on the personal main router (no login, no read, no write).
- All values below are **redacted** (credentials, Wi-Fi, device MAC/SN removed).

## 1. Pre-check state (read-only confirmed)

| Item | Observed |
|---|---|
| Root | available (`uid=0 gid=0`) |
| Kernel build | 2022-11-29, uptime ≈ 5378 s |
| TR-069 | `Tr069Enable=0`, `PeriodicInformEnable=0`, ACS = `127.0.0.1:9`, `ConnectionRequestURL=""`; TR069 WANC row `Enable=0/Status=0` |
| Routes | single `br0 192.168.1.0/24`; **no default route** (IPv4/IPv6) |
| Java watchdog | `trace.log` = 15 × `reason code 4`, **no new entries** this boot |
| OSGi bundles | andlink(13)/cmccdpi(14)/appcore(15) all `state=32` (ACTIVE), level 2 |
| Outbound | only TCP ESTABLISHED is the operator's own telnet; IPv6 8080/5080/9278 LISTEN (osgi) only |
| CMCCDPI data dir | empty `blacklist` + `temp` symlink; no on-disk cache |
| Internet | `ping 223.5.5.5` 3/3, ~7 ms — normal |

## 2. Per-component result

Legend: **Closed** = already off and verified · **Exposure reduced** = partially limited ·
**Not closed** = no supported local switch exists · **No action needed** = not loaded or
foundational · **Cannot verify** = requires account/operator-side access.

| Component | Before | Action actually taken | After | Verification | Classification | Residual risk |
|---|---|---|---|---|---|---|
| TR-069 | triple-disabled (persisted) | read-only re-check only; **no change** | unchanged | MgtServer + WANC tables re-read | **Closed** (done previously, confirmed) | OMCI path remains independent |
| CMCCDPI — DNS / flow mirror / terminal / WLAN-neighbour / network-quality / periodic+real-time reporting | bundle ACTIVE; collection switches live only in platform-pushed Java memory | searched DB tables (`DpiCfg` etc. → not found), local config (none), Web UI pages (none); **no supported switch → no change** | unchanged | `table(...) not find`; `bundle14/data/` empty; no WAN socket | **Not closed** (no supported entry point) | if routing is restored, platform could enable collection |
| AndLink | bundle ACTIVE; `diagnosable=0`, `encryptToPlatm=0`, `IfEncrypt=0` (existing values) | read-only check of `config.properties`; cloud unbind needs account side | unchanged | values confirmed; file is bundle-private, platform-synced | **Exposure reduced** (diagnostics already off) + **Cannot verify** (cloud binding) | cloud/DMP binding is account-side; operator decides |
| AppCore | bundle ACTIVE; plugin host | no formal telemetry switch; foundational framework → **no change** | unchanged | `bundle.info state=32` | **No action needed** | plugin-version report carries gateway MAC |
| MQTT (`mqttd`) | running; ops signalling client | no formal switch; ops foundation → **no change** | unchanged | no WAN connection | **No action needed** | broker address from device-auth framework |
| sharedata | not loaded | none | unchanged | no bdl symlink | **No action needed** | could activate if platform pushes it |
| WuyouGateway | broken symlink, not loaded | none | unchanged | no bundle entry | **No action needed** | — |
| OMCI / osgid / cspd / Felix | running | preserved | unchanged | `ps` | **No action needed** | required for access/stability |
| Personal main router | — | **not touched, per instruction** (incl. no encrypted DNS) | — | — | **Not executed** (operator excluded) | cannot be assessed remotely |
| Encrypted DNS (DoH/DoT) | — | **not executed, per instruction** | — | — | **Not executed** (operator excluded) | — |

## 3. Classification summary

- **Closed**: 1 (TR-069 — previously disabled, re-confirmed this round)
- **Exposure reduced**: 1 (AndLink diagnostics already off — existing state, not this round)
- **Not closed**: 1 (CMCCDPI collection set — no supported local switch)
- **No action needed**: 8 (AppCore, MQTT, sharedata, WuyouGateway, OMCI, osgid, cspd, Felix)
- **Cannot verify**: 1 (AndLink cloud/AndLink-account binding — account side)
- **Not executed (per instruction)**: 2 (personal main router, encrypted DNS)

## 4. Only legitimate remaining control plane

CMCCDPI collection and AndLink cloud binding **cannot be switched off locally**. They must
be handled by the operator / account side:

1. Ask the operator (10086 / service hall) to disable the provincial "soft probe" / DPI
   network-quality collection service (`dnsInfoEnable`, `subDeviceInfoEnable`,
   `wanTrafficDataEnable`, etc.).
2. If AndLink smart-home service is unused, unbind the gateway in the 和家亲 app or
   cancel the smart-home service — an **account-side** action the operator must decide.
3. Keep TR-069 disabled; do not restore routing without re-auditing collection state.

## 5. Stability & verification

- Internet: normal (see §1). Management access: root telnet still available.
- Java processes present; watchdog log static at 15 entries (no new restarts).
- Device was **not rebooted**; no configuration was written; backups preserved.

*See [FINAL_REVIEW.md](FINAL_REVIEW.md) and [PRIVACY_CONTROLS.md](PRIVACY_CONTROLS.md)
for the underlying evidence and control-capability discussion.*
