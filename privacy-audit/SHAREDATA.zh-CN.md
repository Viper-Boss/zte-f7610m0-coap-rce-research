# SHAREDATA — cmiot 数据共享 bundle（DNS 抓包 + DHCP 指纹）

English version: [SHAREDATA.md](SHAREDATA.md)

## 工件身份

| 项目 | 值 |
|---|---|
| JAR | `com.chinamobile.cmiot.sharedata.provider.Jiangsu.jar` |
| 大小 / MD5 | 见 [EVIDENCE.md](EVIDENCE.md) |
| Manifest | `Bundle-Version: 1.6.2`，类前缀 `com.chinamobile.cmiot`，activator `SharedataActivator` |
| 内嵌库 | `lib/jpcap.jar`（Java 抓包库） |
| 变体说明 | 这是固件内的**江苏**变体。浙江设备是否加载：**尚未验证** |

## 采集代码（静态证实）

- `PacketShark/DNSParser.java` + `common/DNSQueue.java` + `common/DNSData.java` + `sche/AnalysisDNSThread.java`——DNS 包解析 + 队列化上传模型。
- `sche/DeviceInfoMonitorThread.java`——设备信息监控线程。
- 观察到的 JSON 字段：`DhcpOption`、`DhcpName`、`Class`、`MacAddr`、`sourceIp`、`textualData`、`DeviceName`、`ConnectInterface`、事件 `LAN_DEV_ONLINE`/`LAN_DEV_OFFLINE`、`ONLINE`/`OFFLINE`、`Result`。

**DHCP 指纹含义**：`DhcpOption`（尤其 option 60 vendor class）可从 DHCP 流量识别终端设备的型号/厂商。

## 出厂默认状态（静态证实，`common/Config.java`）

```
POSTONOFF = "off"           // 上传总开关
POSTDISORDERDATAURL = ""    // 上传 URL, 默认为空
POST_RECEIVE_TIME = 86400000          // 24 小时周期常量
POST_RECEIVE_INTERVAL_TIME = 1200000  // 20 分钟周期常量
```

即出厂状态下该 bundle **未配置上传目的地**。`POSTONOFF` 是**平台侧**开关（服务端下发）；未找到用户侧控制入口。

## 证据注意事项

- 代码存在证明的是能力，不是活动：**没有运行时证据**表明该 bundle 在受审设备上被加载或实际抓过包。
- "Jiangsu" 标记暗示按省供给；其他省份变体行为可能不同（**尚未验证**）。
