# SHAREDATA — cmiot Data-Sharing Bundle (DNS capture + DHCP fingerprint)

中文版本：[SHAREDATA.zh-CN.md](SHAREDATA.zh-CN.md)

## Artifact identity

| Item | Value |
|---|---|
| JAR | `com.chinamobile.cmiot.sharedata.provider.Jiangsu.jar` |
| Size / MD5 | (see [EVIDENCE.md](EVIDENCE.md)) |
| Manifest | `Bundle-Version: 1.6.2`, vendor class prefix `com.chinamobile.cmiot`, activator `SharedataActivator` |
| Bundled lib | `lib/jpcap.jar` (Java packet-capture library) |
| Variant note | This is the **Jiangsu** variant shipped in the firmware. Whether a Zhejiang-device loads it: **unverified** |

## Collection code (static-confirmed)

- `PacketShark/DNSParser.java` + `common/DNSQueue.java` + `common/DNSData.java` +
  `sche/AnalysisDNSThread.java` — DNS packet parsing with a queued upload model.
- `sche/DeviceInfoMonitorThread.java` — device-information monitoring thread.
- JSON fields observed: `DhcpOption`, `DhcpName`, `Class`, `MacAddr`, `sourceIp`,
  `textualData`, `DeviceName`, `ConnectInterface`, events `LAN_DEV_ONLINE` /
  `LAN_DEV_OFFLINE`, `ONLINE`/`OFFLINE`, `Result`.

**DHCP-fingerprint meaning**: `DhcpOption` (notably option 60 vendor class) allows
terminal-device model/vendor identification from DHCP traffic.

## Default state (static-confirmed, `common/Config.java`)

```
POSTONOFF = "off"           // upload master switch
POSTDISORDERDATAURL = ""    // upload URL, empty by default
POST_RECEIVE_TIME = 86400000       // 24 h cycle constant
POST_RECEIVE_INTERVAL_TIME = 1200000  // 20 min cycle constant
```

So in its shipped state the bundle has **no upload destination configured**. The
`POSTONOFF` flag is a **platform-side** switch (server-pushed config); no user-facing
control was found.

## Evidence caveats

- Code presence proves capability, not activity: we have **no runtime evidence** that
  this bundle is loaded or that it ever captured packets on the audited device.
- The Jiangsu marker suggests provincial provisioning; behavior on other provinces'
  variants may differ (**unverified**).
