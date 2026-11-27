# TR-069 与 OMCI — 两条独立的运营商管理通道

English version: [TR069_OMCI.md](TR069_OMCI.md)

## 摘要

运行时审计（只读，研究者自有设备）发现 TR-069 数据面被三层独立关闭，**而 GPON OMCI
通道仍然活跃**。这是两个独立的管理平面，后果各自独立。

## TR-069 状态（运行时证实，2026-11-28）

| 层 | 原始值 | 审计值 |
|---|---|---|
| `MgtServer` ACS URL | 运营商 ACS 主机:端口 | `127.0.0.1:9`（黑洞） |
| `Tr069Enable` | 1 | **0** |
| `PeriodicInformEnable` | 1 | **0** |
| `ConnectionRequestURL` | `…:58000/<token>` | 空字符串 |
| TR-069 WAN 连接（VID 4034） | 已配置 | `Enable=0`，从未获取 IP |

- 进程 `tr069d` 仍在运行（运行时证实），但无 WAN IP、无默认路由、零外部连接——功能上空转。
- 这些修改**跨重启持久**（存于用户配置分区）。
- ACS 凭证仍保留在 DB（有意保留；删除会妨碍未来重新开通）。

## OMCI 是独立通道（运行时证实活跃）

审计期间 GPON 链路与 `gpon_omci` 流量**活跃**。OMCI 是 ITU-T G.988 定义的管理通道，
OLT 直接经 PON 使用——不依赖 TR-069，**无用户侧开关**，可用于下发配置甚至恢复出厂。

**结论**：关闭 TR-069 不等于切断运营商管理。经 OMCI 剩余的运营商管理能力是 GPON
标准和运营商网络的属性，与本固件无关。

## 固件 schema 差异

被审构建（2022-11-29）的 `MgtServer` 表比 2023 原始配置导出少两个字段
（`retryMinWaitInterval`、`RetryIntervalMultiplier`）——构建 schema 差异，**非**人为修改（静态+导出比对）。

## 远程管理架构

```mermaid
flowchart TB
    subgraph CARRIER["运营商域"]
        OLT["OLT（局端设备）"]
        RMS["ACS / RMS 平台"]
    end
    subgraph DEVICE["网关"]
        GPON["GPON MAC"]
        OMCI["OMCI 协议处理<br/>(无用户开关)"]
        TRD["tr069d<br/>(TR-069 客户端)"]
        CFG["配置 DB (sendcmd)"]
    end
    OLT -->|经 PON 的 OMCI| GPON
    GPON --> OMCI
    OMCI --> CFG
    RMS -.->|TR-069 (审计中已关)| TRD
    TRD --> CFG
    style OMCI fill:#fff3cd,stroke:#b58900
    style TRD fill:#d1e7dd,stroke:#198754
```

## 评估

- TR-069 关闭状态：对 HTTP/SOAP 数据面**持久且有效**。
- 运营商管理整体：**仍可经 OMCI 进行**——用户评估远程管理暴露面时应理解这一点。
  厂商未提供 OMCI 关闭选项；唯一的物理杠杆是光纤/注册状态本身。
