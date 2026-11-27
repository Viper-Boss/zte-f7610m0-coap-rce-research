# MQTT — Native `mqttd` Signaling Client

中文版本：[MQTT.zh-CN.md](MQTT.zh-CN.md)

## Artifact identity

| Item | Value |
|---|---|
| Binary | `/bin/mqttd`, 59,116 B, ARM32 ELF (from the extracted rootfs) |
| Linked libs | `libdb.so`, `libcfapi.so` family (ZTE config framework), `libhardcode.so` (`CspHardCodeParamGet`), OpenSSL `libcrypto` (AES) |

## Function (static-confirmed via symbol/string table)

`mqttd` is a **thin MQTT signaling client**. The broker address is **not embedded**:

- `GetAuthMqttSvrAddr` / `GetAuthMqttSvrPort` / `GetSrvMqttSvrAddr` / `GetSrvMqttSvrPort` /
  `SetSrvMqttSvr` — addresses are fetched at runtime from the device authentication /
  configuration framework (`devGetDevAuthInfo`, `DevGetDevConf` via `libdb`/`libcfapi`).
- Credentials are protected with AES keys derived from the device hardcode block
  (`CspHardCodeParamGet`).
- Behavior set: `loginAction` / `logoutAction` (online/offline signaling), `ProcUserLog`,
  `CmDevRestart` / `CmDevSave` bindings.

## Configuration source

A DB-table probe (six table names: `MqttCfg`, `Mqtt`, `DpiCfg`, `AndLinkCfg`,
`CollectCfg`, `ITMS`) returned **"not found" for all** — the MQTT configuration does
**not** live in the device configuration database. Source: device authentication data
(carrier provisioning / platform push) — runtime-confirmed probe, exact source mechanism
**unverified**.

## Runtime state during audit

Process present; device had no WAN route during the observation window, therefore **no
broker connection was established** (runtime-confirmed absence, window-limited).

## Data classification (inference)

Signaling is device-operations data (login/logout/heartbeat), not user network-behavior
data. Message payload inspection was not performed.

## Privacy controls

**Not found.** The broker address comes from the device authentication framework; no
user-facing switch exists.
