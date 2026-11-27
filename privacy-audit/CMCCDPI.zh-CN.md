# CMCCDPI — 省级管理的软探针（`HguDpi`）

English version: [CMCCDPI.md](CMCCDPI.md)

## 工件身份

| 项目 | 值 | 证据等级 |
|---|---|---|
| JAR | `com.chinamobile.smartgateway.cmccdpi.default.jar` | 静态证实（manifest） |
| 大小 / MD5 | 1,597,035 B / `8f25bc849246…`（完整哈希见 [EVIDENCE.md](EVIDENCE.md)） | 本地计算 |
| Manifest | `Bundle-Name: HguDpi`，`Bundle-Version: 4.0.1.JiaKuan`，`Bundle-Vendor: ChinaMobile` | 静态证实 |
| 省份变体 | 同固件内存在 `cmccdpi.Guangdong.jar`（1,603,401 B，md5 `e66a88ee2c56…`） | 静态证实；具体设备加载哪个变体**尚未验证** |
| 关键库 | jsoup、httpcore、commons-net、californium（CoAP）、bcprov（AES） | 静态证实（Bundle-ClassPath） |

## 功能：遥测探针，非流量截获

bundle 自标识为 `HguDPI`，向路径族 `/rest/cmcc_softprobe/...` 下的 REST 端点上报：

| 端点（静态证实，`dpi/o/f.java`、`dpi/o/g.java`） | 用途 |
|---|---|
| `bootmessage` | 开机上报 |
| `realtime` | 实时上报 |
| `alarm` | 告警上报 |
| `periodicmessage` | 周期上报 |
| `checkaddress` | 地址校验 |

### 分省服务器表（静态证实，`dpi/o/e.java`）

JAR 内置数组把省份代码映射到三台服务器（主 + 两备）。浙江行：

```
ZHJ → 112.13.167.152:19081（主）, 111.63.81.175:8080, 117.128.5.225:8080
```

这些地址是分发固件中内置的常量（运营商基础设施），非凭证。

## DNS 监测子系统

**静态证实**（`dpi/i/d.java`、`dpi/i/r.java`、`dpi/i/q.java`）：

1. bundle 经原生流量镜像服务申请**镜像规则**：`b.a(string, "53", "ALL", "UDP", string2, "127.0.0.1", 50000)`——即镜像 **UDP 53 端口全量包**，而非针对某个配置主机。
2. DNS 解析器从每个包提取：`isQuery`、报文 ID、**`qname`（查询域名）**、解析器 IP。
3. 结果存入按域名为键的内存表，**上限 50 条**（"there is more than 50 domains, ignore this one"）。
4. 按域指标：请求/响应时间戳、`dnsResponseDelay`、`dnsParseModel: IPV4` → `dnsWarningInfo`（阈值告警；`dnsWarningEnable`/`dnsWarningThreshold` 来自平台配置，`dpi/d/c.java`）。

**这不能证明**：用户完整浏览历史被上传。报告字段 `serviceBasicInfo[].dnsInfo` 按
平台配置的服务地址填充（`r.a(domain)`）；任意缓存域名是否离开设备，取决于平台下发
配置和上报裁剪逻辑——**尚未验证**。

```mermaid
flowchart LR
    A["局域网 / WAN DNS 流量<br/>UDP 53 端口"] -->|"原生镜像规则<br/>(ALL UDP:53)"| B["抓包"]
    B --> C["DNS 解析器 (dpi/i/r.java)<br/>qname · 报文ID · 解析器 · 方向"]
    C --> D["内存表<br/>按域名键, 上限50"]
    D --> E["按域时延<br/>dnsResponseDelay"]
    E --> F{"平台配置<br/>dnsInfoEnable /<br/>dnsWarning*"}
    F -->|按配置的服务| G["serviceBasicInfo[].dnsInfo<br/>→ 周期 / 告警上报"]
    F -->|超阈值| H["dnsWarningInfo → 告警"]
    G & H --> I["省级软探针服务器<br/>(HTTP REST, AES 加密)"]
    style A fill:#f6f8fa,stroke:#8c959f
    style I fill:#fff3cd,stroke:#b58900
```

## 终端 / 设备清单采集

**静态证实**的 JSON 字段（`dpi/o/`、`dpi/e/`、`dpi/i/` 中 `put(...)` 调用点）：

- 设备：`manufacturer`、`model`、`hardwareVersion`、`firmwareVersion`、`CPU`、`RAM`、`flashSize`、`upTime`、`ponInfo`、`pppoeInfo`、`dpiVersionInfo`
- 局域网终端：`Mac`、`IP`、`deviceName`、`deviceType`、`connectType`（WIFI/ETH）、`WLANRadioType`、`WLANRadioPower`、`SSIDname`、链路速率（`averTxRate`、`maxRxRate` 等）
- WAN 质量：`upStaticstics`、`downStaticstics`、`tcpConnectTimes`、`tcpConnectSuccessTimes`、`successRate`、`PPPOEStatus`、`DNSServers`
- WLAN 邻区 AP（2.4G/5G 邻区扫描，`dpi/e/k.java`）——开关 `WLANNeighborEnable` **默认 false**

```mermaid
flowchart LR
    subgraph SOURCES["OSGi 服务查询 (只读)"]
        S1["DeviceInfoQueryService"]
        S2["LANHostsInfoQueryService"]
        S3["WAN/PPP 指标"]
        S4["WLAN 驱动 (邻区扫描)"]
    end
    subgraph BUILD["JSON 报告构建"]
        B1["deviceBasicInfo"]
        B2["subDeviceInfo[]<br/>Mac · IP · deviceName ·<br/>connectType · 速率"]
        B3["serviceBasicInfo[]<br/>按服务 tcp/http/dns"]
    end
    S1 --> B1
    S2 --> B2
    S3 --> B3
    S4 -->|仅当 WLANNeighborEnable| B1
    B1 & B2 & B3 --> R["bootmessage / realtime /<br/>periodicmessage / alarm"]
    R --> DPI["省级 DPI 服务器表<br/>(先 AES 密钥协商)"]
    style SOURCES fill:#f6f8fa,stroke:#8c959f
    style DPI fill:#fff3cd,stroke:#b58900
```

## 主动拨测任务

任务 ID 路由到测试类型（`dpi/g/c.java`）：ping、traceroute、FTP、HTTP 上传（任务 26 `httpUploadTestInfo`）、HTTP/OSGi 下载（任务 27）、web、视频下载。这些报告中的 `url` 字段是**平台指派的测试目标**，不是用户浏览记录。

## 包解析边界

`dpi/networkparser/` 只解析**裸 IPv4/TCP/UDP 包头**（IHL、协议号@偏移9、源 IP@12、目的 IP@16）。反编译树中未发现载荷内容解析、应用特征库或 URL 分类——静态证实（缺席证据）。

## 自保护与生命周期

- 启动门控（Activator）：要求 API 权限服务 + 网络 + 系统时间（>2017-08-01）；环境约 6 分钟内不就绪则**自动停止 bundle**。
- CPU 保护：30 s 监控；超过可配置限值（默认约 60%）分级撤除监控规则（TCP/UDP → QOS/HTTP → 全部），连续超限 20 次后禁用监控。
- 服务器地址为空则拒绝启动。

## 报告加密

`dpi/secretKeyNegotiation/` 含 AES-CBC/ECB 实现与密钥协商状态机——与平台完成密钥协商后加密上报。协商协议细节：**未完整重建**。

## 平台侧开关（未找到用户侧开关）

`dpi/d/c/a.java` 解析服务端下发的 JSON：

```
deviceStatusEnable (默认 true) · wanTrafficDataEnable (默认 true)
wanDetailsDataEnable (默认 false) · subDeviceInfoEnable (默认 true)
potsInfoEnable · ponInfoEnable · WLANNeighborEnable (默认 false)
autoWLANNeighborEnable · pppoeInfoEnable
```

`dpi/d/c/e.java`：按服务的 `tcpConnectInfoEnable / httpConnectInfoEnable / dnsInfoEnable`。

**针对 CMCCDPI 的用户侧隐私控制：在所审查的 Web 界面表和 DB schema 中均未找到。** 采集范围由运营商平台控制。
