# MQTT — 原生 `mqttd` 信令客户端

English version: [MQTT.md](MQTT.md)

## 工件身份

| 项目 | 值 |
|---|---|
| 二进制 | `/bin/mqttd`，59,116 B，ARM32 ELF（自提取 rootfs） |
| 链接库 | `libdb.so`、`libcfapi.so` 族（ZTE 配置框架）、`libhardcode.so`（`CspHardCodeParamGet`）、OpenSSL `libcrypto`（AES） |

## 功能（符号/字符串表，静态证实）

`mqttd` 是**薄 MQTT 信令客户端**。broker 地址**不内置**：

- `GetAuthMqttSvrAddr` / `GetAuthMqttSvrPort` / `GetSrvMqttSvrAddr` / `GetSrvMqttSvrPort` / `SetSrvMqttSvr`——地址在运行时从设备认证/配置框架获取（经 `libdb`/`libcfapi` 调 `devGetDevAuthInfo`、`DevGetDevConf`）。
- 凭证用设备 hardcode 块派生的 AES 密钥保护（`CspHardCodeParamGet`）。
- 行为集：`loginAction` / `logoutAction`（上下线信令）、`ProcUserLog`、`CmDevRestart` / `CmDevSave` 绑定。

## 配置来源

DB 表探测（六个表名：`MqttCfg`、`Mqtt`、`DpiCfg`、`AndLinkCfg`、`CollectCfg`、`ITMS`）**全部返回 not find**——MQTT 配置**不**在设备配置数据库中。来源=设备认证数据（运营商预配置/平台下发）；探测为运行时证实，具体来源机制**尚未验证**。

## 审计期间运行状态

进程存在；观察窗口内设备无 WAN 路由，因此**未建立 broker 连接**（运行时证实的缺席，仅限观察窗口）。

## 数据分类（推断）

信令属设备运维数据（登录/登出/心跳），非用户网络行为数据。未做报文载荷检查。

## 隐私控制

**未找到。** broker 地址来自设备认证框架，无用户侧开关。
