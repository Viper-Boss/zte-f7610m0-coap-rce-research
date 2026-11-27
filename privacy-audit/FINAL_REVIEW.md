# Final Review — OSGi State, Evidence Reconciliation, Claim Corrections

中文版本：[FINAL_REVIEW.zh-CN.md](FINAL_REVIEW.zh-CN.md)

Review date: 2026-11-28. Method: read-only device inspection (root session) plus
offline decompilation / OSGi manifest inspection. No configuration, file, permission,
process or plugin was modified; no watchdog disabled; no platform configuration
spoofed; no device reboot.

> Classification: **confirmed** = direct device measurement or code evidence;
> **high-confidence inference** = consistent evidence without runtime confirmation;
> **unverified** = insufficient evidence; **reconciled** = conflicting earlier claims
> resolved with evidence in this review.

## 1. OSGi lifecycle: INSTALLED vs ACTIVE vs business execution

Evidence: `bundlecache/bundleN/bundle.info` field 3 encodes the OSGi bundle state
(2=INSTALLED, 4=RESOLVED, 8=STARTING, 32=ACTIVE); field 4 is the start level.

| Bundle | State field | Lifecycle | Business execution |
|---|---|---|---|
| andlink (id 13) | `32` / level 2 | **ACTIVE — confirmed** | Partially running: UDP/5683 (IPv6-only) + TCP 8080/5080/9278; config.properties present |
| cmccdpi (id 14) | `32` / level 2 | **ACTIVE — confirmed** | Running, but collection gates not observable — **unverified** |
| appcore (id 15) | `32` / level 2 | **ACTIVE — confirmed** | Framework/HTTP services running |
| zte.security (id 8) | `2` / level 1 | **INSTALLED — confirmed** | Not activated |
| WuyouGateway | no bundle entry | **absent — confirmed** | Dangling symlink; no runtime instance |
| sharedata.provider | no bundle entry | **absent — confirmed** | JAR present but no activation link |

**ACTIVE ≠ actively collecting.** Platform-pushed switch values reside only in the
Java heap and are not readable through read-only access; `bundle14/data/` contains
only an empty `blacklist`. Do not assert "actively uploading" from ACTIVE state alone.

## 2. CMCCDPI dependency reconciliation — corrected claim

**Reconciled: the earlier `03_appcore_dependency_analysis` claim ("independent
bundles") is correct; the `07` claim ("AppCore hosts CMCCDPI") is wrong.**

OSGi MANIFEST `Import-Package` evidence:

- CMCCDPI imports `accessservices, addressservices, commservices, lanservices,
  mangement, transferservices, voipservices, osgi.framework/cm/log` — **no appcore package**.
- AppCore imports `accessservices, addressservices, commservices, lanservices,
  mangement, transferservices, osgi.http/servlet/tracker` — no cmccdpi package.
- Both depend on the `com.chinamobile.smartgateway` core bundle (ids 16/17) for
  shared services. CMCCDPI's only service lookup in its Activator is
  `DeviceSecretInfoQueryService`, unrelated to AppCore.

Correct conclusion: CMCCDPI and AppCore are **parallel independent bundles**; AppCore
is a plugin HTTP/API dispatcher, not CMCCDPI's host. Stopping AppCore would not stop
CMCCDPI as a bundle, but would break the plugin distribution features.

## 3. DNS collection: three-layer gate model (refines [CMCCDPI.md](CMCCDPI.md))

1. **Master switch** `r.b` (`setDnsMonitor`), default **false** (`dpi/i/r.java`).
2. **Platform `serviceConfig[]`**: per-service `dnsInfoEnable=="TRUE"` gate with
   `serviceAddress` key (`dpi/d/c/e.java`); `serviceNumber==0` clears state.
3. **Time-bounded mirror task**: platform `taskID` + `domain/srcMac/destIP/destPort`
   + `maxTime` clamped to 15–120 s, auto-cancelled on expiry (`dpi/i/b.java`).

DNS parsing (`qname`, message ID, resolver IP, ≤50-entry cache) occurs only when
these gates are open. The earlier simplified phrase "installs an all-UDP/53 mirror
rule" has been corrected in this repository.

**Runtime note**: the audited device had no IPv4 capture socket held by Java (IPv4 raw
sockets belong to `cspd`); the mirror service is called through OSGi services, so
socket inspection alone cannot prove or disprove capture. Actual DNS collection on the
device is **unverified**.

## 4. Communication state — beyond TCP ESTABLISHED

- **IPv4**: single `br0` route, **no default route**; 5 LISTEN sockets + one
  ESTABLISHED (the researcher's own authenticated session via upstream NAT). UDP
  53/67/137/138 are local services; IPv4 raw protocol-255 sockets belong to `cspd`.
- **IPv6**: 5 LISTEN sockets, 3 owned by uid 58327 (osgi): 8080/5080/9278; UDP/5683
  bound to IPv6 wildcard only; link-local `fe80::/64` on br0, **no global IPv6 route**.
- **Management plane**: `gpon_omci` active at the GPON layer (not observable via
  netstat); `tr069d` is an empty shell with all TR-069 switches disabled.

Rigorous statement: **no IP-layer egress path exists in the observation window**
(confirmed). The content of non-IP OMCI management traffic remains **unverified**;
counts of TCP ESTABLISHED alone are not proof of "zero upload" in general.

## 5. Java watchdog — reason code differentiation

- reason **2** = memory over-limit (`g_mem_limit_high/low` → drop_caches → killJava(2)).
- reason **4** = heartbeat loss: `MonitorJavaPro` ASEND heartbeat (0x1219), 6
  consecutive failures → `killJava(4)` (oom_score_adj 999 + repeated `kill -9`).
- The 15 trace.log entries are **all reason 4, none reason 2** (confirmed) → memory
  over-limit is excluded for those events.
- The earlier speculation linking reason 4 to a historical `chmod 444` on bundlecache
  is **downgraded to unverified**: the mechanism chain is plausible but filesystem
  mtimes are 1970, so no timestamp evidence ties the events to that modification.
- No new entries during the review window (uptime 4908 s, log still 15 lines) →
  not a persistent fault.

## 6. Claim corrections applied in this repository

| Prior statement | Correction | Basis |
|---|---|---|
| "all UDP/53 mirror rule" (CMCCDPI) | platform-task-driven, time-bounded, target-filtered mirror + 3 gates | `i/b.java`, `d/c/c.java`, `i/r.java` |
| "AppCore hosts CMCCDPI" (07) | independent bundles, shared core dependency | MANIFEST Import-Package |
| "privacy exposure is zero" (06) | "no IP-layer egress path in observation window"; non-IP channels unverified | this review §4 |
| "WuyouGateway depends on AppCore host" (04) | component is not loaded; dependency not applicable at runtime | dangling symlink, no bundle entry |
| "reason 4 linked to chmod 444" (05) | unverified (no timestamps) | trace.log mtime 1970 |

## 7. Standing conclusions

- **Confirmed**: DNS collection *capability* exists with an explicit report path;
  no user-facing privacy switch was found; no IP-layer egress path existed on the
  audited device; TR-069 remains triple-disabled and persists across reboots.
- **Unverified**: whether DNS domains, terminal inventories or quality statistics
  were actually collected or uploaded; platform-pushed switch values; OMCI payload;
  user account-side AndLink binding.
- Accurate summary: *the code has DNS-domain collection capability and a designed
  upload path; on the audited device no actual collection/upload was observed and no
  egress path existed; the platform controls the switches and no user-side switch
  was found.*
