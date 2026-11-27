# Security Policy / 安全政策

## Scope of research

- All research in this repository was performed **only** on devices owned by the
  researcher, or on community-shared firmware images analyzed **offline, read-only**.
- No third-party devices were accessed or modified.

## Coordinated disclosure

- The documented vulnerability (unauthenticated CoAP command injection leading to root)
  was discovered during authorized research on the researcher's own device.
- **Vendor coordination has not been completed.** No CVE number, vendor acknowledgment,
  or patch status is claimed in this repository, and none should be inferred.
- Until coordination completes, this repository deliberately omits operational
  exploitation details (working PoC scripts, exact injection sequences). Generic
  analysis tooling and redacted evidence remain available.
- Recommended vendor reporting channels for ZTE product security:
  ZTE PSIRT (https://www.zte.com.cn/global/about/measure) and the China Mobile
  device vendor/security contact. Researchers who reproduce the issue should report
  through those official channels.

## Privacy and data handling

- No subscriber credentials, serial numbers, MAC addresses, public IPs, account
  names, passwords, or carrier configuration data are published in this repository.
- Evidence snippets are redacted; identifiers are replaced with placeholders.
- Firmware hashes (SHA-256) are published solely for reproduction of analysis results.

## Intended audience

Defensive researchers, device owners auditing their own equipment, and the vendor's
product-security team. This repository does not encourage unauthorized access to
devices or networks.

---

## 安全政策（中文）

- 本仓库全部研究仅在研究者**自有设备**或社区共享固件镜像的**离线只读**分析上完成，
  未接触或改动任何第三方设备。
- 文档记录的漏洞（未授权 CoAP 命令注入直达 root）来自自有设备的授权研究。
- **厂商协调披露尚未完成。** 本仓库不声称存在任何 CVE 编号、厂商确认或修复状态，
  也不应被如此解读。
- 在协调披露完成前，本仓库刻意省略可操作的利用细节（可运行的 PoC 脚本、精确注入
  序列），仅保留通用分析工具与脱敏证据。
- 建议的报告渠道：中兴 PSIRT 与中国移动设备安全联系人。复现问题的研究者应通过
  官方渠道上报。
- 隐私处理：本仓库不发布任何用户凭据、序列号、MAC、公网 IP、账号密码或运营商
  配置数据；证据片段已脱敏。
- 目标读者：防御研究者、审计自有设备的用户、厂商产品安全团队。本仓库不鼓励对
  设备或网络的未授权访问。
