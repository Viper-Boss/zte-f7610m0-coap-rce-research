#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""扫描 Java class 常量池(UTF8)，找 HTTP 接口与命令执行点。只读。"""
import sys, zipfile, re, os

def consts(data):
    if data[:4] != b'\xca\xfe\xba\xbe':
        return []
    out = []
    n = int.from_bytes(data[8:10], 'big')
    i, k = 10, 1
    sizes = {3:4, 4:4, 5:8, 6:8, 7:2, 8:2, 9:4, 10:4, 11:4, 12:4,
             15:3, 16:2, 17:4, 18:4, 19:2, 20:2}
    while k < n and i < len(data):
        tag = data[i]; i += 1
        if tag == 1:
            ln = int.from_bytes(data[i:i+2], 'big'); i += 2
            out.append(data[i:i+ln].decode('utf-8', 'ignore')); i += ln
        elif tag in sizes:
            i += sizes[tag]
            if tag in (5, 6): k += 1
        else:
            break
        k += 1
    return out

def main(roots):
    exec_classes, endpoints, keymatches = [], {}, {}
    for root in roots:
        for dp, dn, fs in os.walk(root):
            for f in fs:
                if not f.endswith('.jar'): continue
                p = os.path.join(dp, f)
                try: z = zipfile.ZipFile(p)
                except Exception: continue
                for n in z.namelist():
                    if not n.endswith('.class'): continue
                    try: cs = consts(z.read(n))
                    except Exception: continue
                    joined = ' '.join(cs)
                    if re.search(r'java/lang/Runtime|ProcessBuilder', joined):
                        exec_classes.append((p, n, cs))
                    for s in cs:
                        if re.match(r'^/[A-Za-z][\w./{}-]{3,60}$', s) and not s.startswith('/com/') and not s.startswith('/org/'):
                            endpoints.setdefault(s, set()).add(os.path.basename(p))
                        for kw in ('mac_not_match', 'no_cmd_match', 'FactoryMode', 'TelnetEnable', 'webFacEntry'):
                            if kw.lower() in s.lower():
                                keymatches.setdefault(kw, set()).add(os.path.basename(p))
    print(f'=== 命令执行相关类 ({len(exec_classes)}) ===')
    for p, n, cs in exec_classes:
        hits = [s for s in cs if re.search(r'(?i)/bin/sh|/sbin/|exec|runtime|processbuilder|reboot|kill|iptables|ping|shell|route|ifconfig|cmcli|sidbg|sendcmd|telnet|factory|password|passwd|cmdline', s)]
        print(f'\n--- {os.path.basename(p)} :: {n}')
        for s in hits[:30]: print('   ', s[:180])
    print(f'\n=== HTTP 路径字符串 ({len(endpoints)}) ===')
    for s, jars in sorted(endpoints.items()):
        print(f'  {s:55} {", ".join(sorted(jars)[:2])}')
    print('\n=== 关键协议字符串 ===')
    for k, jars in keymatches.items(): print(' ', k, sorted(jars))

if __name__ == '__main__':
    main(sys.argv[1:] or ['.'])
