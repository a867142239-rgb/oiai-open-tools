#!/usr/bin/env python3
"""oiai 合规哨兵：电商文案合规拦截（本地规则库，零依赖）。

用法:
  python3 check.py "文案内容"
  echo "文案" | python3 check.py
  python3 check.py --file 文案.txt
退出码: 0=通过, 1=有风险命中, 2=用法错误
"""
import json
import os
import sys

LEVEL_ORDER = {"critical": 3, "high": 2, "medium": 1}
LEVEL_LABEL = {"critical": "严重（可能下架/处罚）", "high": "高（大概率被平台拦截）", "medium": "中（建议修改）"}


def load_rules():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rules.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def check(text, rules):
    hits = []
    for cat in rules["categories"]:
        for word in cat["words"]:
            start = 0
            while True:
                idx = text.find(word, start)
                if idx < 0:
                    break
                hits.append({
                    "word": word,
                    "category": cat["name"],
                    "level": cat["level"],
                    "basis": cat["basis"],
                    "suggestion": cat["suggestion"],
                    "context": text[max(0, idx - 12): idx + len(word) + 12],
                })
                start = idx + len(word)
    hits.sort(key=lambda h: -LEVEL_ORDER[h["level"]])
    return hits


def main():
    args = sys.argv[1:]
    if args and args[0] == "--file":
        if len(args) < 2:
            print("用法: check.py --file 文案.txt", file=sys.stderr)
            return 2
        with open(args[1], encoding="utf-8") as f:
            text = f.read()
    elif args:
        text = " ".join(args)
    elif not sys.stdin.isatty():
        text = sys.stdin.read()
    else:
        print(__doc__)
        return 2

    rules = load_rules()
    hits = check(text, rules)
    if not hits:
        print(f"✅ 通过：未命中规则库 v{rules['version']}（{sum(len(c['words']) for c in rules['categories'])} 条词）。")
        print("提示：规则库不能替代平台审核与人工终审，功效类宣称仍须核对资质。")
        return 0

    worst = hits[0]["level"]
    print(f"⚠️ 命中 {len(hits)} 处，最高风险：{LEVEL_LABEL[worst]}")
    for i, h in enumerate(hits, 1):
        print(f"\n{i}. [{LEVEL_LABEL[h['level']]}] 「{h['word']}」— {h['category']}")
        print(f"   上下文：…{h['context']}…")
        print(f"   依据：{h['basis']}")
        print(f"   改法：{h['suggestion']}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
