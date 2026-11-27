#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Minimal telnet command runner used for post-exploitation recon.

Usage:
    export ONT_HOST=<your-device-ip>     # YOUR OWN device only
    export ONT_USER=root
    export ONT_PASS=<your-password>
    python telnet_cmd.py "id" "ps"

No credentials or device identifiers are embedded in this file.
"""
import os
import socket
import sys
import time

HOST = os.environ.get("ONT_HOST", "192.0.2.1")  # TEST-NET-1 placeholder
PORT = int(os.environ.get("ONT_TELNET_PORT", "23"))
USER = os.environ.get("ONT_USER", "root")
PASS = os.environ.get("ONT_PASS", "")


def read(s, sec=1.0):
    end = time.time() + sec
    out = b""
    while time.time() < end:
        try:
            d = s.recv(8192)
            if not d:
                break
            out += d
        except socket.timeout:
            pass
    return out.decode("utf-8", "replace")


def connect():
    s = socket.create_connection((HOST, PORT), timeout=8)
    s.settimeout(2)
    buf = b""
    end = time.time() + 4
    while time.time() < end:
        try:
            d = s.recv(4096)
            if not d:
                break
            buf += d
            if b"Login:" in buf or b"login:" in buf:
                break
        except socket.timeout:
            pass
    s.sendall(USER.encode() + b"\r\n")
    time.sleep(0.4)
    read(s, 0.5)
    s.sendall(PASS.encode() + b"\r\n")
    time.sleep(0.6)
    read(s, 0.8)
    return s


def run(s, cmd, sec=2.0):
    s.sendall(cmd.encode() + b"\r\n")
    return read(s, sec)


if __name__ == "__main__":
    if not PASS:
        print("Set ONT_PASS environment variable first.")
        sys.exit(1)
    s = connect()
    for c in sys.argv[1:]:
        out = run(s, c)
        print(f"\n$ {c}\n{out.strip()}")
    s.close()
