# 隐私处理结果 — F7610M0

属于 [F7610M0 CoAP 研究仓库](../README_CN.md)（[英文首页](../README.md)）。
在本人的设备上做只读复核，时间 2026-11-28 04:13–04:20 GMT+8。

[English](REMEDIATION_RESULT.md)

> **核心结论**：本设备上**不存在厂商支持的、用户可达的正式开关**来关闭非必要采集功能。
> 未修改任何配置、二进制、数据库字段、bundle 或进程。凡未独立验证的一律不报"已关闭"。
> 本文是结果记录，不是新的分析报告。

## 0. 范围与纪律

- 会话：`root` telnet（`uid=0`），**全程只读**。未重启、未改文件/权限、未写闪存、
  未改看门狗、未改 bundle/进程、未改 A/B 槽。
- **按本人明确要求未执行**：加密 DNS（DoH/DoT）；以及**对本人自有主路由的任何操作**
  （不登录、不读取、不写入）。
- 下文所有值均已脱敏（去除凭证、WiFi、设备 MAC/SN）。

## 1. 执行前状态（只读确认）

| 项目 | 观测值 |
|---|---|
| Root | 可用（`uid=0 gid=0`） |
| 内核构建 | 2022-11-29，uptime ≈ 5378 秒 |
| TR-069 | `Tr069Enable=0`、`PeriodicInformEnable=0`、ACS=`127.0.0.1:9`、`ConnectionRequestURL=""`；TR069 WANC 行 `Enable=0/Status=0` |
| 路由 | 仅 `br0 192.168.1.0/24`；**无默认路由**（IPv4/IPv6） |
| Java 看门狗 | `trace.log` = 15 条 `reason code 4`，**本轮无新增** |
| OSGi bundle | andlink(13)/cmccdpi(14)/appcore(15) 均 `state=32`（ACTIVE）、level 2 |
| 外联 | 唯一 TCP ESTABLISHED 是本人 telnet；IPv6 仅 8080/5080/9278 LISTEN（osgi） |
| CMCCDPI 数据目录 | 空 `blacklist` + `temp` 软链，无落盘缓存 |
| 上网 | `ping 223.5.5.5` 3/3 通，约 7 ms —— 正常 |

## 2. 逐组件结果

图例：**已关闭**=已关且已验证 · **已降低暴露**=已部分受限 · **未关闭**=无受支持的本地开关 ·
**无需处理**=未加载或属基础组件 · **无法验证**=需账号/运营商侧权限。

| 组件 | 修改前状态 | 实际执行的操作 | 修改后状态 | 验证 | 分类 | 剩余风险 |
|---|---|---|---|---|---|---|
| TR-069 | 三重关闭（已持久化） | 仅只读复核；**未修改** | 不变 | 重读 MgtServer + WANC 表 | **已关闭**（此前完成，本轮确认） | OMCI 通道仍独立存在 |
| CMCCDPI — DNS / 流量镜像 / 终端 / WLAN 邻区 / 网络质量 / 周期+实时上报 | bundle ACTIVE；采集开关仅在平台下发的 java 内存中 | 查 DB 表（`DpiCfg` 等 → 不存在）、本地配置（无）、Web 页面（无）；**无受支持开关 → 未修改** | 不变 | `table(...) not find`；`bundle14/data/` 空；无 WAN socket | **未关闭**（无受支持入口） | 若恢复路由，平台可开启采集 |
| AndLink | bundle ACTIVE；`diagnosable=0`、`encryptToPlatm=0`、`IfEncrypt=0`（既有值） | 只读检查 `config.properties`；云端解绑需账号侧 | 不变 | 值已确认；文件为 bundle 私有、平台同步 | **已降低暴露**（诊断已关）+ **无法验证**（云端绑定） | 云/DMP 绑定在账号侧，由本人决定 |
| AppCore | bundle ACTIVE；插件宿主 | 无正式遥测开关，属基础框架 → **未修改** | 不变 | `bundle.info state=32` | **无需处理** | 插件版本上报携带网关 MAC |
| MQTT（`mqttd`） | 运行中；运维信令客户端 | 无正式开关，属运维基础 → **未修改** | 不变 | 无 WAN 连接 | **无需处理** | broker 地址由设备认证框架下发 |
| sharedata | 未加载 | 无 | 不变 | 无 bdl 软链 | **无需处理** | 若平台下发可能激活 |
| WuyouGateway | 断链、未加载 | 无 | 不变 | 无 bundle 条目 | **无需处理** | — |
| OMCI / osgid / cspd / Felix | 运行中 | 保留 | 不变 | `ps` | **无需处理** | 接入与稳定所必需 |
| 自有主路由 | — | **按要求未触碰**（含不做加密 DNS） | — | — | **未执行**（本人排除） | 无法远程代为评估 |
| 加密 DNS（DoH/DoT） | — | **按要求未执行** | — | — | **未执行**（本人排除） | — |

## 3. 分类统计

- **已关闭**：1 项（TR-069 —— 此前已禁用，本轮再次确认）
- **已降低暴露**：1 项（AndLink 诊断已关 —— 既有状态，非本轮改动）
- **未关闭**：1 项（CMCCDPI 采集集合 —— 无受支持的本地开关）
- **无需处理**：8 项（AppCore、MQTT、sharedata、WuyouGateway、OMCI、osgid、cspd、Felix）
- **无法验证**：1 项（AndLink 云端/账号绑定 —— 账号侧）
- **未执行（本人排除）**：2 项（自有主路由、加密 DNS）

## 4. 唯一合法的剩余控制面

CMCCDPI 采集与 AndLink 云端绑定**无法在本地关闭**，必须由运营商/账号侧处理：

1. 联系运营商（10086 / 营业厅）要求关闭省级"软探针"/DPI 网络质量采集业务
   （`dnsInfoEnable`、`subDeviceInfoEnable`、`wanTrafficDataEnable` 等）。
2. 如不使用 AndLink 智能家庭业务，在和家亲 App 解绑网关或退订智能家庭业务 —— 属**账号侧**操作，由本人决定。
3. 保持 TR-069 关闭；在未重新审计采集状态前，不要恢复路由模式。

## 5. 稳定性与验证

- 上网：正常（见第 1 节）。管理访问：root telnet 仍可用。
- Java 进程在跑；看门狗日志稳定在 15 条（无新重启）。
- 设备**未重启**，未写入任何配置，备份保留。

*底层证据与控制能力讨论见 [FINAL_REVIEW.md](FINAL_REVIEW.md) 与 [PRIVACY_CONTROLS.md](PRIVACY_CONTROLS.md)。*
