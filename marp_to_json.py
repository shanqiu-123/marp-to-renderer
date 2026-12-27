#!/usr/bin/env python3
"""marp_to_json.py — Marp 草稿 md -> slide-renderer JSON 契约转换器

用法:
    python marp_to_json.py content.md out_dir/

映射规则（对齐 slide-renderer 全屏叙事暗色版 spec v1）:
    <!-- _class: cover -->    h5->kicker  h1->title
    <!-- _class: content -->  h5->kicker  h2->title  li->points(<=3)
    <!-- _class: kpi -->      h5->kicker  h2->title  h1->kpi.value  段落->kpi.label
    <!-- _class: closing -->  h5->kicker  h2->title
    其余普通段落 -> note；section/total_sections 自动编号
"""
import json
import re
import sys
from pathlib import Path

CLASS_LINE = re.compile(r"<!--\s*_class:\s*([\w-]+)\s*-->")
ANY_COMMENT = re.compile(r"<!--.*?-->")


def strip_front_matter(lines):
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                return lines[i + 1:], lines[1:i]
        return [], lines
    return lines, []


def split_slides(lines):
    slides, cur = [], []
    for ln in lines:
        if ln.strip() == "---":
            slides.append(cur)
            cur = []
        else:
            cur.append(ln)
    if any(s.strip() for s in cur):
        slides.append(cur)
    return [s for s in slides if any(x.strip() for x in s)]


def parse_slide(block, section, total):
    cls = "content"
    page = {}
    points, paras = [], []
    for ln in block:
        s = ln.strip()
        if not s:
            continue
        m = CLASS_LINE.search(s)
        if m:
            cls = m.group(1)
            continue
        if ANY_COMMENT.fullmatch(s):
            continue
        if s.startswith("##### "):
            page["kicker"] = s[6:].strip()
        elif s.startswith("## "):
            page["title"] = s[3:].strip()
        elif s.startswith("# "):
            page.setdefault("_hero", s[2:].strip())
        elif s.startswith("- ") or s.startswith("* "):
            points.append(s[2:].strip())
        else:
            paras.append(s)
    page["points"] = points[:3]
    page["_class"] = cls
    page["_paras"] = paras
    page["_section"] = section
    page["_total"] = total
    return page


def to_contract(page):
    cls = page["_class"]
    d = {}
    if page.get("kicker"):
        d["kicker"] = page["kicker"]
    if cls == "kpi":
        d["title"] = page.get("title")
        d["kpi"] = {"value": page.get("_hero") or page.get("title"),
                    "label": page["_paras"][0] if page["_paras"] else ""}
        if not d["kpi"]["value"]:
            raise ValueError("kpi 页缺少 h1 大数字: %s" % d["title"])
    else:
        d["title"] = page.get("_hero") or page.get("title")
        if page["points"]:
            d["points"] = page["points"]
        if cls != "content" and page["_paras"]:
            d["note"] = page["_paras"][-1]
    d["section"] = page["_section"]
    d["total_sections"] = page["_total"]
    if not d["title"]:
        raise ValueError("页面缺少标题(h1/h2)，class=%s" % cls)
    return d


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    src, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    lines = src.read_text(encoding="utf-8").splitlines()
    lines, _fm = strip_front_matter(lines)
    blocks = split_slides(lines)
    total = len(blocks)
    outs = []
    for idx, block in enumerate(blocks, 1):
        page = parse_slide(block, idx, total)
        d = to_contract(page)
        path = out_dir / ("page-%02d.json" % idx)
        path.write_text(json.dumps(d, ensure_ascii=False) + "\n", encoding="utf-8")
        outs.append((path, d["title"]))
    for p, t in outs:
        print("%s  <-  %s" % (p.name, t))
    print("CONVERTED=%d" % len(outs))


if __name__ == "__main__":
    main()
