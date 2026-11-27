# Kernel Analysis — Linux 4.1.25 (V2.3.0P1T10)

Object: decompressed ARM64 kernel Image, 9,568,256 bytes,
SHA-256 `97cb0109a8e330b891290d8164e062df01b0f2b3c169cc5a6454c8e566d7064e`.

## Image format

- ARM64 raw Image; magic `ARMd` at offset 0x38 ✓
- Header (LE): text_offset=0x80000, image_size=0xC5B000, flags=0x0
- The first 0x20 bytes of the header contain **code0/code1 — executable instructions**
  (ARM64 Image protocol: branch over the header + loader AT instructions). They are
  code, not data. Header fields 0x20–0x3F are metadata.

## Three sizes / two addresses (distinct concepts)

| Concept | Value | Note |
|---|---:|---|
| File length | 9,568,256 B | actual bytes |
| Effective image size (runtime memory) | header image_size = 12,955,648 B | includes BSS/runtime reservations |
| Physical load address | 0x80080000 | DRAM base 0x80000000 + text_offset |
| Kernel virtual address | ~0xFFFFFFC000080000 (inferred from arm64 standard layout) | not stated in this image header — inference, not fact |

## Version & build (string evidence)

```
Linux version 4.1.25 (@9ffd8a4eb8d6) (gcc version 5.3.1 20160412
  (Buildroot 2017.05-svn2186) ) #2 SMP Tue Nov 29 23:29:03 CST 2022
```

- Linux **4.1.25** — 4.1 LTS branch, upstream EOL since 2018.
- Build host `9ffd8a4eb8d6` (Docker short-id form); gcc 5.3.1 / Buildroot
  2017.05-svn2186; built 2022-11-29 23:29:03 CST, same evening as U-Boot and FIT.

## Security-relevant configuration (IKCONFIG, extracted in full)

| Config | Value |
|---|---|
| CONFIG_ARM64 / CONFIG_SMP | y / y |
| CONFIG_CRYPTO_AES / ECB / CBC | y / y / y (software) |
| CONFIG_PUBLIC_KEY_ALGO_RSA | y |
| CONFIG_SECURITY / DEFAULT_SECURITY_DAC | y / DAC — **no SELinux/AppArmor/Smack** |
| CONFIG_CRYPTO_MANAGER_DISABLE_TESTS | **y** (algorithm self-tests disabled) |

## kallsyms

Present (token-compressed names — normal). Kernel does not strip kallsyms.

## CVE applicability — evidence discipline

The version string **only proves the 4.1.25 baseline**. Vendor security-patch
backports are possible and common in commercial builds; absence of backports must
**not** be inferred from the version alone.

- **Confirmed facts**: upstream 4.1 EOL; `CRYPTO_MANAGER_DISABLE_TESTS=y`.
- **Potential (unverified)**: missing 2018+ mainline fixes; missing Spectre-class
  mitigations of later arm64 branches. ZX279131 is Cortex-A53 (ARMv8.0, no SMT) →
  Meltdown not applicable.
- **Not applicable (excluded via config)**: e.g. CVE-2017-6074 (DCCP UAF) —
  CONFIG_DCCP not enabled.
- Method: for any specific CVE, check config first, then binary patch-detection.
