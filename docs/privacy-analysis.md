# Privacy Analysis — Carrier Remote Management & Monitoring (redacted)

> **Update (2026-11-28)**: a full evidence-based privacy & telemetry audit is now in
> **[`privacy-audit/`](../privacy-audit/README.md)** (bilingual). This page preserves the
> earlier short-form observations; the audit supersedes them where they overlap.

Observations from runtime analysis of the researcher's own device. All identifiers
(serial numbers, MACs, public IPs, accounts, passwords, ACS hostnames) are redacted
or replaced with placeholders.

## Findings

1. **TR-069 remote management** (`tr069d`): a carrier-managed daemon bound to a
   high port, supervised by the system control daemon (`cspd`), which restarts it
   unconditionally when killed. It maintains a persistent channel to the carrier's
   ACS for configuration and firmware-push purposes.
2. **Carrier DPI / plugin bundles** (OSGi layer, mtd9-11): carrier-branded bundles
   including `cmccdpi` (deep-packet-inspection related), province-customized service
   bundles, and an always-on plugin runtime. These run inside the device with access
   to system APIs.
3. **Layered restart supervision**: killing individual daemons is ineffective while
   the supervisor runs; the supervisor itself restarts watchdogged services.

## Mitigations available to device owners (own device, own risk)

- Disabling the TR-069 client stops carrier-side remote configuration and firmware
  push. Consequences: loss of carrier remote support; possible service-compliance
  issues with the operator; local management interfaces remain.
- Disabling carrier DPI plugin bundles is possible via the device's own service
  framework; behavior varies by firmware version and region.
- All such changes are **persistent** (rename binaries / service config) and should
  be reversible; keep backups before modifying the read-only rootfs.

## Privacy data handling in this repository

- No subscriber identifiers are published. Evidence snippets use placeholders.
- Firmware images are **not distributed** here; only SHA-256 hashes for reproduction.
- Firmware upgrade images sometimes contain the *original uploader's* device
  defaults (e.g. user passwords) — noted in firmware provenance docs where known.
