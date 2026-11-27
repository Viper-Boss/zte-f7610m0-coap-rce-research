# APPCORE — Plugin Host & API Dispatcher

中文版本：[APPCORE.zh-CN.md](APPCORE.zh-CN.md)

## Artifact identity

| Item | Value |
|---|---|
| JAR | `com.chinamobile.smartgateway.appcore.default.jar` — 395,095 B, md5 `3a0971bee1d0…` |
| Manifest | `Bundle-Version: 3.0.2`, `Bundle-Vendor: hy` (和家亲), embedded `plugin-tool-2.0.jar` |
| Variant | `appcore.nowifi.jar` (439,704 B) |

## Function (static-confirmed)

`PluginHandOutService` (servlet) dispatches by URL prefix:

| Endpoint | Behavior |
|---|---|
| `appcore/apiFunction` | generic API function call |
| `appcore/carefreeData` | receives `safeData` JSON (in-memory store) |
| `appcore/pluginVersion` | **plugin-version report** — POSTs `/device/plugin/report/info/<version>/<gateway-MAC-uppercase>/<…>` |
| `appcore/testunit` | test unit |

**External plugin source** (static-confirmed): `https://hz.extplugin.komect.com:443`
(Hangzhou, 和家亲 extension-plugin server, `util/a/a.java`). Whitelist constants for
`wap.zj.10086.cn`, `www.10086.cn` also present (`util/a/b.java`).

## Data handling

- **No independent collection logic**: 0 occurrences of `ProcessBuilder`/`Runtime.exec`
  in the decompiled tree; no capture/statistics classes (static-confirmed by absence).
- Outbound data: plugin version + **gateway MAC address** (on version report) —
  static-confirmed via `StringUtil.deleteMacSemicolon(StaticVariable.getGatewayMac()).toUpperCase()`.
- Local storage: in-memory only.

## OSGi role and dependencies

Import-Package (static-confirmed): accessservices / addressservices / commservices /
lanservices / mangement / transferservices + OSGi cm/http/event + servlet — a pure
**consumer** of ZTE service APIs.

Relationships:
- **AndLink**: a routing destination for plugin commands (inference).
- **WuyouGateway**: runs as a plugin inside this host framework (inference from the
  plugin-tool mechanism).
- **CMCCDPI / mqttd**: no direct call relationship found (inference).

## Impact if disabled

Companion-app plugin features (remote management, speed test unit, plugin reporting)
would stop; basic connectivity unaffected (inference).

## Privacy note

The only outbound identifier is the **gateway MAC** in plugin-version reports.
Frequency is low (version changes / platform queries — inference). No user-facing
"disable plugin framework" switch found.
