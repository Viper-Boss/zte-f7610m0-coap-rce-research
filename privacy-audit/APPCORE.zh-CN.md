# APPCORE — 插件宿主与 API 分发器

English version: [APPCORE.md](APPCORE.md)

## 工件身份

| 项目 | 值 |
|---|---|
| JAR | `com.chinamobile.smartgateway.appcore.default.jar` — 395,095 B，md5 `3a0971bee1d0…` |
| Manifest | `Bundle-Version: 3.0.2`，`Bundle-Vendor: hy`（和家亲），内嵌 `plugin-tool-2.0.jar` |
| 变体 | `appcore.nowifi.jar`（439,704 B） |

## 功能（静态证实）

`PluginHandOutService`（servlet）按 URL 前缀分发：

| 端点 | 行为 |
|---|---|
| `appcore/apiFunction` | 通用 API 函数调用 |
| `appcore/carefreeData` | 接收 `safeData` JSON（内存暂存） |
| `appcore/pluginVersion` | **插件版本上报**——POST `/device/plugin/report/info/<版本>/<网关MAC大写>/<…>` |
| `appcore/testunit` | 测试单元 |

**外部插件源**（静态证实）：`https://hz.extplugin.komect.com:443`（杭州·和家亲扩展插件服务器，`util/a/a.java`）。另有 `wap.zj.10086.cn`、`www.10086.cn` 白名单常量（`util/a/b.java`）。

## 数据处理

- **无独立采集逻辑**：反编译树中 0 处 `ProcessBuilder`/`Runtime.exec`；无抓包/统计类（缺席证据，静态证实）。
- 对外数据：插件版本 + **网关 MAC 地址**（版本上报时）——静态证实，证据为 `StringUtil.deleteMacSemicolon(StaticVariable.getGatewayMac()).toUpperCase()`。
- 本地存储：仅内存。

## OSGi 角色与依赖

Import-Package（静态证实）：accessservices / addressservices / commservices / lanservices / mangement / transferservices + OSGi cm/http/event + servlet——纯**消费者**，只调用 ZTE 服务接口。

组件关系：
- **AndLink**：插件命令的路由目的地之一（推断）。
- **WuyouGateway**：作为插件运行在本宿主框架内（自 plugin-tool 机制推断）。
- **CMCCDPI / mqttd**：未发现直接调用关系（推断）。

## 停用影响

配套 App 的插件功能（远程管理、测速单元、插件上报）会停止；基础连接不受影响（推断）。

## 隐私要点

唯一外发标识是插件版本上报中的**网关 MAC**。频率低（版本变更 / 平台查询时——推断）。未找到用户侧"关闭插件框架"开关。
