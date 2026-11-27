# ANDLINK — 智慧家庭命令面与云客户端

English version: [ANDLINK.md](ANDLINK.md)

## 工件身份

| 项目 | 值 |
|---|---|
| JAR | `com.chinamobile.smartgateway.andlink.default.jar` — 811,423 B，md5 `c582eaa9033e…` |
| Manifest | `Bundle-Version: 2.3`，`Bundle-Vendor: CMCC`，导出 `HomNetworkingDeviceMgnService` |
| 内嵌库 | californium-core（CoAP）、paho.client.mqttv3（MQTT 客户端库）、org.json |
| 变体 | `andlink.Jiangsu.jar`（1.1 MB）、`andlink.nowifi.jar`（v2.5.0） |

## 本地（局域网）功能——静态证实

1. **CoAP 服务**（设备 UDP 5683 的共同持有者）：AP 组网管理端点——`coap://<ap-ip>:5683/apdevice/query/ApConfigInfo`、`/apdevice/control/WiFiParameterSync`、`/device/command/file`。目标是**子 AP / 扩展器**，即 AndLink 组网管理面。
2. **HTTP 命令分发器**（`andlink/d/c.java`）：本地端点 `/gw/status`（在线状态 JSON）、`/gw/debug*`、`/gw/bundleversion`、`file/log`（日志上传指令）、`/<deviceId>/<commandType>`（命令路由，如 `Rebind`）。
3. 命令处理器路由到 OSGi 服务（设备配置、组网状态）。

## 云端交互——静态证实

| 端点 | 用途 | 触发方式 |
|---|---|---|
| `https://open.home.komect.com/{espapi,apistg}/m2m/rest/device`（备用 `http://112.13.96.205:18090/...`） | 向中国移动 AndLink 云（`komect` = 和家亲域）**注册 M2M 设备** | 注册 / App 绑定流程 |
| `http://cfg.hsop.komect.com/apmsconfig.json`（调试备用 `http://112.13.96.205:5080/andfiles/conf/apmsconfig.json`） | 远程**配置拉取**（apms = AP 管理系统） | 启动 / 周期 |
| 同主机 `bundle-andlink.json` | AndLink bundle 配置 | 启动 |
| `http://112.13.96.205:5080/andfiles/log` | **日志上传** | **仅在收到 `file/log` 指令时**（`d/c.java:211`） |

## 数据范围

- 组网设备清单与在线状态（`apmsOnlineStatus`）——组网管理必需（静态证实字段）。
- 设备注册数据：deviceId、型号、固件（标准 AndLink M2M 字段——自端点语义推断）。
- 反编译树中未发现浏览历史或流量内容采集（缺席证据，静态证实）。
- 日志**不会周期性自动上传**（静态证实：上传分支位于 `file/log` 指令处理器内）。

## 隐私控制

- 用户侧开关：**未找到**。
- 平台侧：`apmsconfig.json` 远程配置控制 apms 功能范围（推断）。
- 附注（安全问题，非隐私）：反编译处理器中若干调试端点（`gw/debug`）未见认证逻辑；本审计不展开评估。

## 停用影响

组网管理 / 配套 App 控制会失效；基础上网不受影响（自服务边界推断）。
