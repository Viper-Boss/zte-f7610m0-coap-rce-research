# 证据 — 工件、哈希、脱敏摘录

English version: [EVIDENCE.md](EVIDENCE.md)

## 方法

- 反编译器：便携 **Temurin JRE 17.0.21.1+2** 上的 **CFR 0.152**。
- 反汇编器：**Capstone**（ARM32 模式）+ **pyelftools**（ELF 节区映射）。
- 以下哈希均对**研究者自持固件副本** V2.3.0P1T10 中提取的文件计算。固件镜像本身**不在本仓库分发**（镜像级哈希见 `firmware/SHA256SUMS.txt`）。

## 工件清单

| 工件 | 大小 (B) | MD5（前 12 位） | 来源 |
|---|---|---|---|
| `com.chinamobile.smartgateway.cmccdpi.default.jar` | 1,597,035 | `8f25bc849246` | osgi_img2/bundle |
| `com.chinamobile.smartgateway.cmccdpi.Guangdong.jar` | 1,603,401 | `e66a88ee2c56` | osgi_img2/bundle |
| `com.chinamobile.smartgateway.andlink.default.jar` | 811,423 | `c582eaa9033e` | osgi_img2/bundle |
| `com.chinamobile.smartgateway.andlink.Jiangsu.jar` | 1,105,447 | `2f70ab886630` | osgi_img2/bundle |
| `com.chinamobile.smartgateway.andlink.nowifi.jar` | 821,517 | `09642a080485` | osgi_img2/bundle |
| `com.chinamobile.smartgateway.appcore.default.jar` | 395,095 | `3a0971bee1d0` | osgi_img2/bundle |
| `com.chinamobile.smartgateway.appcore.nowifi.jar` | 439,704 | `927adff95726` | osgi_img2/bundle |
| `com.cmcc.wuyougateway.Neimeng_…_Shanxi.jar`（含浙江） | 309 类 | — | osgi_img2/bundle |
| `com.chinamobile.cmiot.sharedata.provider.Jiangsu.jar` | 59 类 | — | osgi_img2/bundle |
| `/bin/mqttd`（rootfs 提取） | 59,116 | — | mtd12/bin |
| `/bin/osgid`（rootfs 提取） | ARM32 ELF，.text @ VA 0x16010 | — | mtd12/bin |

## 关键类名证据

| 论断 | 类 / 符号 |
|---|---|
| cmccdpi 上报客户端 | `com.chinamobile.smartgateway.dpi.o.f`（端点）、`dpi.o.e`（省表）、`dpi.o.g`（周期） |
| DNS 镜像 + 解析 | `dpi.i.d`（镜像规则，`b.a(string,"53","ALL","UDP",…,50000)`）、`dpi.i.r`（`qname`）、`dpi.i.q`（`dnsWarningInfo`） |
| 包头解析器 | `dpi.networkparser.c`（IPv4 头偏移 9/12/16） |
| 上报加密 | `dpi.secretKeyNegotiation.{AES_CBC,AES_ECB,a,b,c}` |
| 平台开关 | `dpi.d.c.a`（`deviceStatusEnable` 等）、`dpi.d.c.e`（`tcpConnectInfoEnable`、`httpConnectInfoEnable`、`dnsInfoEnable`） |
| AndLink 命令分发 | `com.chinamobile.smartgateway.andlink.d.c`（`file/log` 上传分支） |
| AndLink 云客户端 | `com.chinamobile.smartgateway.andlink.f.{a.a,f.k,f.n}`（`komect.com` URL） |
| AppCore 分发器 | `com.chinamobile.smartgateway.appcore.service.PluginHandOutService` |
| 报告中的网关 MAC | `StringUtil.deleteMacSemicolon(StaticVariable.getGatewayMac()).toUpperCase()` |
| sharedata 默认值 | `com.chinamobile.cmiot.sharedata.provider.common.Config`（`POSTONOFF="off"`、`POSTDISORDERDATAURL=""`） |
| sharedata 抓包 | `PacketShark.DNSParser`、`common.DNSQueue`、`sche.AnalysisDNSThread`、`sche.DeviceInfoMonitorThread` |
| Java 看门狗 | `/bin/osgid`：`MonitorJavaPro`、`killJava` @ VA 0x4e320、格式串 `[restartJava]: reason code %d` @ VA 0x5d411 |

## 脱敏代码摘录（保留结构，非可操作代码）

### cmccdpi 镜像规则申请（`dpi/i/d.java`）

```java
// 镜像全部 UDP 53 端口流量用于 DNS 质量分析
int rc = mirrorApi.a(String host, "53", "ALL", "UDP", String outIfc, "127.0.0.1", 50000);
if (rc < 0) log("add UDP mirror rule failure!!! the return is: " + rc);
```

### DNS 解析器域名缓存上限（`dpi/i/r.java`）

```java
if (!cache.containsKey(domain)) {
    if (cache.size() < this.maxEntries)      // maxEntries = 50
        cache.put(domain, new DnsStat());
    else
        log("there is more than 50 domains, ignore this one");
}
```

### 平台开关默认值（`dpi/d/c/a.java`）

```java
this.a = json.isNull("deviceStatusEnable")  ? true : bool(json, "deviceStatusEnable");
this.b = json.isNull("wanTrafficDataEnable")? true : bool(json, "wanTrafficDataEnable");
this.f = json.isNull("WLANNeighborEnable")  ? false: bool(json, "WLANNeighborEnable");
```

### 看门狗击杀并重启（`osgid`，自 ARM32 反汇编重建）

```
killJava(reason):
    trace.log += "[restartJava]: reason code %d\n" % reason
    system("echo 999 > /proc/<javapid>/oom_score_adj")
    for i in 0..9: system("kill -9 <javapid>")
    sleep(500 ms); 重启 java
# reason 2：drop_caches 后内存仍超限（MonitorJavaPro）
# reason 4：心跳（ASEND 消息 0x1219）连续 6 次失败
```

## 运行时观察集（只读，自有设备）

- `ps` / `netstat -an` 快照：java 持有 UDP 5683（仅 IPv6 绑定）与 TCP 8080/5080/9278；零外部连接；无 WAN 路由。
- `/usr/plugin/trace.log`：恰好 15 行，全部为 `[restartJava]: reason code 4`；约 56 分钟 uptime 窗口内无新增。
- 配置表读取（`sendcmd 1 DB p …`）：TR-069 关闭态，见 [TR069_OMCI.md](TR069_OMCI.md)。
- 本审计期间未执行任何漏洞利用、注入或配置修改。

## 脱敏策略

所有设备标识（MAC、SN、ACS 凭证、token、账号名）及任何设备专属备份内容均不入本仓库。引用的服务器地址是固件常量；REST 路径是协议文档，非漏洞利用材料。
