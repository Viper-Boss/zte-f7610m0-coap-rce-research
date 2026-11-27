#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""固件结构扫描（纯标准库，替代 binwalk 的第一步）。

用法: python fwscan.py <固件文件> [报告输出路径]
只读: 只读取输入文件, 生成一份文本报告, 不改动输入文件。
"""
import sys, os, re, math, zlib, lzma, struct

SIGS = [  # (名称, 魔数, 是否按4字节对齐)
    ("ZTE升级包头 99999999/44444444/55555555/AAAAAAAA", bytes.fromhex("999999994444444455555555AAAAAAAA"), False),
    ("UBI EC头 (UBI#)", b"UBI#", False),
    ("UBIFS节点", bytes.fromhex("06101831"), False),
    ("SquashFS LE", b"hsqs", False),
    ("SquashFS BE", b"sqsh", False),
    ("cramfs LE", bytes.fromhex("453dcd28"), False),
    ("FIT/uImage (d00dfeed)", bytes.fromhex("d00dfeed"), True),
    ("ELF", b"\x7fELF", False),
    ("gzip", b"\x1f\x8b\x08", False),
    ("xz", b"\xfd7zXZ\x00", False),
    ("LZMA-alone", b"\x5d\x00\x00", False),
    ("7z", b"7z\xbc\xaf\x27\x1c", False),
    ("RAR", b"Rar!\x1a\x07", False),
    ("zip", b"PK\x03\x04", False),
    ("U-Boot legacy image", b"\x27\x05\x19\x56", False),
]
MAX_DECOMP = 512 * 1024 * 1024


def entropy(b):
    if not b:
        return 0.0
    n = len(b)
    return -sum((c / n) * math.log2(c / n) for v in range(256) for c in [b.count(v)] if c)


def try_decompress(data, kind):
    """验证压缩流是否真实可解, 返回 (成功, 解压后字节数, 解压头8字节hex)。"""
    try:
        if kind == "gzip":
            d = zlib.decompressobj(16 + zlib.MAX_WBITS)
            out = d.decompress(data, MAX_DECOMP)
        elif kind == "xz":
            d = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
            out = d.decompress(data, MAX_DECOMP)
        elif kind == "LZMA-alone":
            d = lzma.LZMADecompressor(format=lzma.FORMAT_ALONE)
            out = d.decompress(data, MAX_DECOMP)
        else:
            return False, 0, ""
        if len(out) < 64:
            return False, len(out), out[:8].hex()
        return True, len(out), out[:8].hex()
    except Exception:
        return False, 0, ""


def scan(path):
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        data = f.read()
    lines = [f"文件: {path}", f"大小: {size} 字节 ({size/1048576:.2f} MiB)", ""]

    # 明文头 + 版本串
    lines.append("== 明文头部(前256字节) ==")
    lines.append("  hex : " + data[:64].hex())
    lines.append("  ascii: " + re.sub(rb"[^\x20-\x7e]", b".", data[:256]).decode())
    lines.append("")

    lines.append("== 版本/型号字符串 ==")
    pats = [rb"V\d+\.\d+\.\d+P\d[A-Z]{0,2}\d{1,3}(?:[- ]\d{4}[-]\d{2}[-]\d{2})?", rb"P1T\d+", rb"P1N\d+",
            rb"ZXHN [A-Z0-9]+", rb"U-Boot [\d.]+\S*", rb"V\d\.\d+R\d+"
            rb"|zx2791\d\d\w*", rb"F76\d\d\w*", rb"F46\d\d\w*"]
    found = {}
    for p in pats:
        for m in re.finditer(p, data):
            s = m.group(0).decode("ascii", "ignore")
            found.setdefault(s, m.start())
    for s, off in sorted(found.items(), key=lambda x: x[1])[:60]:
        lines.append(f"  0x{off:08x}  {s}")
    lines.append("")

    # 签名
    lines.append("== 签名命中(前12万条内) ==")
    hits = []
    for name, sig, aligned in SIGS:
        start = 0
        n = 0
        while n < 120000:
            i = data.find(sig, start)
            if i < 0:
                break
            start = i + 1
            n += 1
            if aligned and i % 4:
                continue
            if name == "LZMA-alone":  # 头部: 0x5d + 4字节字典大小(非零且合理)
                ds = struct.unpack("<I", data[i + 1:i + 5])[0] if i + 5 <= len(data) else 0
                if not (0 < ds < (1 << 27)):
                    continue
            hits.append((i, name, sig))
    hits.sort()
    if not hits:
        lines.append("  (无命中 => 很可能整体加密或私有格式)")
    for idx, (off, name, sig) in enumerate(hits[:400]):
        nxt = hits[idx + 1][0] if idx + 1 < len(hits) else size
        extra = ""
        if name in ("gzip", "xz", "LZMA-alone"):
            ok, n, head = try_decompress(data[off:off + 64 * 1024 * 1024], name)
            extra = f"  解压={'OK' if ok else '失败'} {n}字节 head={head}" if n else "  解压=失败"
        lines.append(f"  0x{off:08x}  {name:48} 到下一命中+{nxt-off}{extra}")
    if len(hits) > 400:
        lines.append(f"  ... 共 {len(hits)} 处, 只列前400")
    lines.append("")

    # 熵
    lines.append("== 熵分析(1MiB块; >7.5 视为加密/已压缩) ==")
    bs = 1024 * 1024
    hi = 0
    blocks = []
    for i in range(0, len(data), bs):
        e = entropy(data[i:i + bs])
        blocks.append(e)
        if e > 7.5:
            hi += 1
    total = len(blocks)
    lines.append(f"  高熵块: {hi}/{total} ({(hi/total*100 if total else 0):.1f}%)  平均熵: {sum(blocks)/total if total else 0:.2f}")
    segs = []
    for i, e in enumerate(blocks):
        state = "高" if e > 7.5 else "低"
        if segs and segs[-1][0] == state:
            segs[-1][2] = i + 1
        else:
            segs.append([state, i, i + 1])
    for st, a, b in segs[:40]:
        lines.append(f"  0x{a*bs:08x}-0x{b*bs:08x}  {st}熵 ({b-a} MiB)")
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    report = scan(sys.argv[1])
    print(report)
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", encoding="utf-8") as f:
            f.write(report + "\n")
        print(f"\n报告已保存: {sys.argv[2]}")
