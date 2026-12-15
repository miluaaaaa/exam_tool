#!/usr/bin/env python3
"""Build structured JSON data and self-contained static HTML web app for COA Final Exam."""
import json
import os
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT_DIR = BASE / "coa_webapp"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_choices():
    p = BASE / "coa_sources/计算机组成原理_开源选择题库精选包/02_计组核心必刷选择题合并库_275题结构化数据.json"
    raw = json.loads(p.read_text(encoding="utf-8"))
    questions = []
    for idx, q in enumerate(raw["questions"], 1):
        opts = q.get("options") or {}
        clean_opts = {}
        for k in ["A", "B", "C", "D"]:
            if k in opts and str(opts[k]).strip():
                clean_opts[k] = str(opts[k]).strip()
        questions.append({
            "id": q.get("id") or f"Q{idx:03d}",
            "chapter": q.get("chapter") or "综合",
            "source": q.get("source") or "",
            "year": q.get("year"),
            "stem": (q.get("stem") or "").strip(),
            "options": clean_opts,
            "answer": (q.get("answer") or "").strip().upper(),
            "explanation": (q.get("explanation") or "").strip(),
        })
    return questions


def parse_best_pdf():
    text = Path("/tmp/coa_best.txt").read_text(encoding="utf-8")
    text = text.replace("\x0c", "\n")
    parts = text.split("简答题（6 个，共 30 分）：")
    term_block = parts[0]
    short_block = parts[1] if len(parts) > 1 else ""

    # Parse terms
    terms = []
    term_lines = [l.strip() for l in term_block.splitlines() if l.strip()]
    merged_terms = []
    for line in term_lines:
        if line.startswith("名词解释"):
            continue
        if re.match(r"^[\u4e00-\u9fa5A-Za-z0-9/ ]{2,14}\s*：", line):
            merged_terms.append(line)
        elif merged_terms:
            merged_terms[-1] += line
    for i, item in enumerate(merged_terms, 1):
        name, _, desc = item.partition("：")
        terms.append({
            "id": f"TERM-{i:02d}",
            "type": "名词解释",
            "title": name.strip(),
            "answer": desc.strip(),
        })

    # Parse short answers (1. to 30.)
    shorts = []
    cur_num = None
    cur_lines = []
    for raw_line in short_block.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        m = re.match(r"^(\d{1,2})\.\s*(.+)$", line)
        if m and int(m.group(1)) == (len(shorts) + (1 if cur_num is None else 2)):
            if cur_num is not None:
                shorts.append((cur_num, cur_lines))
            cur_num = int(m.group(1))
            cur_lines = [m.group(2)]
        else:
            if cur_num is not None:
                cur_lines.append(line)
    if cur_num is not None:
        shorts.append((cur_num, cur_lines))

    short_items = []
    for num, lines in shorts:
        # First sentence(s) ending with ? or ？ is the question
        full = "\n".join(lines)
        # Find where question ends
        q_lines = []
        a_lines = []
        in_q = True
        for ln in lines:
            if in_q:
                q_lines.append(ln)
                if ln.endswith("？") or ln.endswith("?"):
                    in_q = False
            else:
                a_lines.append(ln)
        if not a_lines and len(q_lines) > 1:
            a_lines = q_lines[1:]
            q_lines = [q_lines[0]]
        q_text = "".join(q_lines).strip()
        a_text = "\n".join(a_lines).strip()
        # Fix known typo in Q27
        if num == 27 and "直接访问 CPU" in a_text:
            a_text = a_text.replace("直接访问 CPU", "直接访问主存（原笔记笔误为CPU，已校对）")
        short_items.append({
            "id": f"SHORT-{num:02d}",
            "type": "简答题",
            "title": q_text,
            "answer": a_text,
        })

    return terms, short_items


def parse_traps_docx():
    text = Path("/tmp/coa_traps.txt").read_text(encoding="utf-8")
    traps = []
    cur = None
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        m = re.match(r"^(co-[a-z]+-\d+)：(.+)$", line)
        if m:
            if cur:
                traps.append(cur)
            code, title = m.group(1), m.group(2).strip()
            # Map prefix to category
            prefix = code.split("-")[1]
            cat_map = {
                "perf": "第1章 性能与概述",
                "enc": "第2章 数据表示与运算",
                "add": "第2章 数据表示与运算",
                "cast": "第2章 数据表示与运算",
                "mul": "第2章 数据表示与运算",
                "div": "第2章 数据表示与运算",
                "fp": "第2章 数据表示与运算",
                "fadd": "第2章 数据表示与运算",
                "end": "第2章 数据表示与运算",
                "ham": "第2章 数据表示与运算",
                "cache": "第3章 存储系统",
                "mem": "第3章 存储系统",
                "map": "第3章 存储系统",
                "il": "第3章 存储系统",
                "ssd": "第3章 存储系统",
                "vm": "第3章 存储系统",
                "addr": "第4章 指令系统",
                "ctrl": "第4章 指令系统",
                "frame": "第4章 指令系统",
                "risc": "第4章 指令系统",
                "dp": "第5章 中央处理器",
                "mw": "第5章 中央处理器",
                "pipe": "第5章 中央处理器",
                "hz": "第5章 中央处理器",
                "br": "第5章 中央处理器",
                "multi": "第5章 中央处理器",
                "bus": "第6章 总线",
                "dma": "第7章 输入/输出系统",
                "int": "第7章 输入/输出系统",
            }
            cur = {
                "id": code,
                "category": cat_map.get(prefix, "综合易错"),
                "title": title,
                "lines": [],
            }
        elif cur is not None:
            if line.startswith("===") or line.startswith("---"):
                continue
            cur["lines"].append(line)
    if cur:
        traps.append(cur)

    for t in traps:
        t["content"] = "\n".join(t.pop("lines")).strip()
    return traps


def main():
    choices = load_choices()
    terms, shorts = parse_best_pdf()
    traps = parse_traps_docx()

    dataset = {
        "meta": {
            "title": "计算机组成原理 · 期末刷题与背诵系统",
            "version": "2026.12",
            "counts": {
                "choices": len(choices),
                "terms": len(terms),
                "shorts": len(shorts),
                "traps": len(traps),
            },
        },
        "choices": choices,
        "terms": terms,
        "shorts": shorts,
        "traps": traps,
    }

    out_json = OUT_DIR / "data.json"
    out_json.write_text(json.dumps(dataset, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {out_json}:")
    print(f"  choices: {len(choices)}")
    print(f"  terms:   {len(terms)}")
    print(f"  shorts:  {len(shorts)}")
    print(f"  traps:   {len(traps)}")


if __name__ == "__main__":
    main()
