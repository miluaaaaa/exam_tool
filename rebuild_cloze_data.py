#!/usr/bin/env python3
"""Rebuild COA data.json with proper 4-option dense cloze blanks (matching ref_system)
and without 408 traps."""
import json
import random
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT_DIR = BASE / "coa_webapp"
DATA_JSON = OUT_DIR / "data.json"

# Domain-specific COA term pool for plausible distractors
COA_TERM_POOL = [
    "主存", "外存", "辅存", "Cache", "寄存器", "快表", "页表", "缺页", "虚页号", "实页号",
    "基址寄存器", "变址寄存器", "程序计数器", "指令寄存器", "标志寄存器", "通用寄存器",
    "有效地址", "偏移量", "基准地址", "入口地址", "内存地址", "物理地址", "虚拟地址",
    "阶码", "尾数", "原码", "补码", "反码", "移码", "真值", "机器数", "机器字长",
    "操作码", "地址码", "操作数", "数据通路", "运算器", "控制器", "硬连线", "微程序",
    "组合逻辑电路", "控制信号", "指令译码", "取指令", "流水线", "时钟周期", "机器周期",
    "结构冒险", "数据冒险", "控制冒险", "局部性", "SRAM", "DRAM", "周期性刷新",
    "独立编址", "统一编址", "I/O 接口", "中断向量", "向量中断", "中断向量表", "向量地址",
    "关中断", "保护现场", "恢复现场", "DMA 方式", "程序查询", "中断 I/O", "串行", "并行",
    "RISC", "CISC", "CPI", "MIPS", "CF", "OF", "ZF", "SF", "PF", "AF",
    "写直达", "写回", "写分配", "非写分配", "数据缓冲", "格式转换", "对齐", "规整",
    "范围", "精度", "二进制", "八进制", "十六进制", "存储保护", "高速小容量", "慢速大容量",
    "加长", "缩短", "直接寻址", "间接寻址", "相对寻址", "基址寻址", "变址寻址", "寄存器寻址",
    "立即寻址", "优先级", "硬件", "软件", "开关电路", "逻辑运算"
]

# Sorted longest-first so regex prefers longer exact terms
SORTED_TERMS = sorted(set(COA_TERM_POOL), key=len, reverse=True)
TERM_PATTERN = re.compile("|".join(re.escape(t) for t in SORTED_TERMS))


def build_dense_cloze(item, rng):
    """Turn a term or short-answer item into dense 【空1】..【空k】 with 4 options per blank."""
    answer = item["answer"]
    matches = list(TERM_PATTERN.finditer(answer))

    # Deduplicate overlapping and pick up to 8 blanks spread across the answer
    selected = []
    last_end = -1
    for m in matches:
        if m.start() >= last_end:
            selected.append(m)
            last_end = m.end()

    # If too many blanks (>8), subsample evenly to keep high density without clutter
    if len(selected) > 8:
        step = len(selected) / 8.0
        selected = [selected[int(i * step)] for i in range(8)]

    # If very few keyword matches (<2), also mask a meaningful Chinese phrase (3-6 chars)
    if len(selected) < 2:
        extra = list(re.finditer(r"[\u4e00-\u9fa5]{3,6}", answer))
        for m in extra:
            if all(m.end() <= s.start() or m.start() >= s.end() for s in selected):
                selected.append(m)
                if len(selected) >= 3:
                    break
        selected.sort(key=lambda m: m.start())

    cloze_parts = []
    blanks = []
    cursor = 0
    for idx, m in enumerate(selected, 1):
        cloze_parts.append(answer[cursor:m.start()])
        cloze_parts.append(f"【空{idx}】")
        cursor = m.end()
        ans_text = m.group(0)

        # Pick 3 plausible distractors of similar length
        cands = [t for t in COA_TERM_POOL if t != ans_text and abs(len(t) - len(ans_text)) <= 3]
        if len(cands) < 3:
            cands = [t for t in COA_TERM_POOL if t != ans_text]
        distractors = rng.sample(cands, 3)
        opts = [ans_text] + distractors
        rng.shuffle(opts)
        blanks.append({
            "blank_no": idx,
            "answer": ans_text,
            "options": opts,
        })
    cloze_parts.append(answer[cursor:])

    return {
        "id": item["id"],
        "type": item["type"],
        "title": item["title"],
        "answer": answer,
        "cloze_text": "".join(cloze_parts),
        "blanks": blanks,
    }


def main():
    old = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    rng = random.Random(20261215)

    cloze_items = []
    for t in old["terms"]:
        cloze_items.append(build_dense_cloze(t, rng))
    for s in old["shorts"]:
        cloze_items.append(build_dense_cloze(s, rng))

    new_data = {
        "meta": {
            "title": "计算机组成原理 · 期末刷题系统",
            "version": "2026.12-v2",
            "counts": {
                "choices": len(old["choices"]),
                "cloze": len(cloze_items),
                "terms": len(old["terms"]),
                "shorts": len(old["shorts"]),
                "total_blanks": sum(len(x["blanks"]) for x in cloze_items),
            },
        },
        "choices": old["choices"],
        "cloze": cloze_items,
    }
    DATA_JSON.write_text(json.dumps(new_data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Updated {DATA_JSON}: choices={len(old['choices'])}, "
        f"cloze={len(cloze_items)} (total blanks={new_data['meta']['counts']['total_blanks']})"
    )


if __name__ == "__main__":
    main()
