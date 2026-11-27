# 隐私与遥测审计 — 中国移动 OSGi 服务层

本目录属于 [F7610M0 CoAP 研究仓库](../README_CN.md)。
**基于固件 V2.3.0P1T10（Java/OSGi 栈）的静态分析 + 研究者自有设备上的只读运行时观察。**

[English](README.md)

## 范围与方法

- **反编译**：便携 JRE 17 + CFR 0.152，对象为固件镜像中提取的 OSGi bundle JAR（`osgi_img2/bundle/`）。
- **原生二进制**：`/bin/osgid` 的 ARM32 反汇编（Capstone）。
- **运行时证据**：研究者自有授权设备上的只读查询（`ps`、`netstat`、配置表读取、日志读取）。
- **本仓库不分发**固件、专有二进制、反编译源码树、凭证或设备标识。哈希与验证方法见 [EVIDENCE.md](EVIDENCE.md)。

## 全目录统一的证据分级

| 标签 | 含义 |
|---|---|
| **静态证实** | 反编译代码中直接存在（类、方法、字符串、调用关系） |
| **运行时证实** | 在实机设备上观察到（进程、套接字、日志行） |
| **推断** | 由代码结构推论得出；未直接观察 |
| **尚未验证** | 未知；需进一步工作 |

> **重要前提**：存在数据采集*代码* ≠ 证明用户数据*已离开设备*。凡上传行为取决于
> 运行时配置或网络可达性之处，均予以明确标注。

## 核心发现（摘要）

1. **CMCCDPI 是省级管理的"软探针"**（`HguDpi` 4.0.1，vendor ChinaMobile）。
   静态证实：JAR 内置按省划分的服务器表与 `cmcc_softprobe` REST 上报端点族；采集
   设备清单（MAC/IP/型号）、WAN 流量统计、局域网终端列表、主动拨测任务
   （ping/traceroute/HTTP 上下行）；并含 **DNS 监测子系统**——对 UDP 53 端口下发
   镜像规则，解析查询域名（`qname`）并按域记录时延。
2. **DNS 采集代码 ≠ 全量浏览历史上传。** 解析器最多缓存 50 个域名；实际上报哪些
   域名取决于平台下发的按服务配置。实际上传行为：**尚未验证**。
3. **sharedata.provider**（cmiot，江苏变体）包含最重的采集代码（基于 jpcap 的抓包、
   `DNSParser`、DHCP 指纹字段），但出厂 `POSTONOFF = "off"` 且上传 URL 为空。
   浙江设备是否加载该 bundle：**尚未验证**。
4. **AndLink** 提供本地智慧家庭命令面（HTTP/CoAP），并向中国移动 AndLink 云
   （`open.home.komect.com`）注册设备；向省级服务器上传日志是**指令触发**的，
   非周期自动上传。
5. **AppCore** 是插件宿主；其插件版本上报包含**网关 MAC**。
6. **WuyouGateway** 执行配套 App 下发的远程设备管理命令（限速、定时重启、重置）；
   **无独立上传路径**。
7. **TR-069 与 GPON OMCI 是相互独立的管理通道。** 关闭 TR-069 不会关闭 OMCI 的
   OLT 侧管理路径。
8. **未在任何遥测组件中发现用户侧隐私开关。** 唯一控制面是平台侧服务端下发配置。
9. **OSGi 监督机制**：`osgid` 看护 Java 运行时；心跳连续 6 次失联触发击杀并重启
   （`reason code 4`，自 ARM32 反汇编解出）。
10. 观察窗口内设备**无 WAN 路由**，因此*未观察到*任何出网遥测流量。这只描述观察
    窗口和网络位置——**不**构成"该固件在路由模式下不会上报数据"的断言。

## 文档索引

| 文档 | 内容 |
|---|---|
| [CMCCDPI.md](CMCCDPI.md) | 软探针架构、DNS 镜像机制、终端清单、上报端点 |
| [SHAREDATA.md](SHAREDATA.md) | cmiot 数据共享 bundle：DNS 抓包 + DHCP 指纹、默认关闭 |
| [ANDLINK.md](ANDLINK.md) | 智慧家庭命令面、云注册、指令触发日志上传 |
| [APPCORE.md](APPCORE.md) | 插件宿主、插件分发、带网关 MAC 的版本上报 |
| [MQTT.md](MQTT.md) | 原生 `mqttd`：信令客户端、动态 broker 查询 |
| [WUYOUGATEWAY.md](WUYOUGATEWAY.md) | 远程设备管理命令执行器 |
| [TR069_OMCI.md](TR069_OMCI.md) | TR-069 配置审计与 OMCI 独立性 |
| [DATA_FLOW.md](DATA_FLOW.md) | 端到端数据流图（DNS、终端信息、平台上报） |
| [PRIVACY_CONTROLS.md](PRIVACY_CONTROLS.md) | 控制能力、对照矩阵、合规选项 |
| [EVIDENCE.md](EVIDENCE.md) | 工件哈希、类名、脱敏代码摘录 |
| [LIMITATIONS.md](LIMITATIONS.md) | 方法局限、未验证项、省份变体差异 |
| [FINAL_REVIEW.zh-CN.md](FINAL_REVIEW.zh-CN.md) | 最终证据复核：OSGi 生命周期状态、DNS 三层门控、依赖裁定与表述修正 |
| [REMEDIATION_RESULT.zh-CN.md](REMEDIATION_RESULT.zh-CN.md) | 隐私处理结果：逐组件只读结果、正式开关核查、五类判定（已关闭/已降低/未关闭/无需处理/未执行），已脱敏 |

## 固件组件图（静态，V2.3.0P1T10）

```mermaid
flowchart TB
    subgraph KERNEL["Linux 4.1.25 (aarch64)"]
        PON["PON MAC / OMCI<br/>(OLT 管理通道)"]
    end
    subgraph NATIVE["原生守护进程 (ARM)"]
        CSPD["cspd<br/>配置 + 服务监督"]
        TR069["tr069d<br/>TR-069 客户端"]
        OSGID["osgid<br/>OSGi 监督 + Java 看门狗"]
        MQTTD["mqttd<br/>MQTT 信令客户端"]
    end
    subgraph JAVA["Java / Apache Felix (osgid 子进程)"]
        ANDLINK["AndLink bundle<br/>本地 HTTP/CoAP + 云客户端"]
        CMCCDPI["CMCCDPI bundle (HguDpi)<br/>省级软探针"]
        APPCORE["AppCore bundle<br/>插件宿主"]
        WUYOU["WuyouGateway bundle<br/>远程管理命令"]
        SHARE["sharedata bundle<br/>(省份变体, 默认关)"]
    end
    subgraph EXT["外部端点 (固件静态字符串)"]
        ACS["ACS / RMS<br/>(TR-069)"]
        DPI["省级 DPI 服务器<br/>(cmcc_softprobe REST)"]
        KOMEC["komect.com / 省级<br/>AndLink 基础设施"]
        MGW["MQTT broker<br/>(地址经设备认证框架获取)"]
    end
    PON --> CSPD
    CSPD --> TR069 & OSGID
    OSGID --> JAVA
    TR069 --> ACS
    CMCCDPI --> DPI
    ANDLINK --> KOMEC
    APPCORE --> KOMEC
    MQTTD --> MGW
    WUYOU --> APPCORE
    ANDLINK -->|CoAP 5683| CMCCDPI
```

## 伦理与法律声明

- 全部运行时观察均在**研究者自有设备**上以只读方式完成，隐私审计期间未执行任何漏洞利用。
- 本仓库呈现**静态代码事实与明确标注的推断**。**不**指认任何厂商违法；合规讨论见
  [PRIVACY_CONTROLS.md](PRIVACY_CONTROLS.md)。
- 文中引用的上报端点地址是**分发固件中内置的常量**（运营商基础设施），非凭证或私人数据。
