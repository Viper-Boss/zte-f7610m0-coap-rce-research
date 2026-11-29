# 中兴 ZXHN F7610M（中国移动版）— CoAP 命令注入研究与固件架构分析

[English](README.md)

**仅限研究者在自己拥有的设备上进行授权安全研究。**

> **修订说明（2026-11-27）**：针对固件 V2.3.0P1T10 的独立静态分析审计**推翻了本仓库
> 此前"内核镜像经 AES 加密"的说法**。内核**未经加密**——它是 FIT 镜像中的标准 gzip
> 载荷，存放在明文 JFFS2 文件系统里。此前的说法仅依据文件熵值得出，这是无效推断：
> JFFS2 节点级 zlib 压缩会产生相近的熵值。该修正**仅适用于已实际验证的 V2.3.0P1T10
> 样本**，**不**推广到其他固件版本。

## 本仓库包含什么

本仓库记录的是**研究过程、技术结论、通用分析工具与脱敏证据**，包括：

1. 中兴 ZXHN F7610M 光猫（中国移动版）的未授权 CoAP 命令注入漏洞链：从网络可达的
   命令注入到 root 权限。
2. 完整的固件架构分析：分区布局、中兴私有镜像头、JFFS2/FIT/gzip 内核封装、启动链
   与安全启动机制。
3. 对此前错误假设的修正，作为负面结果记录保留。

## 🔍 新增：隐私与遥测专项审计（2026-11-28）

基于证据的运营商数据采集层完整审计已发布于 **[`privacy-audit/`](privacy-audit/README.zh-CN.md)**
（中英双语）。核心发现：

- **CMCCDPI**（`HguDpi` 4.0.1，vendor ChinaMobile）是**省级管理的软探针**：向 JAR 内置的
  分省服务器表发起 `cmcc_softprobe` REST 上报（浙江 → `112.13.167.152:19081` + 两个备份），
  报告经 **AES 密钥协商加密**。采集设备信息、WAN 流量统计、**局域网终端清单
  （MAC / IP / 型号 / 链路速率）**与拨测结果，并具备 **DNS 监测子系统**——解析查询
  域名（`qname`）并按域记录时延（缓存上限 50 个域名）。DNS 处理受**三层门控**：
  默认关闭的总开关、平台按服务下发的 `dnsInfoEnable`、以及限时（15–120 秒、带目标
  过滤）的平台 `MirrorConfig` 抓包任务。
  ⚠️ **存在 DNS 采集代码 ≠ 已证明全量浏览历史上传**——上报范围由平台配置决定；
  被审计设备上的开关值仅存于 Java 内存，实际采集与上传行为**尚未验证**。
- **sharedata.provider**（cmiot）包含最重的采集代码——jpcap 抓包、`DNSParser`、
  **DHCP 指纹终端识别**——但出厂 `POSTONOFF = "off"` 且上传 URL 为空；非江苏省份的
  加载情况未验证。
- **AndLink**：本地 HTTP/CoAP 智慧家庭命令面 + 云注册（`open.home.komect.com`）；
  省级**日志上传是指令触发**的，非周期自动上传。
- **AppCore**：插件宿主；插件版本上报包含**网关 MAC**。
- **WuyouGateway**：远程设备管理执行器（限速、定时重启、重置）；无独立上传路径。
- **TR-069 与 GPON OMCI 是相互独立的管理通道**——关闭 TR-069 不会关闭 OLT 侧的
  OMCI 管理（OMCI 无任何用户侧开关）。
- **OSGi 自愈能力**：bundle 删除后自动重建；`osgid` 看门狗在心跳失联时击杀并重启
  Java（reason code 4 = 心跳连续 6 次失败；自 ARM32 反汇编解出）。
- **未在任何遥测组件中发现用户侧隐私开关**——唯一控制面是平台侧服务端下发配置。

全文统一证据分级：静态证实 / 运行时证实 / 推断 / 尚未验证。范围边界见
[`privacy-audit/LIMITATIONS.zh-CN.md`](privacy-audit/LIMITATIONS.zh-CN.md)，合规讨论见
[`privacy-audit/PRIVACY_CONTROLS.zh-CN.md`](privacy-audit/PRIVACY_CONTROLS.zh-CN.md)。
不含设备标识、凭证、固件二进制或漏洞利用材料。

## 厂商固件分发声明 —— 重要

**本仓库不分发**厂商原始固件、第三方设备 Flash 镜像、设备认证信息或完整专有文件
系统。`firmware/` 目录仅包含**来源说明与 SHA-256 哈希**，供研究者对照合法取得的
镜像复现研究结果。

研究者应只分析自己合法取得且有权分析的固件。参考哈希见
[`firmware/SHA256SUMS.txt`](firmware/SHA256SUMS.txt)。

## 目标设备

| 项目 | 值 |
|---|---|
| 型号 | 中兴 ZXHN F7610M（中国移动版） |
| 静态分析固件 | **V2.3.0P1T10**（社区固件备份） |
| 实测设备 | 另一台运行 V2.3.0P1T11 的同型号设备 |
| SoC | 中兴 ZX279131（经 DTB `zte,ZX279131-spifc` 实锤） |
| CPU | ARM Cortex-A53 / AArch64 |
| Flash | 256 MiB SPI NAND（DTB 显示 Denali 控制器） |
| Bootloader | U-Boot 2016.01-rc3（2022-11-29 编译） |
| 内核 | Linux 4.1.25，Buildroot 2017.05 |

**范围警告**：静态分析结论仅针对 T10 样本验证，**不**推广至 T11 或其他构建版本。

## 漏洞摘要（协调披露尚未完成）

- **类型**：未授权 CoAP 命令注入 → 提权至 root。
- **根因**：设备 OSGi/Java 层网络服务的命令构造缺乏充分过滤；结合设备自身以 root
  运行的配置机制（`sendcmd`），漏洞链最终达成完整 root 执行。
- **影响**：局域网相邻攻击者可在光猫上以 root 执行任意命令。
- **状态**：仅在研究者自有授权设备上分析。厂商协调披露**尚未完成**，因此本仓库
  刻意省略可操作的利用细节（PoC 脚本、精确注入序列）。这些材料已隔离保存，
  待披露流程结束后再议。
- **参见**：[`docs/vulnerability-analysis.md`](docs/vulnerability-analysis.md) 与
  [`docs/mitigation.md`](docs/mitigation.md)。

## 固件架构要点（已验证）

- 内核分区 = 128 KiB 中兴私有头 + 完整 JFFS2 文件系统，JFFS2 同时装有 FIT 内核镜像
  （`0uImage`）和完整 rootfs。kernel1/kernel2 是这份组合镜像的 A/B 双份——并非
  "内核/根文件系统分离"架构。
- `mtd12 == mtd7[0x20000:]`，逐字节相等（已实测）。
- FIT 镜像 `0uImage`：`kernel@A53`（linux, arm64, **gzip**, load/entry 0x80080000）+
  `fdt@131G`。解压后内核 9,568,256 字节，
  SHA-256 `97cb0109a8e330b891290d8164e062df01b0f2b3c169cc5a6454c8e566d7064e`。
- 内核是**纯 gzip，未加密**。U-Boot（mtd1）同样未加密。
- 启动链：flash 0x0 处未命名的一级引导（未深入分析；**不**命名为"BootROM"——
  其来源未知）→ 中兴头 + U-Boot 2016.01-rc3 → 对内核做 RSA/CRC 校验（字符串证据；
  公钥位置待确认）→ FIT boot → Linux。
- 经 IKCONFIG 完整恢复内核配置（86 KB）：
  [`docs/kernel-analysis.md`](docs/kernel-analysis.md)。

## 文档索引

| 文档 | 内容 |
|---|---|
| [privacy-audit/README.zh-CN.md](privacy-audit/README.zh-CN.md) | **隐私与遥测专项审计总览（2026-11-28，双语）**——CMCCDPI / sharedata / AndLink / AppCore / MQTT / WuyouGateway / TR-069+OMCI / 数据流图 / 证据 / 局限性 |
| [privacy-audit/FINAL_REVIEW.zh-CN.md](privacy-audit/FINAL_REVIEW.zh-CN.md) | **最终证据复核**——OSGi ACTIVE/INSTALLED 状态、DNS 三层门控模型、CMCCDPI/AppCore 依赖裁定、表述修正清单 |
| [privacy-audit/REMEDIATION_RESULT.zh-CN.md](privacy-audit/REMEDIATION_RESULT.zh-CN.md) | **隐私处理结果（2026-11-28）**——逐组件只读结果：TR-069 已关闭；CMCCDPI/AndLink 云端无受支持本地开关；主路由与加密 DNS 按本人要求未执行 |
| [docs/vulnerability-analysis.zh-CN.md](docs/vulnerability-analysis.zh-CN.md) | **漏洞分析中文完整版**——漏洞类型、注入链、可复现利用步骤、脱敏利用代码（`coapcli.py` / `ont_audit.py`），仅供自有设备审计 |
| [docs/vulnerability-analysis.md](docs/vulnerability-analysis.md) | 漏洞类型、根因、影响、脱敏证据（英文；省略可操作细节） |
| [docs/firmware-architecture.md](docs/firmware-architecture.md) | 封装：中兴头 → JFFS2 → FIT → gzip；熵值陷阱 |
| [docs/partition-layout.md](docs/partition-layout.md) | 分区表、编程器全片映射 |
| [docs/kernel-analysis.md](docs/kernel-analysis.md) | 内核版本、配置、CVE 适用性注意事项 |
| [docs/boot-chain.md](docs/boot-chain.md) | 启动流程、安全启动机制、信任链 |
| [docs/privacy-analysis.md](docs/privacy-analysis.md) | 运营商远程管理/监控发现（脱敏） |
| [docs/mitigation.md](docs/mitigation.md) | 加固与防御建议 |
| [firmware/README.md](firmware/README.md) | 固件来源、哈希、不再分发声明 |

## 工具

通用只读固件分析脚本（原创）：

- `scripts/fwscan.py` — 固件签名/熵/字符串扫描器
- `scripts/classscan.py` — Java class 常量池扫描器

自有设备审计工具（对应漏洞文档中文完整版；**仅限自有/授权设备**；目标地址经 `ONT_HOST`
传入，脚本内不含任何设备标识）：

- `scripts/coapcli.py` — 极简 CoAP 客户端（仅标准库，GET/POST，支持 IPv4 + IPv6）
- `scripts/ont_audit.py` — 只读审计封装：执行命令、导出配置表、或 `survey` 标准巡检

## 负责任使用声明

全部研究在研究者自有设备或社区共享固件镜像的离线只读分析上完成。本仓库不鼓励
对设备的未授权访问。见 [SECURITY.md](SECURITY.md)。
