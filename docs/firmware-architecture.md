# Firmware Architecture — ZTE ZXHN F7610M (V2.3.0P1T10)

**Scope**: conclusions verified against the V2.3.0P1T10 community firmware dump only.
Not extrapolated to other builds.

> **Correction (2nd review round)**: an earlier claim that the kernel is AES-encrypted
> was **overturned**. The kernel is plain gzip inside a FIT image inside a plain JFFS2.
> An earlier "ZTE custom CRC" claim was also overturned — it was a parser offset error.

## Packaging chain

```
flash → ZTE proprietary header (128 KiB, kernel partitions)
      → JFFS2 filesystem  (node-level zlib compression → high overall entropy)
          ├── 0uImage  (FIT image, magic 0xD00DFEED)
          │     ├── images/kernel@A53: linux/arm64, compression=gzip, load/entry=0x80080000
          │     └── images/fdt@131G:   flat_dt, arm64, uncompressed
          └── complete rootfs (same JFFS2!)
→ kernel@A53 data = gzip → decompresses to 9,568,256-byte ARM64 Image
```

Key verified facts:

- `mtd12 == mtd7[0x20000:]` — byte-identical. The "rootfs partition" is physically the
  body of the kernel1 partition (the device's `/proc/mtd` view and the programmer-dump
  physical layout are two different views).
- kernel1/kernel2 are A/B copies of this combined "kernel+rootfs" image. Byte
  differences between them are **not** evidence of different software versions
  (write-time JFFS2 layout differences suffice).
- The ZTE header magic is `99999999 44444444 55555555` + a type word (`3333` = bootloader,
  `aaaa` = kernel) + build string / BE length + a 12-byte field of **unknown purpose**
  (not pre-labeled "digest"; direct hash comparisons did not match and no algorithm is
  confirmed).
- FIT configuration references `ramdisk=initramfs@131G`, but no such image node exists —
  recorded as a **structural anomaly**; actual boot behavior requires U-Boot bootm-path
  evidence (pending).
- FIT timestamp `0x6386254F` = UTC 2022-11-29 15:29:19 (CST 23:29:19, same evening as
  the kernel/U-Boot builds).

## JFFS2 details (verified, 2nd round)

CRC convention = standard Linux kernel convention:

```python
jffs2_crc32(data) = zlib.crc32(data, 0xffffffff) ^ 0xffffffff
```

All 18,832 nodes (17,615 INODE + 1,217 DIRENT) pass 100%:

| CRC field | Coverage | Pass |
|---|---|---|
| hdr_crc @0x08 | bytes 0x00–0x07 | 18,832/18,832 |
| DIRENT name_crc @0x20 | header 0x00–0x1F | 1,217/1,217 |
| DIRENT ext field @0x24 | CRC(name) — ZTE extension | 1,217/1,217 |
| INODE node_crc @0x40 | header 0x00–0x3B | 17,615/17,615 |
| INODE data_crc @0x3C | data @0x44, csize bytes | 17,615/17,615 |

ZTE extends the standard node structs: DIRENT name moves from 0x24 to **0x28** with an
extra 4-byte name-CRC field at 0x24; INODE header extends from 0x34 to **0x44**,
inserting mode/uid/size/timestamp fields. Parsers using stock offsets will mis-read
CRCs — the likely source of earlier "custom CRC" claims.

Node types (per JFFS2 spec): 0xE001 DIRENT, 0xE002 INODE, 0x2003 CLEANMARKER,
0x2004 PADDING, 0x2006 SUMMARY.

## Entropy pitfall

Whole-partition entropy ≈ 7.95 for mtd7/8/12. This is **not** evidence of encryption:
JFFS2 node-level zlib compression produces the same macroscopic entropy. Early
analysis mis-judged this as "AES-encrypted kernel" — documented here as a
negative-result lesson: **never infer encryption from entropy alone**.

## UBI regions (mtd9/10/11)

`UBI#` magic. Distinguish **PEB** (physical erase block = NAND erasesize 128 KiB) from
**LEB** (logical erase block = PEB minus UBI EC/VID header overhead, smaller than 128 KiB).
Carries the OSGi Java plugin area (rt.jar, Felix bundles) above a two-layer
UBI → SquashFS/UBIFS structure.

## Reproduction

Hashes for legitimately obtained images: [`firmware/SHA256SUMS.txt`](../firmware/SHA256SUMS.txt).
Analysis scripts: `scripts/fwscan.py`, `scripts/classscan.py` (generic, read-only).
