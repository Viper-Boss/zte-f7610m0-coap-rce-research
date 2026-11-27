# EVIDENCE — Artifacts, Hashes, Redacted Excerpts

中文版本：[EVIDENCE.zh-CN.md](EVIDENCE.zh-CN.md)

## Method

- Decompiler: **CFR 0.152** on portable **Temurin JRE 17.0.21.1+2**.
- Disassembler: **Capstone** (ARM32 mode) + **pyelftools** for ELF section mapping.
- Hashes below were computed over files **extracted from the researcher's own copy** of
  firmware V2.3.0P1T10. The firmware image itself is **not distributed** in this
  repository (see `firmware/SHA256SUMS.txt` for image-level hashes).

## Artifact inventory

| Artifact | Size (B) | MD5 (first 12) | Source |
|---|---|---|---|
| `com.chinamobile.smartgateway.cmccdpi.default.jar` | 1,597,035 | `8f25bc849246` | osgi_img2/bundle |
| `com.chinamobile.smartgateway.cmccdpi.Guangdong.jar` | 1,603,401 | `e66a88ee2c56` | osgi_img2/bundle |
| `com.chinamobile.smartgateway.andlink.default.jar` | 811,423 | `c582eaa9033e` | osgi_img2/bundle |
| `com.chinamobile.smartgateway.andlink.Jiangsu.jar` | 1,105,447 | `2f70ab886630` | osgi_img2/bundle |
| `com.chinamobile.smartgateway.andlink.nowifi.jar` | 821,517 | `09642a080485` | osgi_img2/bundle |
| `com.chinamobile.smartgateway.appcore.default.jar` | 395,095 | `3a0971bee1d0` | osgi_img2/bundle |
| `com.chinamobile.smartgateway.appcore.nowifi.jar` | 439,704 | `927adff95726` | osgi_img2/bundle |
| `com.cmcc.wuyougateway.Neimeng_…_Shanxi.jar` (incl. Zhejiang) | 309 classes | — | osgi_img2/bundle |
| `com.chinamobile.cmiot.sharedata.provider.Jiangsu.jar` | 59 classes | — | osgi_img2/bundle |
| `/bin/mqttd` (from rootfs) | 59,116 | — | mtd12/bin |
| `/bin/osgid` (from rootfs) | ARM32 ELF, .text @ VA 0x16010 | — | mtd12/bin |

## Key class-name evidence

| Claim | Class / symbol |
|---|---|
| cmccdpi reporting client | `com.chinamobile.smartgateway.dpi.o.f` (endpoints), `dpi.o.e` (province table), `dpi.o.g` (periodic) |
| DNS mirror + parser | `dpi.i.d` (mirror rule, `b.a(string,"53","ALL","UDP",…,50000)`), `dpi.i.r` (`qname`), `dpi.i.q` (`dnsWarningInfo`) |
| packet header parser | `dpi.networkparser.c` (IPv4 header offsets 9/12/16) |
| report encryption | `dpi.secretKeyNegotiation.{AES_CBC,AES_ECB,a,b,c}` |
| platform switches | `dpi.d.c.a` (`deviceStatusEnable`, …), `dpi.d.c.e` (`tcpConnectInfoEnable`, `httpConnectInfoEnable`, `dnsInfoEnable`) |
| AndLink command dispatcher | `com.chinamobile.smartgateway.andlink.d.c` (`file/log` upload branch) |
| AndLink cloud client | `com.chinamobile.smartgateway.andlink.f.{a.a,f.k,f.n}` (`komect.com` URLs) |
| AppCore dispatcher | `com.chinamobile.smartgateway.appcore.service.PluginHandOutService` |
| gateway MAC in report | `StringUtil.deleteMacSemicolon(StaticVariable.getGatewayMac()).toUpperCase()` |
| sharedata defaults | `com.chinamobile.cmiot.sharedata.provider.common.Config` (`POSTONOFF="off"`, `POSTDISORDERDATAURL=""`) |
| sharedata capture | `PacketShark.DNSParser`, `common.DNSQueue`, `sche.AnalysisDNSThread`, `sche.DeviceInfoMonitorThread` |
| Java watchdog | `/bin/osgid`: `MonitorJavaPro`, `killJava` @ VA 0x4e320, format string `[restartJava]: reason code %d` @ VA 0x5d411 |

## Redacted code excerpts (structure-preserving, non-operational)

### cmccdpi mirror-rule request (`dpi/i/d.java`)

```java
// mirror ALL UDP port-53 traffic for DNS quality analysis
int rc = mirrorApi.a(String host, "53", "ALL", "UDP", String outIfc, "127.0.0.1", 50000);
if (rc < 0) log("add UDP mirror rule failure!!! the return is: " + rc);
```

### DNS parser domain cache cap (`dpi/i/r.java`)

```java
if (!cache.containsKey(domain)) {
    if (cache.size() < this.maxEntries)      // maxEntries = 50
        cache.put(domain, new DnsStat());
    else
        log("there is more than 50 domains, ignore this one");
}
```

### platform switch defaults (`dpi/d/c/a.java`)

```java
this.a = json.isNull("deviceStatusEnable")  ? true : bool(json, "deviceStatusEnable");
this.b = json.isNull("wanTrafficDataEnable")? true : bool(json, "wanTrafficDataEnable");
this.f = json.isNull("WLANNeighborEnable")  ? false: bool(json, "WLANNeighborEnable");
```

### watchdog kill-and-restart (`osgid`, reconstructed from ARM32 disassembly)

```
killJava(reason):
    trace.log += "[restartJava]: reason code %d\n" % reason
    system("echo 999 > /proc/<javapid>/oom_score_adj")
    for i in 0..9: system("kill -9 <javapid>")
    sleep(500 ms); restart java
# reason 2: memory over limit after drop_caches (MonitorJavaPro)
# reason 4: heartbeat (ASEND msg 0x1219) failed 6 consecutive times
```

## Runtime observation set (read-only, own device)

- `ps` / `netstat -an` snapshots: java holding UDP 5683 (IPv6-bound) and TCP 8080/5080/9278;
  zero external connections; no WAN route.
- `/usr/plugin/trace.log`: exactly 15 lines, all `[restartJava]: reason code 4`;
  no new lines during a ~56-minute uptime window.
- Config table reads (`sendcmd 1 DB p …`): TR-069 disabled state as documented in
  [TR069_OMCI.md](TR069_OMCI.md).
- No exploitation, injection, or configuration change was performed during this audit.

## Redaction policy

All device identifiers (MAC, SN, ACS credentials, tokens, account names), and any
device-specific backup content, are excluded from this repository. Server addresses
quoted are firmware constants; REST paths are protocol documentation, not exploit
material.
