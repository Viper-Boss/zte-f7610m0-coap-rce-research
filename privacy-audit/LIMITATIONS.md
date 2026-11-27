# LIMITATIONS — Method Limits, Unverified Items, Province Variants

中文版本：[LIMITATIONS.zh-CN.md](LIMITATIONS.zh-CN.md)

## What this audit can and cannot claim

| Can claim (verified) | Cannot claim |
|---|---|
| decompiled code contains collection/report logic | that data actually left the device during any given period |
| runtime processes/sockets existed in the audit window | behavior outside the window |
| platform-side switches exist in code | what the platform actually pushes in production |
| a user-facing switch is absent from examined surfaces | absence from surfaces not examined |

## Method limitations

1. **Static-only for data flow.** Upload behavior depends on runtime platform
   configuration (per-field Enable flags, per-service config, `POSTONOFF`) that we
   cannot observe from the device side. Code presence ≠ data transmission.
2. **No dynamic instrumentation.** No traffic capture from the device under routed
   conditions was performed (the audit device had no WAN route). Therefore
   "no telemetry was observed leaving the device" is **window- and
   network-position-specific**, and must not be generalized.
3. **Province-variant ambiguity.** The firmware ships multiple variants of the same
   bundles (cmccdpi default/Guangdong; andlink default/Jiangsu/nowifi; appcore
   default/nowifi; sharedata Jiangsu). The mapping from the audited device's
   `bundlecache` slots to these JARs was **not fully established**, so which variant a
   given device executes is **unverified**.
4. **Obfuscation limits.** WuyouGateway classes are name-obfuscated (`O0000OoO`…);
   semantic conclusions rest on string literals and OSGi service imports, which is
   reliable but not exhaustive.
5. **Native layer not fully reversed.** `cspd` contains its own `restart_java` symbol
   (a second supervision path, not decoded). mqttd's broker source
   (`DevGetDevAuthInfo`) was identified but not traced to its provisioning source.
6. **No server-side visibility.** Everything the platform does with received data is
   out of scope and unknowable from the client.

## Explicitly unverified items

- Whether CMCCDPI reports arbitrary cached DNS domains, or only platform-configured
  service domains.
- Whether sharedata is loaded on non-Jiangsu provinces and under what conditions
  `POSTONOFF` is turned on.
- The exact provincial server reached by the audited device (variant-dependent).
- The AES key-negotiation protocol details (structure identified, not reconstructed).
- The time distribution of the 15 `reason code 4` watchdog restarts (trace.log has no
  timestamps) and whether they correlate with the earlier bundle-permission
  modifications or are a startup-phase artifact.
- mqttd's runtime broker endpoint.

## Correction log (vs. earlier internal drafts)

- Earlier internal summary stated "actual privacy exposure = 0". That was an
  over-generalization from a single observation window (no WAN route). Corrected
  statement: **during the audit window, no outbound telemetry was observed because the
  device had no egress path; the firmware's reporting capability is confirmed at the
  code level.** This repository uses the corrected phrasing throughout.
- Earlier phrasing implied DNS collection ≈ browsing-history upload. Corrected: DNS
  mirror + `qname` parsing is confirmed code behavior; **upload scope is
  configuration-dependent and unverified**.

## Version applicability

Static conclusions are verified against **V2.3.0P1T10** only. Runtime observations came
from a device running the 2022-11-29 kernel build of that version family. Nothing here
should be extrapolated to other ZTE/China Mobile firmware versions without re-verification.
