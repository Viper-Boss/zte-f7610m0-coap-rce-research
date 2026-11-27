# WUYOUGATEWAY — Remote Device-Management Command Executor

中文版本：[WUYOUGATEWAY.zh-CN.md](WUYOUGATEWAY.zh-CN.md)

## Artifact identity

| Item | Value |
|---|---|
| JAR | `com.cmcc.wuyougateway.Neimeng_Hebei_Jilin_Hubei_Jiangxi_Zhejiang_Liaoning_Shanxi.jar` (includes **Zhejiang**) — 309 classes, `Bundle-Version: 5.0.3` |
| Obfuscation | class names like `O0000OoO.O00O00o` (heavily obfuscated) |
| Build | Bnd-5.1.1, JavaSE 1.8 |

## Function (static-confirmed)

The device-side executor for the companion app's "worry-free gateway" (无忧网关)
remote-management features. Command vocabulary extracted from string literals:

| Command family | Literals | OSGi services invoked |
|---|---|---|
| Speed limit | `UpSpeed`, `DownSpeed`, `speedLimit`, `osgiSpeedLimitInfo`, `SpeedLimitPolicy`, `PeriodicNetLimitPolicy`, `NetLimitPolicy`, `limitInfo` | `LanHostSpeedLimitService`, `LanHostSpeedQueryService` |
| Policies | `RebootPolicy`, `reset` (`ResetHandler`, `PeriodicNetLimitHandler`) | `DeviceRsetService` |
| Access control | (service imports) | `LanNetworkAccessConfigService`, `FirewallQuintetService` |
| Diagnostics | (service imports) | `TrafficForwardService`, `TrafficMirrorService`, `LANHostsInfoQueryService`, `DeviceInfoQueryService`, `AccessInfoQueryService`, `RegistrationService`, `DeviceSecretInfoQueryService` |

## Data behavior

- Processes **device-management data** (terminal MACs, limit parameters, policies) —
  smart-home business data.
- **No independent upload path**: no MQTT usage, no outbound URLs beyond four generic
  `"http://"` string constants; results return over the appcore/AndLink channel
  (static-confirmed absence; return path = inference).

## Remote-management architecture context

See [TR069_OMCI.md](TR069_OMCI.md) and [DATA_FLOW.md](DATA_FLOW.md) for how app
commands reach this bundle versus carrier management channels.

## Privacy controls

Follows the host (AppCore/AndLink) permission plane; **no user-facing switch for the
bundle itself was found**. Disabling the companion-app features removes the command
surface (business trade-off, not a privacy gain — the commands operate on the user's
own home network).

```mermaid
flowchart LR
    APP["Companion app<br/>(和家亲)"] --> CLOUD["AndLink cloud"]
    CLOUD -->|command push| AL["AndLink bundle<br/>local HTTP/CoAP"]
    AL -->|route| AC["AppCore dispatcher"]
    AC --> WY["WuyouGateway bundle"]
    WY --> S1["LanHostSpeedLimitService<br/>限速"]
    WY --> S2["DeviceRsetService<br/>重启/重置"]
    WY --> S3["FirewallQuintetService<br/>准入/防火墙"]
    S1 & S2 & S3 --> DEV["gateway networking"]
    style APP fill:#f6f8fa,stroke:#8c959f
    style WY fill:#e8f0fe,stroke:#4285f4
```
