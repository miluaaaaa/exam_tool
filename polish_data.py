#!/usr/bin/env python3
"""Polish data.json: eliminate all truncated/ugly cloze distractors,
deduplicate exact duplicate MCQs, and append classic final-exam calculation problems."""
import json
import random
import re
from pathlib import Path

DATA_JSON = Path(__file__).resolve().parent / "coa_webapp" / "data.json"

CLEAN_TERMS = [
    "主存", "外存", "辅存", "Cache", "寄存器", "快表", "页表", "缺页", "虚页号", "实页号",
    "基址寄存器", "变址寄存器", "程序计数器", "指令寄存器", "标志寄存器", "通用寄存器",
    "有效地址", "偏移量", "基准地址", "入口地址", "物理地址", "虚拟地址", "MAR", "MDR", "PC", "IR", "ALU", "CU",
    "阶码", "尾数", "原码", "补码", "反码", "移码", "真值", "机器数", "机器字长", "存储字长",
    "操作码", "地址码", "操作数", "数据通路", "运算器", "控制器", "硬连线", "微程序",
    "控制信号", "指令译码", "取指令", "流水线", "时钟周期", "机器周期", "指令周期",
    "结构冒险", "数据冒险", "控制冒险", "局部性", "SRAM", "DRAM", "周期性刷新",
    "独立编址", "统一编址", "中断向量", "向量中断", "中断向量表", "向量地址",
    "关中断", "保护现场", "恢复现场", "DMA方式", "程序查询", "中断方式",
    "RISC", "CISC", "CPI", "MIPS", "写直达", "写回", "写分配", "非写分配", "存储保护",
    "直接寻址", "间接寻址", "相对寻址", "基址寻址", "变址寻址", "寄存器寻址", "立即寻址",
    "直接映射", "全相联映射", "组相联映射", "链式查询", "计数器定时查询", "独立请求",
    "同步通信", "异步通信", "半同步通信", "分离式通信", "双符号位", "规格化", "对阶",
    "时间局部性", "空间局部性", "地址复用", "旁路转发", "分支预测", "位扩展", "字扩展",
    "高位交叉", "低位交叉", "水平型微指令", "垂直型微指令", "控制存储器", "奇偶校验", "海明码"
]

UGLY_RE = re.compile(r"(令使用|从内存中取|二进制只有|使用两个稳定|让两个|使尾数|现实中带|中给出|的宽度|所占的|用来表示)")

CALC_LESSON = {
    "lesson": "专题：期末必考计算分析题（含分步解答）",
    "stars": "★★★ 必考 20~25 分",
    "points": [
        "【题1 · CPU 性能与时钟频率】程序 P 在机器 A（400MHz）上运行需 10s。设计机器 B 希望运行只需 6s，且 B 的时钟周期数是 A 的 1.2 倍。求 B 的时钟频率应为 A 的多少倍？\n解答：由 CPU 时间 T = 时钟周期数 / 主频，得 T_A / T_B = (C_A / f_A) / (C_B / f_B) = (C_A / C_B) × (f_B / f_A)。代入 10/6 = (1/1.2) × (f_B / f_A) ⇒ f_B / f_A = (10/6) × 1.2 = 2 倍（即 B 主频需 800MHz）。",
        "【题2 · 混合指令 CPI 与 MIPS】主频 1GHz，2×10^5 条指令，四类指令比例与 CPI 为：算术逻辑 60%(CPI=1)、Load/Store 18%(CPI=2)、转移 12%(CPI=4)、Cache 缺失访存 10%(CPI=8)。求 CPI、MIPS 与执行时间。\n解答：① CPI = 0.6×1 + 0.18×2 + 0.12×4 + 0.1×8 = 0.6 + 0.36 + 0.48 + 0.8 = 2.24；② MIPS = 主频(MHz) / CPI = 1000 / 2.24 ≈ 446.43 MIPS；③ 执行时间 T = (2×10^5 × 2.24) / 10^9 = 4.48×10^-4 s = 0.448 ms。",
        "【题3 · 编译优化前后 CPI 对比】原程序 A/B/C/D 四类指令占比 43%/21%/12%/24%，CPI 分别为 1/2/2/2。优化后 A 类指令条数减少 50%，其余不变。求优化前后 CPI 及 50MHz 下的 MIPS。\n解答：① 优化前 CPI = 0.43×1 + (0.21+0.12+0.24)×2 = 0.43 + 1.14 = 1.57，MIPS = 50 / 1.57 ≈ 31.85；② 优化后总指令数变为 1 - 0.215 = 0.785，总周期数变为 0.215×1 + 0.57×2 = 1.355 ⇒ 新 CPI = 1.355 / 0.785 ≈ 1.73，新 MIPS = 50 / 1.73 ≈ 28.90（注意：总周期数从 1.57 降到 1.355，程序实际变快了，但 MIPS 反而下降，说明 MIPS 不能单独衡量性能）。",
        "【题4 · 三地址指令格式与访存次数】某机器字长 32 位，三地址指令，8 种寻址方式，60 种操作，操作数在 2K 主存内，结果在 1K 主存内。求指令最少位数与直接寻址最多访存次数。\n解答：① 操作码 60 种需 ⌈log2(60)⌉ = 6 位；② 每个地址含 3 位寻址方式（8种），2 个源操作数各需 11 位（2K=2^11），目的操作数需 10 位（1K=2^10）；③ 总位数 = 6 + (3+11)×2 + (3+10) = 6 + 28 + 13 = 47 位（按 32 位字长需双字长 64 位指令）；④ 直接寻址执行一条指令最多访存：取指令 2 次（双字长）+ 取 2 个源操作数 2 次 + 存 1 个结果 1 次 = 5 次。",
        "【题5 · Cache 地址划分与总容量】主存按字节编址，32 位地址，Cache 数据区容量 32KB，块大小 64B，4 路组相联，采用写回法+LRU，含有效位与脏位。求 Tag/Index/Offset 位数与总容量。\n解答：① 块内偏移 Offset = log2(64) = 6 位；② Cache 总行数 = 32KB / 64B = 512 行，组数 = 512 / 4 = 128 组 ⇒ 组索引 Index = log2(128) = 7 位；③ 标记位 Tag = 32 - 7 - 6 = 19 位；④ 每行额外控制位 = 1(有效) + 1(脏位) + 2(4路LRU) + 19(Tag) = 23 位 ⇒ Cache 总容量 = 512 × (64×8 + 23) = 512 × 535 bit = 273,920 bit。"
    ]
}


def main():
    d = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    rng = random.Random(20261215)

    # 1. Deduplicate exact/near-duplicate choices (keep the one with longer explanation)
    dedup = {}
    order = []
    for q in d["choices"]:
        key = re.sub(r"\W+", "", q["stem"])[:25]
        if key not in dedup:
            dedup[key] = q
            order.append(key)
        else:
            if len(q.get("explanation") or "") > len(dedup[key].get("explanation") or ""):
                dedup[key] = q
    d["choices"] = [dedup[k] for k in order]

    # 2. Clean all ugly/truncated distractors across all 340 variants
    replaced = 0
    for q in d["cloze"]:
        for v in q["variants"]:
            for b in v["blanks"]:
                ans = b["answer"]
                new_opts = [ans]
                for o in b["options"]:
                    if o == ans:
                        continue
                    if UGLY_RE.search(o) or len(o) > 14 or o in new_opts:
                        replaced += 1
                        continue
                    new_opts.append(o)
                # Fill up to 4 unique clean options
                if len(new_opts) < 4:
                    cands = [t for t in CLEAN_TERMS if t != ans and t not in new_opts and abs(len(t) - len(ans)) <= 4]
                    if len(cands) < 4 - len(new_opts):
                        cands = [t for t in CLEAN_TERMS if t != ans and t not in new_opts]
                    new_opts.extend(rng.sample(cands, 4 - len(new_opts)))
                rng.shuffle(new_opts)
                b["options"] = new_opts

    # 3. Append calculation lesson if not already present
    lessons = [ls for ls in d.get("lessons", []) if not ls["lesson"].startswith("专题：期末必考计算分析题")]
    lessons.append(CALC_LESSON)
    d["lessons"] = lessons

    d["meta"]["counts"]["choices"] = len(d["choices"])
    d["meta"]["counts"]["lessons"] = len(d["lessons"])
    DATA_JSON.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Polished data.json: choices={len(d['choices'])}, cloze={len(d['cloze'])}, lessons={len(d['lessons'])}, ugly_distractors_replaced={replaced}")


if __name__ == "__main__":
    main()
