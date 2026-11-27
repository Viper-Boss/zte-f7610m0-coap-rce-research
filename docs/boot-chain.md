# Boot Chain — ZTE ZXHN F7610M (V2.3.0P1T10)

Read-only structural analysis; no signature verification was modified and no keys extracted.

## Flow (string evidence + partition cross-checks)

```
flash 0x0: early boot code (unnamed first-stage loader, unanalyzed)
  → ZTE header parse (mtd1 @0x20000; 12-byte unknown field @0x24, purpose unknown)
  → U-Boot 2016.01-rc3 (built 2022-11-29 23:23:55 CST)
  → read kernel1/kernel2 (boot parameter area mtd2 selects slot)
  → "verify vmlinuz success!!" / "RSA Verify OK" / "RSA Verify error!"
  → FIT bootm 0uImage → kernel@A53 (gzip → decompressed at 0x80080000) + fdt@131G
  → Linux 4.1.25
  → JFFS2 rootfs mount (the same JFFS2 embedded in the kernel partition body)
```

## Naming discipline

- The blob at flash 0x0–0x20000 is called **early boot code / first-stage loader**.
  It is NOT called "BootROM": BootROM specifically means SoC mask ROM, and this blob
  lives in flash with unknown provenance.
- The 12-byte header fields are called **unknown fields**, not "digests".

## Evidence-strength notes

- mtd1 contains extensive plaintext U-Boot strings and a complete version banner:
  this proves the string-covered regions are plaintext, and **does not** prove every
  region is unencrypted.
- `RSA Verify OK/error!` strings prove **the existence of RSA verification logic**;
  they do **not** establish a complete trust chain. Verification target, public-key
  location, and failure behavior are unconfirmed (no disassembly performed).
- `vmlinuz crc error` similarly proves only the existence of a CRC integrity check.

## Trust chain (evidenced portion)

1. First stage → U-Boot: no signature evidence found (0x0 region unanalyzed — unknown).
2. U-Boot → kernel: RSA verification and CRC check logic exist (string evidence).
   The FIT itself has no hash/signature child nodes; which layer the RSA check applies
   to is unconfirmed.
3. Public key location: not extracted (no key material extracted in this audit);
   presumed in mtd1/U-Boot data or DTB — unknown.

## Crypto vs kernel readability

- Kernel payload is gzip only — **no encryption**; AES plays no role in kernel
  confidentiality (this conclusion is for the V2.3.0P1T10 sample).
- RSA, if effective, provides integrity/authenticity (signature), not confidentiality.
- DTB contains `efuse@14f0d000` (zte,zx-efuse): the eFuse controller exists, but there
  is **no evidence** it relates to kernel readability. Purpose (public-key root?
  anti-rollback? device identity?) unknown.
- Conclusion: reading the kernel requires only unpacking JFFS2 → zlib → FIT → gzip.

## TrustZone hints

U-Boot strings include `Secure ram` / `secure` / `nonsecure` — a TZ framework is
present; whether ATF/secure monitor is actually in use is unverified.
