# 最终复核 — OSGi 状态、证据裁定与表述修正

英文版本：[FINAL_REVIEW.md](FINAL_REVIEW.md)

复核日期：2026-11-28。方法：只读设备检查（root 会话）+ 离线反编译 / OSGi MANIFEST
核查。未修改任何配置、文件、权限、进程或插件；未禁用看门狗；未伪造平台配置；未重启设备。

> 分级：**已证实**=设备实测或直接代码证据；**高可信推断**=证据一致但缺运行时确认；
> **尚未验证**=证据不足；**矛盾已裁定**=此前冲突结论已用证据裁定。

## 1. OSGi 生命周期：INSTALLED 与 ACTIVE 与业务执行

证据：`bundlecache/bundleN/bundle.info` 第 3 字段为 OSGi bundle 状态
（2=INSTALLED，4=RESOLVED，8=STARTING，32=ACTIVE），第 4 字段为 start level。

| Bundle | 状态字段 | 生命周期 | 业务执行 |
|---|---|---|---|
| andlink (id 13) | `32` / level 2 | **ACTIVE—已证实** | 部分运行：UDP/5683（仅 IPv6）+ TCP 8080/5080/9278；有 config.properties |
| cmccdpi (id 14) | `32` / level 2 | **ACTIVE—已证实** | 在跑，但采集门控不可观测——**尚未验证** |
| appcore (id 15) | `32` / level 2 | **ACTIVE—已证实** | 框架/HTTP 服务在跑 |
| zte.security (id 8) | `2` / level 1 | **INSTALLED—已证实** | 未激活 |
| WuyouGateway | 无 bundle 条目 | **不存在—已证实** | 断链；无运行实例 |
| sharedata.provider | 无 bundle 条目 | **不存在—已证实** | jar 在目录中但无激活链接 |

**ACTIVE ≠ 正在采集。** 平台下发的开关值只存在于 Java 堆内存中，只读方式无法读取；
`bundle14/data/` 只有一个空的 `blacklist`。不能仅凭 ACTIVE 断言"正在上传"。

## 2. CMCCDPI 依赖关系裁定

**裁定：此前 `03_appcore_dependency_analysis` 的"独立 bundle"结论正确；`07` 的
"AppCore 是 CMCCDPI 宿主"结论错误。**

OSGi MANIFEST `Import-Package` 证据：

- CMCCDPI import `accessservices, addressservices, commservices, lanservices,
  mangement, transferservices, voipservices, osgi.framework/cm/log`——**无 appcore 包**。
- AppCore import `accessservices, addressservices, commservices, lanservices,
  mangement, transferservices, osgi.http/servlet/tracker`——无 cmccdpi 包。
- 两者都依赖 `com.chinamobile.smartgateway` 核心 bundle（id 16/17）获取共享服务；
  CMCCDPI 的 Activator 中唯一的 service lookup 是 `DeviceSecretInfoQueryService`，与
  AppCore 无关。

正确结论：CMCCDPI 与 AppCore 是**并列的独立 bundle**；AppCore 是插件 HTTP/API 分发器，
不是 CMCCDPI 的宿主。停止 AppCore 不会让 CMCCDPI 这个 bundle 停止，但会破坏插件分发功能。

## 3. DNS 采集：三层门控模型（细化 [CMCCDPI.zh-CN.md](CMCCDPI.zh-CN.md)）

1. **总开关** `r.b`（`setDnsMonitor`），默认 **false**（`dpi/i/r.java`）。
2. **平台 `serviceConfig[]`**：以 `serviceAddress` 为键，按服务 `dnsInfoEnable=="TRUE"`
   门控（`dpi/d/c/e.java`）；`serviceNumber==0` 清空状态。
3. **限时镜像任务**：平台下发 `taskID` + `domain/srcMac/destIP/destPort` +
   `maxTime`（限制在 15–120 秒），到期自动撤销（`dpi/i/b.java`）。

DNS 解析（`qname`、报文 ID、解析器 IP、≤50 条缓存）只在这三层门控打开时发生。此前
"下发 UDP/53 全量镜像规则"的简化表述已在本仓库修正。

**运行时说明**：被审计设备上 Java 进程不持有 IPv4 抓包 socket（IPv4 raw socket 属于
`cspd`）；镜像服务通过 OSGi 服务调用触发，因此仅凭 socket 检查既不能证实也不能否定
抓包。设备上 DNS 采集是否实际发生——**尚未验证**。

## 4. 通信状态——不止看 TCP ESTABLISHED

- **IPv4**：仅 `br0` 一条路由，**无默认路由**；5 个 LISTEN + 1 个 ESTABLISHED（研究者
  本人经上游 NAT 的授权会话）。UDP 53/67/137/138 为本地服务；IPv4 raw 255 属于 `cspd`。
- **IPv6**：5 个 LISTEN，其中 3 个属 uid 58327（osgi）：8080/5080/9278；UDP/5683 仅绑
  IPv6 wildcard；br0 上只有 link-local `fe80::/64`，**无全局 IPv6 路由**。
- **管理面**：`gpon_omci` 在 GPON 层活跃（netstat 不可观测）；`tr069d` 为空壳，全部
  TR-069 开关已关闭。

严谨表述：观察窗口内**不存在 IP 层出网路径**（已证实）。非 IP 的 OMCI 管理流量内容
**尚未验证**；一般意义上不能仅凭 TCP ESTABLISHED 数量证明"零上传"。

## 5. Java 看门狗 — reason code 区分

- reason **2** = 内存超限（`g_mem_limit_high/low` → drop_caches → killJava(2)）。
- reason **4** = 心跳失联：`MonitorJavaPro` ASEND 心跳（0x1219）连续 6 次失败 →
  `killJava(4)`（oom_score_adj 999 + 多次 `kill -9`）。
- trace.log 的 15 条**全部是 reason 4，无 reason 2**（已证实）→ 这些事件可排除内存超限。
- 此前将 reason 4 与历史 `chmod 444` 关联的推测**降级为尚未验证**：机制链成立，但
  文件系统 mtime 为 1970，无时间戳证据将事件与该修改关联。
- 复核窗口内无新增（uptime 4908s，日志仍 15 行）→ 非持续性故障。

## 6. 本仓库已应用的表述修正

| 此前表述 | 修正为 | 依据 |
|---|---|---|
| "UDP/53 全量镜像规则"（CMCCDPI） | 平台任务驱动、限时、带目标过滤的镜像 + 三层门控 | `i/b.java`、`d/c/c.java`、`i/r.java` |
| "AppCore 是 CMCCDPI 宿主"（07） | 独立 bundle，共享核心依赖 | MANIFEST Import-Package |
| "隐私暴露为零"（06） | "观察窗口内无 IP 层出网路径"；非 IP 通道未验证 | 本复核 §4 |
| "WuyouGateway 依赖 AppCore 宿主"（04） | 组件未加载；运行时不适用该依赖 | 断链、无 bundle 条目 |
| "reason4 与 chmod 444 关联"（05） | 尚未验证（无时间戳） | trace.log mtime 1970 |

## 7. 持续成立的结论

- **已证实**：DNS 域名采集**能力**存在且有明确上报路径；未找到用户侧隐私开关；
  被审计设备上不存在 IP 层出网路径；TR-069 保持三重关闭并跨重启持久。
- **尚未验证**：DNS 域名 / 终端清单 / 质量统计是否实际采集或上报；平台下发开关值；
  OMCI 报文内容；用户账号侧 AndLink 绑定状态。
- 准确表述：*代码具备 DNS 域名采集能力与明确的上报路径设计；被审计设备上未观测到
  实际采集/上报，也无出网路径；开关由平台控制，未找到用户侧关闭入口。*
