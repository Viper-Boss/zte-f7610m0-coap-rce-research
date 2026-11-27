# ANDLINK — Smart-Home Command Plane & Cloud Client

中文版本：[ANDLINK.zh-CN.md](ANDLINK.zh-CN.md)

## Artifact identity

| Item | Value |
|---|---|
| JAR | `com.chinamobile.smartgateway.andlink.default.jar` — 811,423 B, md5 `c582eaa9033e…` |
| Manifest | `Bundle-Version: 2.3`, `Bundle-Vendor: CMCC`, exports `HomNetworkingDeviceMgnService` |
| Embedded libs | californium-core (CoAP), paho.client.mqttv3 (MQTT client lib), org.json |
| Variants | `andlink.Jiangsu.jar` (1.1 MB), `andlink.nowifi.jar` (v2.5.0) |

## Local (LAN) functions — static-confirmed

1. **CoAP service** (co-holder of device UDP 5683): AP-mesh management endpoints —
   `coap://<ap-ip>:5683/apdevice/query/ApConfigInfo`, `/apdevice/control/WiFiParameterSync`,
   `/device/command/file`. These address **child APs / extenders**, i.e. the AndLink
   mesh-management plane.
2. **HTTP command dispatcher** (`andlink/d/c.java`): local endpoints `/gw/status`
   (online-status JSON), `/gw/debug*`, `/gw/bundleversion`, `file/log` (log-upload
   command), `/<deviceId>/<commandType>` (command routing, e.g. `Rebind`).
3. Command handlers route to OSGi services (device config, mesh status).

## Cloud interaction — static-confirmed

| Endpoint | Purpose | Trigger |
|---|---|---|
| `https://open.home.komect.com/{espapi,apistg}/m2m/rest/device` (backup `http://112.13.96.205:18090/...`) | **M2M device registration** with the China Mobile AndLink cloud (`komect` = 和家亲 domain) | registration / app binding flow |
| `http://cfg.hsop.komect.com/apmsconfig.json` (debug backup `http://112.13.96.205:5080/andfiles/conf/apmsconfig.json`) | remote **configuration pull** (apms = AP management system) | startup / periodic |
| same host `bundle-andlink.json` | AndLink bundle config | startup |
| `http://112.13.96.205:5080/andfiles/log` | **log upload** | **only when the `file/log` command is received** (`d/c.java:211`) |

## Data scope

- Mesh-device inventory and online status (`apmsOnlineStatus`) — required for mesh
  management (static-confirmed fields).
- Device registration data: deviceId, model, firmware (standard AndLink M2M fields —
  inference from endpoint semantics).
- No browsing-history or traffic-content collection found in the decompiled tree
  (static-confirmed by absence).
- Logs are **not uploaded periodically** (static-confirmed: the upload branch lives
  inside the `file/log` command handler).

## Privacy controls

- User-facing switch: **not found**.
- Platform side: `apmsconfig.json` remote config governs the apms feature scope (inference).
- Note (security, not privacy): several debug endpoints (`gw/debug`) lack visible
  authentication in the decompiled handler; not assessed further in this audit.

## Business impact if disabled

Mesh management / companion-app control would break; basic internet access is
unaffected (inference from service boundaries).
