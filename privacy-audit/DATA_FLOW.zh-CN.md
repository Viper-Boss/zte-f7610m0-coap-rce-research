# 数据流 — 端到端视图

English version: [DATA_FLOW.md](DATA_FLOW.md)

以下全部流程均由**静态代码分析**重建；审计窗口内设备无 WAN 路由，这些流程在受审设备
上的**运行时执行未被观察**（见 [LIMITATIONS.md](LIMITATIONS.md)）。

## 1. 平台上报流程（CMCCDPI）

```mermaid
flowchart TB
    subgraph COLLECT["采集 (静态证实代码)"]
        D1["设备信息<br/>(型号/固件/CPU/RAM/PON)"]
        D2["WAN 流量与质量统计"]
        D3["局域网终端清单<br/>MAC · IP · 名称 · 类型 · 速率"]
        D4["DNS 指标 (UDP53 镜像)<br/>按域时延, 缓存≤50"]
        D5["拨测结果<br/>(ping/traceroute/http 上下行)"]
    end
    subgraph PIPE["上报管线"]
        J["JSON 构建<br/>(bootmessage / realtime /<br/>alarm / periodicmessage)"]
        K["AES 密钥协商<br/>(secretKeyNegotiation, CBC/ECB)"]
        T["30 秒环境监控<br/>按 CPU 分级撤规则"]
    end
    COLLECT --> J --> K
    T -.->|门控| J
    K --> S["省级服务器表<br/>(如 ZHJ → 112.13.167.152:19081<br/>+ 2 个 CDN 备份)"]
    S --> P["省级软探针平台"]
    style S fill:#fff3cd,stroke:#b58900
    style P fill:#fff3cd,stroke:#b58900
```

## 2. 智慧家庭 / App 命令流（用户面）

```mermaid
flowchart LR
    APP["配套 App"] -->|"M2M 注册<br/>(open.home.komect.com)"| CLOUD["AndLink 云"]
    CLOUD -->|"命令"| AL["AndLink bundle<br/>(HTTP/CoAP 分发)"]
    AL --> AC["AppCore 分发器"]
    AC --> WY["WuyouGateway<br/>(限速/重启/重置)"]
    AC --> PUG["其他插件"]
    AL --> AP["子 AP<br/>(coap://…:5683/apdevice/…)"]
    style APP fill:#f6f8fa,stroke:#8c959f
```

## 3. Java 看门狗（osgid）

```mermaid
flowchart LR
    W["MonitorJavaPro (osgid)<br/>心跳 ASEND 0x1219"] -->|"正常"| RUN["java 运行时"]
    W -->|"连续 6 次失败"| P4["panic 日志<br/>reason code 4"]
    W -->|"内存超限<br/>(drop_caches 后仍超)"| P2["reason code 2"]
    P4 & P2 --> KILL["oom_score_adj=999<br/>kill -9 ×10<br/>重启 java"]
    KILL --> RUN
    style KILL fill:#f8d7da,stroke:#dc3545
```

## 4. 隐私控制能力对照图

```mermaid
flowchart LR
    subgraph COMPONENTS["组件"]
        C1["CMCCDPI"]
        C2["sharedata"]
        C3["AndLink"]
        C4["AppCore"]
        C5["mqttd"]
    end
    subgraph CONTROLS["控制面"]
        U["用户侧开关"]
        S["平台侧配置"]
        N["网络位置<br/>(无 WAN 路由)"]
    end
    C1 -.->|"未找到"| U
    C2 -.->|"未找到"| U
    C3 -.->|"未找到"| U
    C4 -.->|"未找到"| U
    C5 -.->|"未找到"| U
    C1 -->|"Enable 开关, serviceConfig"| S
    C2 -->|"POSTONOFF (默认 off)"| S
    C3 -->|"apmsconfig.json"| S
    C1 & C2 & C3 & C5 -->|"审计期间: 阻断全部出网"| N
    style U fill:#d1e7dd,stroke:#198754
    style N fill:#f8d7da,stroke:#dc3545
```

**读图**：实线 = 静态证实的控制关系；虚线 = "未找到"（缺席证据）。审计期间对出网
遥测唯一有效的制动是网络位置（无 WAN 路由）；设备内全部开关归属平台。
