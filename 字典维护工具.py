#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AlecaFrame-ZH 词库维护工具

用法：
  python 字典维护工具.py extract   # 提取当前 AlecaFrame 版本的全部界面文案
  python 字典维护工具.py diff      # 对比词库，输出缺口词条（.csv，含参考翻译列）
  python 字典维护工具.py stats     # 各页面覆盖率报告
  python 字典维护工具.py validate  # 校验 alecaframe-zh-cn.js 语法（可选 node --check）

路径常量按本机实际情况修改。
"""
import json
import re
import subprocess
import sys
from pathlib import Path

# ── 路径配置（按机器实际情况修改）────────────────────────────
ZH_ROOT = Path(r"C:\Users\10292\Apps\AlecaFrame-ZH")
MAIN_JS = ZH_ROOT / "alecaframe-zh-cn.js"
AF_WEB = Path(r"C:\Users\10292\AppData\Local\Overwolf\Extensions\afmcagbpgggkpdkokjhjkllpegnadmkignlonpjm")  # 版本目录自动探测
OUT_DIR = ZH_ROOT / "dict-work"
INJECTED_MAIN_JS = None  # 自动填充

# ── 与运行时 translateString 语义一致的串归一化 ─────────────
# 运行时先剥离首尾空白再匹配，且要求至少含一个 A-Za-z 才会翻译。
def extract_balanced_block(s: str, start: int) -> tuple:
    """从 start（指向 '{'）起配对闭合，跳过字符串字面量。返回 (end, body)。"""
    depth = 0
    j = start
    in_str = False
    quote = ""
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
                in_str = True
                quote = ch
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return j, s[start + 1 : j]
        j += 1
    return -1, ""


def parse_dict_entries(body: str) -> dict:
    """解析 `"key": "value"` 对，忽略注释与换行。"""
    pairs = re.findall(r'"((?:[^"\\]|\\.)*)"\s*:\s*"((?:[^"\\]|\\.)*)"', body)
    return {k: v for k, v in pairs}


def load_all_translations(js_path: Path = MAIN_JS) -> dict:
    """主词典 + 全部 Object.assign(translations, {...}) 追加块。"""
    s = js_path.read_text(encoding="utf-8", errors="ignore")
    result = {}
    m = re.search(r'const translations\s*=\s*\{', s)
    if m:
        i = s.find("{", m.start())
        end, body = extract_balanced_block(s, i)
        result.update(parse_dict_entries(body))
    for m in re.finditer(r'Object\.assign\(translations,\s*\{', s):
        i = s.find("{", m.start())
        end, body = extract_balanced_block(s, i)
        result.update(parse_dict_entries(body))
    return result


def find_af_version_dirs(web_root: Path):
    """列出版本目录（形如 3.0.7），按名称排序。"""
    if not web_root.exists():
        return []
    return sorted(
        (d for d in web_root.iterdir() if d.is_dir() and re.match(r"^\d+\.\d+\.\d+$", d.name)),
        key=lambda d: tuple(int(x) for x in d.name.split(".")),
    )


def html_visible_strings(html_path: Path) -> set:
    """提取 HTML 模板的可见文本节点（去 script/style/注释，按文本段切分）。"""
    s = html_path.read_text(encoding="utf-8", errors="ignore")
    s = re.sub(r"<script[\s\S]*?</script>", "", s)
    s = re.sub(r"<style[\s\S]*?</style>", "", s)
    s = re.sub(r"<!--[\s\S]*?-->", "", s)
    text = re.sub(r"<[^>]+>", "\n", s)
    out = set()
    for line in text.split("\n"):
        w = re.sub(r"\s+", " ", line).strip()
        # 运行时 translateString 会剥首尾空白；此处只统计首字母大写短语（UI 文案特征）
        if re.match(r"^[A-Z][A-Za-z0-9 ,'\-\.:\(\)/%&+·]{2,60}$", w) and re.search(r"[A-Za-z]{3}", w):
            out.add(w)
    return out


def js_ui_strings(js_path: Path, limit_mb=4) -> set:
    """粗提 JS 里界面文案（双引号短语，作为 HTML 缺口的补充源）。"""
    s = js_path.read_text(encoding="utf-8", errors="ignore")[: limit_mb * 1024 * 1024]
    out = set()
    for m in re.finditer(r'"([A-Z][a-z]{2,}(?: [A-Za-z0-9%\-\.,:\'\(\)/]{1,30}){1,6})"', s):
        w = m.group(1).strip()
        if 3 <= len(w) <= 80:
            out.add(w)
    return out


def collect_strings(version_dir: Path) -> dict:
    """返回 {页面名: set(英文串)}。页面 = version_dir/web/main_parts/*.html + web 顶层 .html。"""
    pages = {}
    web = version_dir / "web"
    if not web.exists():
        return pages
    main_parts = web / "main_parts"
    files = list(main_parts.glob("*.html")) if main_parts.exists() else []
    files += list(web.glob("*.html"))
    for f in files:
        if f.name == "background.html":
            continue
        strs = html_visible_strings(f)
        if strs:
            pages[f.name] = strs
    return pages


def load_relic_ducats_keys() -> set:
    """遗物专用词库（Lith/Meso/Neo/Axi 纪元词等已在主词库，此处为交叉核对用）。"""
    p = ZH_ROOT / "alecaframe-zh-cn-relic-ducats.js"
    if not p.exists():
        return set()
    return set(load_all_translations(p).keys())


def cmd_extract() -> dict:
    version_dirs = find_af_version_dirs(AF_WEB)
    if not version_dirs:
        print("未找到 AlecaFrame 版本目录：", AF_WEB)
        sys.exit(1)
    latest = version_dirs[-1]
    print(f"目标版本目录: {latest}")
    global INJECTED_MAIN_JS
    INJECTED_MAIN_JS = latest / "web" / "assets" / "js" / "alecaframe-zh-cn.js"
    pages = collect_strings(latest)
    OUT_DIR.mkdir(exist_ok=True)
    out_file = OUT_DIR / f"strings-{latest.name}.json"
    payload = {name: sorted(strs) for name, strs in pages.items()}
    out_file.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    total = sum(len(v) for v in pages.values())
    print(f"提取完成：{len(pages)} 个页面，{total} 条串 → {out_file}")
    return pages


def cmd_diff(translate_hint=True) -> list:
    version_dirs = find_af_version_dirs(AF_WEB)
    latest = version_dirs[-1]
    pages = cmd_extract() if not (OUT_DIR / f"strings-{latest.name}.json").exists() else \
        json.loads((OUT_DIR / f"strings-{latest.name}.json").read_text(encoding="utf-8"))
    pages = {k: set(v) for k, v in pages.items()}
    dictionary = load_all_translations()
    print(f"词库总词条: {len(dictionary)}")

    # 供人工初筛：匹配 dynamicRules 的串不算缺口
    dyn_patterns = [
        r"^\d+ days?$", r"^\d+ owned$", r"^\d+ new items? found$", r"^(.+) left$",
        r"^Simulation finished in .+$", r"^Trade with .+$", r"^Guest by .+$",
        r"^Create a .+ squad$", r"^\d+ results? shown\.?$", r"^\d+ copies$",
        r"^\d+x (Intact|Exceptional|Flawless|Radiant):$",
    ]

    gaps = []  # (页面, 串)
    for page, strs in sorted(pages.items()):
        for w in sorted(strs):
            if w in dictionary:
                continue
            if any(re.match(p, w, re.I) for p in dyn_patterns):
                continue
            gaps.append((page, w))

    OUT_DIR.mkdir(exist_ok=True)
    csv_path = OUT_DIR / f"缺口-{latest.name}.csv"
    with open(csv_path, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write("页面,英文原文,参考翻译(待校),备注\n")
        for page, w in gaps:
            f.write(f'{page},"{w}","",""\n')
    print(f"缺口：{len(gaps)} 条 → {csv_path}")
    # 页面分布
    from collections import Counter
    c = Counter(p for p, _ in gaps)
    for p, n in c.most_common():
        print(f"  {p}: {n}")
    return gaps


def cmd_stats():
    version_dirs = find_af_version_dirs(AF_WEB)
    latest = version_dirs[-1]
    cached = OUT_DIR / f"strings-{latest.name}.json"
    pages = {k: set(v) for k, v in json.loads(cached.read_text(encoding="utf-8")).items()} if cached.exists() else collect_strings(latest)
    dictionary = load_all_translations()
    rows = []
    for page, strs in sorted(pages.items()):
        hit = sum(1 for w in strs if w in dictionary)
        rows.append((page, hit, len(strs), hit * 100 // max(len(strs), 1)))
    rows.sort(key=lambda r: r[3])
    print(f"{'页面':<38}{'命中':>5}{'总数':>6}{'覆盖率':>6}")
    for name, hit, total, pct in rows:
        bar = "█" * (pct // 8)
        print(f"{name:<38}{hit:>5}{total:>6}{pct:>5}% {bar}")
    overall_hit = sum(r[1] for r in rows)
    overall_total = sum(r[2] for r in rows)
    print(f"\n总体: {overall_hit}/{overall_total} = {overall_hit*100//max(overall_total,1)}%")


def cmd_validate():
    # 1) 用与运行时一致的解析器全量解析词库文件
    s = MAIN_JS.read_text(encoding="utf-8", errors="ignore")
    problems = []
    # 快速括号配对整体平衡
    depth = 0
    for idx, ch in enumerate(s):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                line = s[:idx].count("\n") + 1
                problems.append(f"第 {line} 行附近出现多余的 '}}' ")
                break
    if depth != 0:
        problems.append(f"花括号不平衡（净差 {depth}）")

    d = load_all_translations()
    print(f"词库解析成功: {len(d)} 条词条")
    empty = [k for k, v in d.items() if not v]
    if empty:
        problems.append(f"空翻译值 {len(empty)} 条: " + ", ".join(empty[:5]))
    same = [k for k, v in d.items() if k == v and re.search(r"[A-Za-z]{3}", k)]
    if same:
        problems.append(f"键值相同(疑似未翻) {len(same)} 条: " + ", ".join(same[:5]))

    # 2) node --check（若可用）
    try:
        r = subprocess.run(["node", "--check", str(MAIN_JS)], capture_output=True, text=True, timeout=30)
        if r.returncode == 0:
            print("node --check: 语法 OK")
        else:
            problems.append("node --check 失败: " + (r.stderr or r.stdout)[:300])
    except (FileNotFoundError, subprocess.TimeoutExpired):
        print("（node 不可用，跳过 JS 语法检查）")

    if problems:
        print("发现问题:")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    print("校验通过，未发现问题")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "stats"
    if cmd == "extract":
        cmd_extract()
    elif cmd == "diff":
        cmd_diff()
    elif cmd == "stats":
        cmd_stats()
    elif cmd == "validate":
        cmd_validate()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
