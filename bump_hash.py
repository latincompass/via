#!/usr/bin/env python3
"""刷新定义缓存哈希：给 index.html / 404.html 的 data-hash 追加后缀。

用法（在 via-site 目录下）：
    python bump_hash.py -latin6rgb-usb        # 改完 definitions/*.json 后跑一次
    python bump_hash.py --show                # 只查看当前哈希

原理：前端 syncStore() 用 #definition_hash 的 data-hash 判断定义缓存是否过期，
只有这个值变化时才会重新拉取 supported_kbs.json 并清空 definitions 缓存。
追加后缀即可让所有浏览器判定为"有更新"，无需改动任何业务逻辑。
"""
import re
import sys

FILES = ("index.html", "404.html")
PATTERN = re.compile(r'(id="definition_hash" data-hash=")([^"]+)(")')


def main() -> int:
    args = [a for a in sys.argv[1:]]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 0

    if args[0] == "--show":
        for f in FILES:
            m = PATTERN.search(open(f, encoding="utf-8").read())
            print(f, "->", m.group(2) if m else "(not found)")
        return 0

    suffix = args[0]
    if not suffix.startswith("-"):
        suffix = "-" + suffix

    for f in FILES:
        s = open(f, encoding="utf-8").read()
        m = PATTERN.search(s)
        if not m:
            print(f"[skip] {f}: #definition_hash not found")
            continue
        if m.group(2).endswith(suffix):
            print(f"[same] {f}: hash already ends with {suffix!r}, nothing to do")
            continue
        s2 = s[: m.start(2)] + m.group(2) + suffix + s[m.end(2):]
        open(f, "w", encoding="utf-8", newline="").write(s2)
        print(f"[ok]   {f}: {m.group(2)}  =>  {m.group(2) + suffix}")

    print("\n下一步: git add -A && git commit -m \"Bump definition hash\" && git push")
    print("浏览器端: 打开站点按 Ctrl+F5 硬刷新")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
