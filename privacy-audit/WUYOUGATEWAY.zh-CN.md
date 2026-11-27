# WUYOUGATEWAY — 远程设备管理命令执行器

English version: [WUYOUGATEWAY.md](WUYOUGATEWAY.md)

## 工件身份

| 项目 | 值 |
|---|---|
| JAR | `com.cmcc.wuyougateway.Neimeng_Hebei_Jilin_Hubei_Jiangxi_Zhejiang_Liaoning_Shanxi.jar`（**含浙江**）——309 类，`Bundle-Version: 5.0.3` |
| 混淆 | 类名如 `O0000OoO.O00O00o`（重度混淆） |
| 构建 | Bnd-5.1.1，JavaSE 1.8 |

## 功能（静态证实）

配套 App"无忧网关"远程管理功能的设备端执行器。自字符串常量提取的命令词表：

| 命令族 | 字面量 | 调用的 OSGi 服务 |
|---|---|---|
| 限速 | `UpSpeed`、`DownSpeed`、`speedLimit`、`osgiSpeedLimitInfo`、`SpeedLimitPolicy`、`PeriodicNetLimitPolicy`、`NetLimitPolicy`、`limitInfo` | `LanHostSpeedLimitService`、`LanHostSpeedQueryService` |
| 策略 | `RebootPolicy`、`reset`（`ResetHandler`、`PeriodicNetLimitHandler`） | `DeviceRsetService` |
| 准入控制 | （服务导入） | `LanNetworkAccessConfigService`、`FirewallQuintetService` |
| 诊断 | （服务导入） | `TrafficForwardService`、`TrafficMirrorService`、`LANHostsInfoQueryService`、`DeviceInfoQueryService`、`AccessInfoQueryService`、`RegistrationService`、`DeviceSecretInfoQueryService` |

## 数据行为

- 处理**设备管理数据**（终端 MAC、限速参数、策略配置）——智慧家庭业务数据。
- **无独立上传路径**：无 MQTT 引用，除 4 处泛化 `"http://"` 字符串常量外无外发 URL；结果经 appcore/AndLink 通道回传（缺席=静态证实；回传路径=推断）。

## 远程管理架构语境

App 命令到达本 bundle 与运营商管理通道的区别见 [TR069_OMCI.md](TR069_OMCI.md) 与 [DATA_FLOW.md](DATA_FLOW.md)。

## 隐私控制

跟随宿主（AppCore/AndLink）权限面；**未找到针对该 bundle 本身的用户侧开关**。停用配套 App 功能即移除命令面（业务取舍，非隐私收益——命令作用于用户自己的家庭网络）。

```mermaid
flowchart LR
    APP["配套 App<br/>(和家亲)"] --> CLOUD["AndLink 云"]
    CLOUD -->|命令下发| AL["AndLink bundle<br/>本地 HTTP/CoAP"]
    AL -->|路由| AC["AppCore 分发器"]
    AC --> WY["WuyouGateway bundle"]
    WY --> S1["LanHostSpeedLimitService<br/>限速"]
    WY --> S2["DeviceRsetService<br/>重启/重置"]
    WY --> S3["FirewallQuintetService<br/>准入/防火墙"]
    S1 & S2 & S3 --> DEV["网关网络面"]
    style APP fill:#f6f8fa,stroke:#8c959f
    style WY fill:#e8f0fe,stroke:#4285f4
```
