#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把 dict-work/翻译表-3.0.7.py 的 TERMS 合入 alecaframe-zh-cn.js：
在最后一个 Object.assign(translations, {...}) 块之后追加一个新的
Object.assign 块，标记为 [ZH-CN-3.0.7-maint] 维护块。
不覆盖既有词条；重复键跳过并报告。
"""
import re
import sys
from pathlib import Path

ZH = Path(r"C:\Users\10292\Apps\AlecaFrame-ZH")
MAIN = ZH / "alecaframe-zh-cn.js"
_ns = {}
exec((ZH / "dict-work" / "翻译表-3.0.7.py").read_text(encoding="utf-8"), _ns)
TERMS, SKIP = _ns["TERMS"], _ns["SKIP"]

MARK = "Object.assign(translations, { /* [ZH-CN-3.0.7-maint] */"


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def main():
    s = MAIN.read_text(encoding="utf-8", errors="ignore")

    # 既有词条（含全部 Object.assign 块）
    existing = {}
    m = re.search(r"const translations\s*=\s*\{", s)
    depth = 0; i = s.find("{", m.start()); in_str = False; quote = ""
    j = i
    while j < len(s):
        ch = s[j]
        if in_str:
            if ch == "\\":
                j += 2
                continue
            if ch == quote:
                in_str = False
        else:
            if ch in "\"'":
                in_str = True; quote = ch
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    break
        j += 1
    body = s[i + 1 : j]
    existing.update(dict(re.findall(r'"((?:[^"\\]|\\.)*)"\s*:\s*"((?:[^"\\]|\\.)*)"', body)))
    for m in re.finditer(r"Object\.assign\(translations,\s*\{", s):
        i = s.find("{", m.start())
        depth = 0; in_str = False; quote = ""
        k = i
        while k < len(s):
            ch = s[k]
            if in_str:
                if ch == "\\":
                    k += 2
                    continue
                if ch == quote:
                    in_str = False
            else:
                if ch in "\"'":
                    in_str = True; quote = ch
                elif ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        break
            k += 1
        existing.update(dict(re.findall(r'"((?:[^"\\]|\\.)*)"\s*:\s*"((?:[^"\\]|\\.)*)"', s[i + 1 : k])))

    # 过滤：跳过已存在键、SKIP、空值
    added, skipped, empty = [], [], []
    for k, v in TERMS.items():
        if not v or not v.strip():
            empty.append(k)
            continue
        if k in SKIP:
            skipped.append(k)
            continue
        if k in existing:
            skipped.append(k)
            continue
        added.append((k, v))

    if MARK in s:
        print("维护块已存在，先移除旧维护块再重新合入")
        s = re.sub(
            r"Object\.assign\(translations, \{ /\* \[ZH-CN-3\.0\.7-maint\] \*/[\s\S]*?\}\);",
            "",
            s,
        )

    # 找最后一个 Object.assign(translations, {...}) 的位置，插到其后
    last = None
    for m in re.finditer(r"Object\.assign\(translations,\s*\{", s):
        i = s.find("{", m.start())
        depth = 0; in_str = False; quote = ""
        k = i
        while k < len(s):
            ch = s[k]
            if in_str:
                if ch == "\\":
                    k += 2
                    continue
                if ch == quote:
                    in_str = False
            else:
                if ch in "\"'":
                    in_str = True; quote = ch
                elif ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        break
            k += 1
        last = k  # 结束的 } 之后是 );

    insert_pos = s.find(");", last) + 2
    lines = ["  Object.assign(translations, { /* [ZH-CN-3.0.7-maint] */"]
    for k, v in added:
        lines.append(f'    "{esc(k)}": "{esc(v)}",')
    lines.append("  });")
    block = "\n" + "\n".join(lines) + "\n"

    s2 = s[:insert_pos] + block + s[insert_pos:]
    MAIN.write_text(s2, encoding="utf-8")
    print(f"合入 {len(added)} 条；跳过已存在/SKIP {len(skipped)} 条；空值 {len(empty)} 条")
    if empty:
        print("空值键:", empty[:10])
    return 0


if __name__ == "__main__":
    sys.exit(main())
