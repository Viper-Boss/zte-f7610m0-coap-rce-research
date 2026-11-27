#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Minimal CoAP client used during the research (GET/POST, no external deps).

Usage:
    export ONT_HOST=<your-device-ip>        # YOUR OWN device only
    python coapcli.py get .well-known/core
    python coapcli.py post qlink/wlantest '{"Key":"..."}'

All target-specific values are supplied via environment variables so this
file contains no device identifiers.
"""
import os
import random
import socket
import sys

T = os.environ.get("ONT_HOST", "192.0.2.1")  # TEST-NET-1 placeholder
PORT = int(os.environ.get("ONT_COAP_PORT", "5683"))


def encode_opt(num, val):
    d = num
    b = b""
    if d < 13:
        head = d << 4
    else:
        head = 13 << 4
        b += bytes([d - 13])
    if len(val) < 13:
        head |= len(val)
    else:
        head |= 13
        b += bytes([len(val) - 13])
    return bytes([head]) + b + val


def build(code, path, payload=b"", token=None, mid=None):
    token = token or bytes([random.randint(1, 255)])
    mid = mid or random.randint(1000, 60000)
    out = bytes([0x41, code, mid >> 8, mid & 0xFF]) + token
    prev = 0
    for seg in path.strip("/").split("/"):
        if not seg:
            continue
        out += encode_opt(11 - prev, seg.encode())
        prev = 11
    if payload:
        out += b"\xff" + payload
    return out


def parse(data):
    if len(data) < 4:
        return None
    tkl, code = data[0] & 15, data[1]
    mid = (data[2] << 8) | data[3]
    i = 4 + tkl
    prev = 0
    opts = {}
    while i < len(data) and data[i] != 0xFF:
        b = data[i]
        i += 1
        d, l = b >> 4, b & 15
        if d == 13:
            d = data[i] + 13
            i += 1
        elif d == 14:
            d = ((data[i] << 8) | data[i + 1]) + 269
            i += 2
        if l == 13:
            l = data[i] + 13
            i += 1
        elif l == 14:
            l = ((data[i] << 8) | data[i + 1]) + 269
            i += 2
        prev += d
        opts.setdefault(prev, []).append(data[i:i + l])
        i += l
    payload = data[i + 1:] if i < len(data) and data[i] == 0xFF else b""
    return dict(code=code, mid=mid, opts=opts, payload=payload)


def request(method, path, payload=b"", timeout=3):
    code = 0x01 if method == "get" else (0x02 if method == "post" else 0x03)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout)
    try:
        s.sendto(build(code, path, payload), (T, PORT))
        data, _ = s.recvfrom(4096)
        return parse(data)
    except socket.timeout:
        return None
    finally:
        s.close()


def fmt(r):
    if not r:
        return "no response"
    code = f"{r['code'] >> 5}.{r['code'] & 31}"
    text = r["payload"].decode("utf-8", "replace")
    return f"code={code} payload={text[:400]!r}"


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    method = sys.argv[1]
    for p in sys.argv[2:]:
        payload = b""
        if "=" in p and method == "post":
            p, val = p.split("=", 1)
            payload = val.encode()
        r = request(method, p, payload)
        print(f"  {method.upper():4} /{p:28} => {fmt(r)}")
