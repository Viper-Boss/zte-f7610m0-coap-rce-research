# Partition Layout — 256 MiB SPI NAND (V2.3.0P1T10)

## Programmer-dump physical map (verified offsets)

| Flash offset | Size | Partition | Content |
|---|---:|---|---|
| 0x0000000 | 128 KiB | (no mtd export) | Raw ARM64 early boot code (unnamed first-stage loader; unanalyzed — **not** labeled "BootROM") |
| 0x0020000 | 896 KiB | mtd1 | ZTE header(…3333) + U-Boot 2016.01-rc3 |
| 0x0100000 | 512 KiB | mtd2 | Boot parameter text area (`BootImageNum=…`) |
| 0x0180000 | 1 MiB | mtd3 | Sparse data |
| 0x0280000 | 1 MiB | mtd4 | Sparse data |
| 0x0380000 | 2 MiB | mtd5 | User/factory config (device-specific) |
| 0x0580000 | 1 MiB | mtd6 | Empty (all 0xFF) |
| 0x0680000 | 35 MiB | mtd7 (kernel1) | ZTE header(…aaaa) + JFFS2 (0uImage FIT + complete rootfs) |
| 0x2980000 | 35 MiB | mtd8 (kernel2) | ZTE header + second JFFS2 (A/B copy) |
| 0x4C80000 | 57 MiB | mtd9 (osgi1) | UBI |
| 0x8580000 | 57 MiB | mtd10 (osgi2) | UBI |
| 0xBE80000 | 65.5 MiB | mtd11 (plugin_data) | UBI |

## Key relations

1. `mtd12 == mtd7[0x20000:]` — byte-identical (36,569,088 bytes).
2. mtd7/mtd8 headers (first 32 bytes) are identical; bodies diverge from 0x980000.
   Byte divergence is **not** evidence of different software versions.
3. mtd12 has no independent physical region in the programmer dump.
4. The mtd1 ZTE header sits at flash 0x20000, not 0x0 — the exported mtd1 starts there;
   0x0–0x20000 is early boot code not exported as any mtd partition.

## ZTE proprietary image header (verified fields)

```
0x00: 99 99 99 99 44 44 44 44 55 55 55 55 33 33 33 33   (mtd1, type word 3333)
0x00: 99 99 99 99 44 44 44 44 55 55 55 55 aa aa aa aa   (kernel, type word aaaa)
0x10: "13120221129235230" ASCII build id (mtd1) / BE u32 65536 (kernel)
0x14: 12-byte field of unknown purpose (not pre-labeled "digest")
```

The 0x20–0x20000 header region of kernel partitions is high-entropy and unparsed
(purpose unknown; no claim made about encryption state).

## OOB / bad blocks

Partition boundaries in the programmer dump are 128 KiB-aligned with signatures
continuously aligned; tail 0x0FC00000–0x10000000 is 100% 0xFF. Judged to be a
de-OOB'd main-data view (reasonable inference from signature alignment, not verified
per-byte against ECC).
