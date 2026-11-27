# Firmware Provenance — ZTE ZXHN F7610M (V2.3.0P1T10)

[简体中文](README_CN.md)

## This repository does not distribute firmware

**No vendor original firmware, flash images, device authentication material, or
complete proprietary filesystems are distributed in this repository.** This directory
contains provenance documentation and SHA-256 hashes only, so that research results
can be reproduced against legitimately obtained images.

Researchers should only analyze firmware they have legally obtained and are
authorized to analyze.

## Source and version

| Item | Value |
|---|---|
| Version | **V2.3.0P1T10** |
| Source | community-shared third-party programmer dump (forum-public); ZTE does not publish ONT firmware |
| Live-test device | a different unit running V2.3.0P1T11 — see scope warning below |
| Full dump size | 256 MiB SPI NAND (de-OOB'd main-data view, judged from signature alignment) |

**Scope warning**: all static-analysis conclusions in this repository are verified
against the **T10 dump only**. They are **not** extrapolated to T11 or other builds.

## SHA-256 hashes

See [`SHA256SUMS.txt`](SHA256SUMS.txt) for the full list (full 256 MiB dump + mtd
partition images). Highlights:

```
F7610m_programmer_dump.bin  f1f30fb572b664bb73553236f83ef6e38db577489bcf3ef2b8fb22eac74fb876
mtd7.bin (kernel1)          07172b77c3601801d061e69f11c1bb448b1d32c22719823ad301a8470ece138e
mtd12.bin                   d1c132de0c155cb5d619eb1cc5b9f3369f72d392590cd4cd38ac0ac8ca6dcdb1
```

## Corrected packaging description (2nd-round audit)

- Kernel partitions (mtd7/8) are **NOT encrypted**: 128 KiB ZTE proprietary header +
  plain JFFS2 containing the FIT image (`0uImage`) and the complete rootfs.
- Kernel payload inside the FIT is plain gzip. Decompressed Image:
  9,568,256 B, SHA-256 `97cb0109a8e330b891290d8164e062df01b0f2b3c169cc5a6454c8e566d7064e`.
- Earlier claims of "AES-encrypted kernel" and "ZTE custom CRC" were parser/
  inference errors and have been corrected — see
  [docs/firmware-architecture.md](../docs/firmware-architecture.md).

## Known third-party data in the original dumps

The community dump may contain the **original uploader's** device-specific defaults
in the config partition (e.g. a user password). Such data belongs to the original
uploader, not to this project; it is not reproduced here.

## Do NOT flash these images

Programmer dumps contain device-unique calibration data and identifiers. Flashing
another unit's dump can brick the device and may require a hardware programmer for
recovery. This repository's hashes are for read-only analysis reproduction only.
