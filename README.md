# ZTE ZXHN F7610M (China Mobile) — CoAP Command Injection Research & Firmware Architecture Analysis

[简体中文](README_CN.md)

**Authorized security research on the researcher's own device only.**

> **Revision note (2026-11-27)**: An independent static-analysis audit of firmware V2.3.0P1T10
> **overturned an earlier claim** in this repository that the kernel image is AES-encrypted.
> The kernel is **not encrypted** — it is a standard gzip payload inside a FIT image stored in
> a plain JFFS2 filesystem. The earlier claim was based on file entropy alone, which is a
> known-invalid inference: JFFS2 node-level zlib compression produces similar entropy.
> This correction applies **only to the verified V2.3.0P1T10 sample** and is **not**
> extrapolated to other firmware versions.

## What this repository contains

This repository documents the **research process, technical conclusions, generic analysis
tools and redacted evidence** for:

1. An unauthenticated CoAP command-injection vulnerability chain on a ZTE ZXHN F7610M ONU
   (China Mobile variant), from network-reachable command injection to root.
2. A full firmware architecture analysis: partition layout, ZTE proprietary image headers,
   JFFS2/FIT/gzip packaging of the kernel, boot chain and secure-boot mechanisms.
3. Corrections to earlier incorrect assumptions, kept as a documented negative-result trail.

## 🔍 NEW: Privacy & Telemetry Audit (2026-11-28)

A full evidence-based audit of the carrier data-collection layer is now available in
**[`privacy-audit/`](privacy-audit/README.md)** (bilingual EN/zh-CN). Headline findings:

- **CMCCDPI** (`HguDpi` 4.0.1, vendor ChinaMobile) is a **province-managed soft probe**:
  REST reporting (`cmcc_softprobe`) to per-province server tables baked into the JAR
  (Zhejiang → `112.13.167.152:19081` + backups), with **AES key-negotiation-encrypted**
  reports. It collects device info, WAN traffic statistics, **LAN terminal inventories
  (MAC / IP / model / link rates)** and dial-test results, and has a **DNS monitoring
  subsystem** that parses query names (`qname`) with per-domain latency tracking
  (cache capped at 50 domains). DNS processing is **gated by three layers**: a master
  switch (default off), platform-pushed per-service `dnsInfoEnable`, and time-bounded
  platform `MirrorConfig` tasks (15–120 s, target-filtered).
  ⚠️ **DNS collection code ≠ proven full browsing-history upload** — report scope is
  platform-configured; on the audited device the switch values live only in Java heap
  and actual collection/upload **remains unverified**.
- **sharedata.provider** (cmiot) contains the heaviest collection code — jpcap packet
  capture, `DNSParser`, **DHCP-fingerprint terminal identification** — but ships
  `POSTONOFF = "off"` with an empty upload URL; loading on non-Jiangsu provinces unverified.
- **AndLink**: local HTTP/CoAP smart-home command plane + cloud registration
  (`open.home.komect.com`); provincial **log upload is command-triggered**, not periodic.
- **AppCore**: plugin host; plugin-version reports include the **gateway MAC**.
- **WuyouGateway**: remote device-management executor (speed limits, scheduled reboot,
  reset); no independent upload path.
- **TR-069 and GPON OMCI are independent management channels** — disabling TR-069 does
  not close OLT-side OMCI management (no user switch exists for OMCI at all).
- **OSGi resilience**: bundles are self-healing (re-provisioned after deletion); the
  `osgid` watchdog kills-and-restarts Java on heartbeat loss (reason code 4 = 6
  consecutive heartbeat failures; decoded from ARM32 disassembly).
- **No user-facing privacy switch was found for any telemetry component** — the only
  control plane is platform-side, server-pushed configuration.

Evidence classification throughout: static-confirmed / runtime-confirmed / inference /
unverified. See [`privacy-audit/LIMITATIONS.md`](privacy-audit/LIMITATIONS.md) for
scope limits, and [`privacy-audit/PRIVACY_CONTROLS.md`](privacy-audit/PRIVACY_CONTROLS.md)
for the compliance discussion. No device identifiers, credentials, firmware binaries,
or exploit material are included.

## Vendor firmware distribution — IMPORTANT

**This repository does NOT distribute** vendor original firmware, third-party flash images,
device authentication material, or complete proprietary filesystems. The `firmware/` directory
contains only **provenance documentation and SHA-256 hashes** so research results can be
reproduced against legitimately obtained images.

Researchers should only analyze firmware they have legally obtained and are authorized to analyze.
Reference hashes are in [`firmware/SHA256SUMS.txt`](firmware/SHA256SUMS.txt).

## Target device

| Item | Value |
|---|---|
| Model | ZTE ZXHN F7610M (China Mobile variant) |
| Firmware used for analysis | **V2.3.0P1T10** (community firmware dump) |
| Live-test device | a different unit running V2.3.0P1T11 |
| SoC | ZTE ZX279131 (confirmed via DTB `zte,ZX279131-spifc`) |
| CPU | ARM Cortex-A53 / AArch64 |
| Flash | 256 MiB SPI NAND (Denali controller per DTB) |
| Bootloader | U-Boot 2016.01-rc3 (built 2022-11-29) |
| Kernel | Linux 4.1.25, Buildroot 2017.05 |

**Scope warning**: static-analysis conclusions are verified against the T10 sample only.
They are **not** extrapolated to T11 or any other build.

## Vulnerability summary (coordinated disclosure pending)

- **Type**: unauthenticated CoAP command injection → privilege escalation to root.
- **Root cause**: command construction with insufficient sanitization in a network-facing
  service of the device's OSGi/java layer; combined with the device's own configuration
  mechanism (`sendcmd`) running as root, the chain reaches full root execution.
- **Impact**: LAN-adjacent attacker can execute arbitrary commands as root on the ONT.
- **Status**: analyzed on the researcher's own, authorized device. Vendor coordination has
  **not** been completed; therefore this repository intentionally omits operational
  exploitation details (PoC scripts, exact injection sequences). These are retained
  privately pending disclosure.
- **See**: [`docs/vulnerability-analysis.md`](docs/vulnerability-analysis.md) and
  [`docs/mitigation.md`](docs/mitigation.md).

## Firmware architecture highlights (verified)

- Kernel partition = 128 KiB ZTE proprietary header + a full JFFS2 filesystem that contains
  **both** the FIT kernel image (`0uImage`) and the complete rootfs. kernel1/kernel2 are
  A/B copies of this combined image — not separate kernel/rootfs partitions.
- `mtd12 == mtd7[0x20000:]`, byte-identical (verified).
- FIT image `0uImage`: `kernel@A53` (linux, arm64, **gzip**, load/entry 0x80080000) +
  `fdt@131G`. Decompressed kernel: 9,568,256 bytes,
  SHA-256 `97cb0109a8e330b891290d8164e062df01b0f2b3c169cc5a6454c8e566d7064e`.
- The kernel is **plain gzip, not encrypted**. U-Boot (mtd1) is also unencrypted.
- Boot chain: unnamed first-stage loader at flash offset 0x0 (unanalyzed; **not** labeled
  "BootROM" — its provenance is unknown) → ZTE-header + U-Boot 2016.01-rc3 → RSA/crc
  verification of the kernel (string evidence; public key location not yet confirmed) →
  FIT boot → Linux.
- Full kernel configuration recovered via IKCONFIG (86 KB):
  [`docs/kernel-analysis.md`](docs/kernel-analysis.md).

## Documentation index

| Document | Content |
|---|---|
| [privacy-audit/README.md](privacy-audit/README.md) | **Privacy & telemetry audit hub (2026-11-28, bilingual)** — CMCCDPI / sharedata / AndLink / AppCore / MQTT / WuyouGateway / TR-069+OMCI / data-flow diagrams / evidence / limitations |
| [privacy-audit/FINAL_REVIEW.md](privacy-audit/FINAL_REVIEW.md) | **Final evidence review** — OSGi ACTIVE-vs-INSTALLED state, 3-layer DNS gate model, CMCCDPI/AppCore dependency reconciliation, claim corrections |
| [privacy-audit/REMEDIATION_RESULT.md](privacy-audit/REMEDIATION_RESULT.md) | **Remediation result (2026-11-28)** — read-only per-component outcome: TR-069 closed; CMCCDPI/AndLink cloud have no supported local switch; router & encrypted DNS not executed per owner's instruction |
| [docs/vulnerability-analysis.md](docs/vulnerability-analysis.md) | Vulnerability type, root cause, impact, redacted evidence (English; operational details omitted) |
| [docs/vulnerability-analysis.zh-CN.md](docs/vulnerability-analysis.zh-CN.md) | **中文完整版**——漏洞类型、注入链、可复现利用步骤、脱敏利用代码（`coapcli.py` / `ont_audit.py`），仅供自有设备审计 |
| [docs/firmware-architecture.md](docs/firmware-architecture.md) | Packaging: ZTE header → JFFS2 → FIT → gzip; entropy pitfalls |
| [docs/partition-layout.md](docs/partition-layout.md) | Partition table, programmer-dump mapping |
| [docs/kernel-analysis.md](docs/kernel-analysis.md) | Kernel version, config, CVE-applicability caveats |
| [docs/boot-chain.md](docs/boot-chain.md) | Boot flow, secure-boot mechanisms, trust chain |
| [docs/privacy-analysis.md](docs/privacy-analysis.md) | Carrier remote-management/monitoring findings (redacted) |
| [docs/mitigation.md](docs/mitigation.md) | Hardening and defensive recommendations |
| [firmware/README.md](firmware/README.md) | Firmware provenance, hashes, no-redistribution statement |

## Tools

Generic, read-only firmware analysis scripts (original work):

- `scripts/fwscan.py` — firmware signature/entropy/string scanner
- `scripts/classscan.py` — Java class constant-pool scanner

Owner-audit utilities (Chinese edition of the vulnerability doc; **own/authorized devices only**;
target is passed via `ONT_HOST`, no device identifiers embedded):

- `scripts/coapcli.py` — minimal standard-library CoAP client (GET/POST, IPv4 + IPv6)
- `scripts/ont_audit.py` — read-only audit wrapper: run a command, dump a config table, or `survey`

## Responsible-use statement

All research was performed on the researcher's own device or on community-shared firmware
images for offline read-only analysis. This repository does not encourage unauthorized
access to devices. See [SECURITY.md](SECURITY.md).
