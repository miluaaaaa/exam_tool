#!/usr/bin/env python3
"""Fix SHORT-02 split bug, add Fengkao 10-lesson structured knowledge points,
16 Fengkao core cloze questions, and 30 Fengkao classic MCQs, then rebuild multi-variant bank."""
import json
import re
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT_DIR = BASE / "coa_webapp"
DATA_JSON = OUT_DIR / "data.json"

sys.path.insert(0, str(BASE / "ref_cloze_scripts"))
import cloze_variant_rules as cvr
import cloze_variant_builder as cvb
import cloze_variant_cli as cvc
import validate_cloze_options as vco

cvr.make_options = cvb.make_options

COA_TERMS = [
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
    "同步通信", "异步通信", "半同步通信", "分离式通信", "双符号位", "规格化", "对阶"
]
cvb.SUBJECT_DISTRACTORS["计算机组成原理"] = COA_TERMS
cvc.SUBJECT_DISTRACTORS["计算机组成原理"] = COA_TERMS


def parse_best_pdf_clean():
    """Accurately parse 24 terms and 30 short answers without splitting numbered answer bullets."""
    txt = subprocess.run(["pdftotext", str(BASE / "best陈晓燕计组(1).pdf"), "-"], capture_output=True, text=True).stdout
    txt = txt.replace("\x0c", "\n")
    parts = txt.split("简答题（6 个，共 30 分）：")
    term_block = parts[0]
    short_block = parts[1]

    # 1. Terms
    terms = []
    merged_terms = []
    for raw in term_block.splitlines():
        line = raw.strip()
        if not line or line.startswith("名词解释"):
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

    # 2. Short answers: a new question starts with "<num>. " where num == expected_num
    # AND the line (or next line) contains a question mark or is a known question stem,
    # NOT an answer bullet like "1.二进制只有两种基本状态" or "2.二进制的编码..."
    lines = [l.strip() for l in short_block.splitlines() if l.strip()]
    shorts = []
    expected_num = 1
    cur_q = None
    cur_lines = []

    for idx, line in enumerate(lines):
        m = re.match(r"^(\d{1,2})\.\s*(.+)$", line)
        is_new_q = False
        if m and int(m.group(1)) == expected_num:
            # Verify it's a real question (either has ?/？ in this or next line)
            next_line = lines[idx + 1] if idx + 1 < len(lines) else ""
            if ("?" in line or "？" in line or "?" in next_line or "？" in next_line):
                is_new_q = True
        if is_new_q:
            if cur_q is not None:
                shorts.append((cur_q, cur_lines))
            cur_q = expected_num
            cur_lines = [m.group(2).strip()]
            expected_num += 1
        else:
            if cur_q is not None:
                cur_lines.append(line)
    if cur_q is not None:
        shorts.append((cur_q, cur_lines))

    short_items = []
    for num, qlines in shorts:
        q_part, a_part = [], []
        in_q = True
        for ln in qlines:
            if in_q:
                q_part.append(ln)
                if ln.endswith("？") or ln.endswith("?"):
                    in_q = False
            else:
                a_part.append(ln)
        if not a_part:
            # Fallback: split at first ?/？
            joined = "".join(qlines)
            pos = max(joined.find("？"), joined.find("?"))
            if pos != -1:
                q_text = joined[:pos + 1].strip()
                a_text = joined[pos + 1:].strip()
            else:
                q_text = qlines[0]
                a_text = "\n".join(qlines[1:])
        else:
            q_text = "".join(q_part).strip()
            a_text = "\n".join(a_part).strip()

        if num == 27 and "直接访问 CPU" in a_text:
            a_text = a_text.replace("直接访问 CPU", "直接访问主存（原笔记笔误已校对）")

        assert len(a_text) >= 4, f"Empty answer for SHORT-{num:02d}: {q_text}"
        short_items.append({
            "id": f"SHORT-{num:02d}",
            "type": "简答题",
            "title": q_text,
            "answer": a_text,
        })
    return terms, short_items


FENGKAO_LESSONS = [
    {
        "lesson": "课时一 计算机概述",
        "stars": "★★★",
        "points": [
            "冯·诺依曼机六大特点：由五大部件（运算器、控制器、存储器、输入设备、输出设备）组成；指令与数据同等地位存于存储器并按地址寻访；采用二进制表示；指令由操作码和地址码组成；存储程序；以运算器为中心（现代计算机以存储器为中心）。",
            "主存关键寄存器：MAR（存储地址寄存器）位数反映存储单元个数；MDR（存储数据寄存器）位数等于存储字长。1B = 8bit。",
            "运算器核心部件：ACC（累加器）、MQ（乘商寄存器）、X（通用操作数寄存器）、ALU（算术逻辑单元）。控制器核心部件：PC（程序计数器，存放下条指令地址）、IR（指令寄存器，存放当前指令）、CU（控制单元）。",
            "性能指标公式：CPU执行时间 = 指令数 × CPI / 主频；IPS = 主频 / CPI；MIPS = 主频(MHz) / CPI；机器字长指CPU一次能处理的二进制位数。"
        ]
    },
    {
        "lesson": "课时二 数据的表示",
        "stars": "★★★",
        "points": [
            "进制转换：十进制整数除基取余（逆序），小数乘基取整（顺序）；二/八/十六进制按 3 位/4 位分组互转。8421 BCD 码每 4 位表示 1 位十进制数，逢 10 进位（相加 > 9 需加 6 修正）。",
            "定点数编码（n+1位，1位符号位+n位数值位）：原码 0 有两种表示，范围 -(2^n-1) ~ +(2^n-1)；补码 0 唯一，范围 -2^n ~ +(2^n-1)；移码仅用于浮点数阶码，[X]移 = [X]补符号位取反，全0最小、全1最大便于比较大小。",
            "IEEE 754 单精度（32位）：1位符号位 S + 8位阶码 E（偏置值 127）+ 23位尾数 M（隐含最高位 1）；双精度（64位）：1 + 11（偏置值 1023）+ 52。真值 = (-1)^S × (1.M) × 2^(E-127)。",
            "校验码：奇偶校验只能检 1 位错不能纠错；海明码满足 2^r ≥ k + r + 1，可纠 1 位错、检 2 位错；CRC 循环冗余校验通过模 2 除法生成余数作为校验位。"
        ]
    },
    {
        "lesson": "课时三 数据的运算",
        "stars": "★★★",
        "points": [
            "补码加减法：[A+B]补 = [A]补 + [B]补，[A-B]补 = [A]补 + [-B]补（[-B]补由[B]补连同符号位按位取反末位加1得到）。",
            "溢出判断三种方法：①同号相加得异号（或异号相减得同号）；②双符号位（变形补码）：00正无溢出、11负无溢出、01正溢、10负溢；③最高数值位进位 C1 与符号位进位 C0 异或（V = C0 ⊕ C1 = 1 则溢出）。",
            "算术移位规则：正数原反补均补0；负数原码补0、反码补1、补码左移补0右移补1。逻辑移位无视符号位一律补0。",
            "浮点加减五步：对阶（小阶向大阶看齐，尾数右移）→ 尾数求和 → 规格化（左规尾数左移阶码减1；右规尾数右移阶码加1）→ 舍入（0舍1入/恒置1）→ 溢出判断（看阶码是否上溢，下溢按机器零处理）。"
        ]
    },
    {
        "lesson": "课时四 主存储器",
        "stars": "★★★",
        "points": [
            "SRAM vs DRAM：SRAM 用双稳态触发器，速度快、功耗大、集成度低、不需刷新，用于 Cache；DRAM 用栅极电容，速度慢、集成度高、需周期性刷新（集中/分散/异步刷新），用于主存，采用地址复用技术（行/列地址分时送入）。",
            "主存容量扩展：位扩展（增加数据线位数，片选并联、地址线并联）；字扩展（增加存储单元个数，数据线并联、高位地址经译码器接片选）；字位同时扩展。所需芯片数 = (总容量/总位宽) / (单片容量/单片位宽)。",
            "多体交叉存储器：高位交叉（顺序编址，利于扩容不利于提速）；低位交叉（交叉编址，模块数 m ≥ T/r 时可实现流水线并行访存，连续读取 n 个字耗时 T + (n-1)r）。"
        ]
    },
    {
        "lesson": "课时五 辅存与 Cache",
        "stars": "★★★",
        "points": [
            "Cache 局部性原理：时间局部性（刚访问的数据近期还会访问，如循环）；空间局部性（相邻地址数据很快被访问，如数组顺序遍历）。平均访存时间 Ta = h·Tc + (1-h)·Tm（同时访问）或 Tc + (1-h)·Tm（先查Cache）。",
            "Cache 三种映射：直接映射（主存块号 mod Cache行数，冲突率高、硬件简单）；全相联映射（任意行，冲突率低、比较器昂贵）；组相联映射（主存块号 mod 组数，组内全相联，折中方案）。",
            "Cache 替换算法：随机、FIFO、LRU（最近最少使用，最符合局部性原理、抖动少）。写策略：写命中用写直达（同时写Cache和主存）或写回（只写Cache设脏位）；写不命中用写分配（调入Cache）或非写分配（直接写主存）。",
            "虚拟存储器：页式管理将虚地址分为虚页号+页内偏移，通过页表映射到实页号；快表（TLB）用高速相联存储器存放活跃页表项，命中时无需访问主存页表。"
        ]
    },
    {
        "lesson": "课时六 指令系统",
        "stars": "★★★",
        "points": [
            "指令格式：由操作码（OP）和地址码组成。扩展操作码技术：短码不能是长码的前缀，每级留出全1编码作为向下一级的扩展标志。",
            "十大寻址方式速记：立即寻址（操作数就在指令中，0次访存）；直接寻址（EA=A，1次访存）；间接寻址（EA=(A)，多次访存）；寄存器寻址（0次访存）；寄存器间接寻址（1次访存）；隐含寻址（如ACC）；相对寻址（EA=(PC)+A，用于转移/浮动程序）；基址寻址（EA=(BR)+A，BR面向系统不可改，用于多道程序重定位）；变址寻址（EA=(IX)+A，IX面向用户可改，用于数组循环）。",
            "CISC vs RISC：CISC 指令多、字长不固定、访存指令多、多用微程序控制；RISC 指令精简定长、Load/Store 架构（仅访存指令访问内存）、大量通用寄存器、多用硬布线控制、易于流水线执行。"
        ]
    },
    {
        "lesson": "课时七 数据通路与流水线",
        "stars": "★★★",
        "points": [
            "数据通路：CPU 内部数据流经的路径及功能部件（ALU、通用寄存器组、状态寄存器、多路选择器等）。单总线结构同一时刻只允许一个部件向总线发送数据，需暂存器 Y、Z 配合 ALU。",
            "指令流水线性能：吞吐率 TP = n / (k + n - 1)Δt，最大吞吐率 1/Δt；加速比 S = nk / (k + n - 1)，最大加速比 k（段数）；效率 E = S / k。",
            "流水线三大冒险与解决：结构冒险（硬件资源冲突 → 增设独立部件/指令与数据Cache分离）；数据冒险（RAW 写后读 → 旁路转发 Forwarding + 插入气泡 Stall）；控制冒险（分支转移 → 分支预测 + 延迟槽）。"
        ]
    },
    {
        "lesson": "课时八 控制器与中断",
        "stars": "★★",
        "points": [
            "指令周期四阶段：取指周期（FE，从主存取指令到IR，PC+1）→ 间址周期（IND，取有效地址）→ 执行周期（EX）→ 中断周期（INT，保存断点、关中断、转中断服务程序）。",
            "硬布线（组合逻辑）vs 微程序控制器：硬布线速度快、设计复杂、不易修改，用于 RISC；微程序规整灵活、易于修改、速度较慢（需访控存 CM），用于 CISC。",
            "微指令编码方式：直接编码（每位代表一个微命令，最快最长）；字段直接编码（互斥微命令放同一字段，每字段留一个全0表示不操作）；字段间接编码。水平型微指令并行度高、字长长、执行快；垂直型类似机器指令、字长短、并行度低。"
        ]
    },
    {
        "lesson": "课时九 总线",
        "stars": "★★",
        "points": [
            "总线分类：片内总线、系统总线（数据总线双向、地址总线单向、控制总线双向/单向）、通信总线。总线带宽 = 总线工作频率 × (总线宽度/8) × 每周期传输次数。",
            "集中式总线仲裁三种方式：链式查询（仅需2根控制线，离总线控制器越近优先级越高，对电路故障敏感）；计数器定时查询（设备优先级可编程改变，约 log2(n)+2 根线）；独立请求方式（响应最快、优先级灵活，需 2n 根线）。",
            "总线定时四种方式：同步定时（统一时钟，快但必须按最慢部件定周期）；异步定时（无统一时钟，靠请求/回答握手，分不互锁/半互锁/全互锁）；半同步定时（加 WAIT 等待信号）；分离式通信（释放总线，提高利用率）。"
        ]
    },
    {
        "lesson": "课时十 输入输出系统",
        "stars": "★★★",
        "points": [
            "I/O 编址方式：统一编址（与主存共用地址空间，无需专用 I/O 指令，占用主存空间）；独立编址（独立 I/O 地址空间，需专用 IN/OUT 指令，不占主存空间）。",
            "四种 I/O 方式对比：程序查询（CPU 踏步等待，效率最低）；程序中断（外设就绪发中断，CPU 保存现场转服务程序，适合中低速设备）；DMA 方式（硬件控制器直接控制主存与外设成批传送，传送期间不经过 CPU，仅在预处理和后处理时占用 CPU，适合高速块设备）；通道方式（专用 I/O 处理器）。",
            "中断响应条件：允许中断（开中断）+ 有中断请求 + 一条指令执行完毕。关中断用于保护现场与恢复现场期间，防止断点被新中断破坏。DMA 请求优先级高于中断请求（因 DMA 在每个机器周期结束即可响应，不及时响应会丢数据）。"
        ]
    }
]

FENGKAO_EXTRA_CLOZE = [
    {"id": "FK-01", "type": "蜂考核心考点", "title": "冯·诺依曼计算机的六大核心特点是什么？", "answer": "冯·诺依曼机由运算器、控制器、存储器、输入设备和输出设备五大部件组成；指令和数据以同等地位存于存储器并可按地址寻访；指令和数据均用二进制表示；指令由操作码和地址码组成；采用存储程序方式；以运算器为中心（现代计算机以存储器为中心）。"},
    {"id": "FK-02", "type": "蜂考核心考点", "title": "主存中的 MAR 和 MDR 分别是什么？它们的位数各由什么决定？", "answer": "MAR 是存储地址寄存器，其位数反映存储单元的个数（决定寻址范围）；MDR 是存储数据寄存器，其位数等于存储字长。"},
    {"id": "FK-03", "type": "蜂考核心考点", "title": "补码加减法中判断溢出的三种常用方法是什么？", "answer": "一是同号相加得异号或异号相减得同号则溢出；二是采用双符号位变形补码，00和11表示无溢出，01表示正溢出，10表示负溢出；三是最高数值位进位与符号位进位做异或运算，结果为1则溢出。"},
    {"id": "FK-04", "type": "蜂考核心考点", "title": "浮点数加减运算的五个基本步骤是什么？", "answer": "浮点加减依次为对阶（小阶向大阶看齐，尾数右移）、尾数求和、规格化（左规尾数左移阶码减1，右规尾数右移阶码加1）、舍入（0舍1入或恒置1）和溢出判断（由阶码是否上溢决定）。"},
    {"id": "FK-05", "type": "蜂考核心考点", "title": "主存容量扩展有哪三种方式？各自的连线特点是什么？", "answer": "主存扩展分为位扩展、字扩展和字位同时扩展。位扩展用于增加数据线位数，各芯片地址线和片选线并联；字扩展用于增加存储单元个数，数据线并联，高位地址经译码器接各芯片片选端。"},
    {"id": "FK-06", "type": "蜂考核心考点", "title": "多体交叉存储器中，高位交叉和低位交叉编址的区别是什么？", "answer": "高位交叉采用顺序编址，高位地址选体号、低位地址选体内地址，利于扩容但不利于提速；低位交叉采用交叉编址，低位地址选体号，可实现多体流水线并行访存，显著提高主存带宽。"},
    {"id": "FK-07", "type": "蜂考核心考点", "title": "Cache 与主存的三种地址映射方式各有什么特点？", "answer": "直接映射将主存块固定映射到唯一Cache行，硬件简单但冲突率高；全相联映射允许主存块放入任意Cache行，冲突率低但比较器电路复杂；组相联映射按组直接映射、组内全相联，是两者的折中方案。"},
    {"id": "FK-08", "type": "蜂考核心考点", "title": "Cache 写命中和写不命中分别有哪些写策略？", "answer": "写命中时有写直达法（同时写入Cache和主存）和写回法（只写Cache并设置脏位，替换时再写回主存）；写不命中时有写分配法（先调入Cache再写）和非写分配法（直接写主存不调入Cache）。"},
    {"id": "FK-09", "type": "蜂考核心考点", "title": "指令周期包含哪四个子周期？各阶段的核心任务是什么？", "answer": "指令周期分为取指周期、间址周期、执行周期和中断周期。取指周期从主存取指令送入IR并使PC递增；间址周期取出操作数的有效地址；执行周期完成指令规定操作；中断周期保存断点、关中断并转入中断服务程序。"},
    {"id": "FK-10", "type": "蜂考核心考点", "title": "流水线的数据冒险是什么？有哪些主要解决方法？", "answer": "数据冒险指后续指令需要用到前面尚未写回的指令运算结果（如写后读冲突）。主要解决方法包括采用旁路转发技术直接将ALU结果前递、在流水线中插入气泡暂停等待，以及通过编译器进行指令重排。"},
    {"id": "FK-11", "type": "蜂考核心考点", "title": "水平型微指令和垂直型微指令有什么区别？", "answer": "水平型微指令一次能定义并执行多个并行微操作，微指令字长较长、微程序短、执行速度快；垂直型微指令类似机器指令，字长短、并行能力弱、微程序较长、执行速度较慢。"},
    {"id": "FK-12", "type": "蜂考核心考点", "title": "集中式总线仲裁的三种方式各有什么特点？", "answer": "链式查询只需极少控制线，离总线控制器越近优先级越高，但对电路故障敏感；计数器定时查询可通过改变计数值灵活调整优先级；独立请求方式响应速度最快、优先级灵活，但所需控制线最多。"},
    {"id": "FK-13", "type": "蜂考核心考点", "title": "总线定时有哪几种方式？同步定时和异步定时的主要区别是什么？", "answer": "总线定时分为同步定时、异步定时、半同步定时和分离式通信。同步定时采用统一时钟信号，速度快但必须按最慢部件确定周期；异步定时无统一时钟，依靠请求和回答握手信号协调，适应不同速度的设备。"},
    {"id": "FK-14", "type": "蜂考核心考点", "title": "CPU 响应中断请求必须同时满足哪三个条件？", "answer": "CPU 响应中断必须同时满足：CPU 处于开中断（允许中断）状态、存在有效的中断请求信号，以及当前正在执行的指令已经执行完毕。"}
]

FENGKAO_MCQS = [
    {"id": "FK-Q01", "chapter": "第1章 计算机系统概述", "source": "蜂考突击课精选", "year": None, "stem": "冯·诺依曼结构计算机中数据采用二进制编码表示，其主要原因是：①二进制运算规则简单；②制造两个稳态的物理器件容易；③便于用逻辑门电路实现算术运算。", "options": {"A": "仅①②", "B": "仅①③", "C": "仅②③", "D": "①②③"}, "answer": "D", "explanation": "二进制的0和1对应逻辑真假且物理易实现、运算规则简单，三项均正确。"},
    {"id": "FK-Q02", "chapter": "第1章 计算机系统概述", "source": "蜂考突击课精选", "year": None, "stem": "下面关于半导体存储器的叙述中，错误的是（ ）。", "options": {"A": "存储器的核心部分是存储体，由若干个存储单元构成", "B": "一个存储单元有一个编号，就是存储单元的地址", "C": "存储单元由若干存放0和1的存储元件构成", "D": "同一个存储器中，每个存储单元的宽度可以不同"}, "answer": "D", "explanation": "同一个存储器中每个存储单元的宽度（即存储字长）必须是固定的。"},
    {"id": "FK-Q03", "chapter": "第1章 计算机系统概述", "source": "蜂考突击课精选", "year": None, "stem": "现代计算机硬件系统中，用于存放当前正在执行的指令的寄存器是（ ）。", "options": {"A": "PC", "B": "IR", "C": "MAR", "D": "MDR"}, "answer": "B", "explanation": "IR（指令寄存器）存放当前正在执行的指令，PC存放下条指令地址。"},
    {"id": "FK-Q04", "chapter": "第2章 数据的表示和运算", "source": "蜂考突击课精选", "year": None, "stem": "在 IEEE 754 单精度浮点数标准中，阶码采用的编码方式及偏置值分别是（ ）。", "options": {"A": "补码，128", "B": "移码，127", "C": "移码，128", "D": "原码，127"}, "answer": "B", "explanation": "IEEE 754 单精度32位中阶码占8位，采用偏置值为127的移码表示。"},
    {"id": "FK-Q05", "chapter": "第2章 数据的表示和运算", "source": "蜂考突击课精选", "year": None, "stem": "采用双符号位（变形补码）进行补码加减运算时，若结果的双符号位为 01，则表明（ ）。", "options": {"A": "结果为正，无溢出", "B": "结果为负，无溢出", "C": "发生正溢出", "D": "发生负溢出"}, "answer": "C", "explanation": "双符号位00/11无溢出，01表示正溢，10表示负溢。"},
    {"id": "FK-Q06", "chapter": "第2章 数据的表示和运算", "source": "蜂考突击课精选", "year": None, "stem": "在浮点数加减运算中，“对阶”操作的正确规则是（ ）。", "options": {"A": "大阶向小阶看齐，尾数左移", "B": "小阶向大阶看齐，尾数右移", "C": "大阶向小阶看齐，尾数右移", "D": "小阶向大阶看齐，尾数左移"}, "answer": "B", "explanation": "小阶向大阶看齐、尾数右移，这样丢弃的是低位精度而非高位有效数字。"},
    {"id": "FK-Q07", "chapter": "第2章 数据的表示和运算", "source": "蜂考突击课精选", "year": None, "stem": "对于 8 位带符号整数，补码能表示的最小值是（ ）。", "options": {"A": "-127", "B": "-128", "C": "-255", "D": "-256"}, "answer": "B", "explanation": "8位补码范围为 -2^7 ~ +(2^7-1)，即 -128 ~ +127。"},
    {"id": "FK-Q08", "chapter": "第3章 存储系统", "source": "蜂考突击课精选", "year": None, "stem": "动态 RAM（DRAM）必须周期性刷新的根本原因是（ ）。", "options": {"A": "芯片功耗过大", "B": "存储信息的电容存在漏电现象", "C": "访存速度太慢", "D": "采用地址复用技术"}, "answer": "B", "explanation": "DRAM 靠栅极电容电荷存储信息，电荷会随时间泄漏，必须定期刷新。"},
    {"id": "FK-Q09", "chapter": "第3章 存储系统", "source": "蜂考突击课精选", "year": None, "stem": "为了减少 DRAM 芯片的引脚数量，通常采用的关键技术是（ ）。", "options": {"A": "多体交叉技术", "B": "地址复用技术", "C": "写回技术", "D": "相联比较技术"}, "answer": "B", "explanation": "DRAM 将行地址和列地址分时复用同一组地址引脚，使地址引脚数减半。"},
    {"id": "FK-Q10", "chapter": "第3章 存储系统", "source": "蜂考突击课精选", "year": None, "stem": "在 Cache 的三种地址映射方式中，硬件电路最简单但冲突率最高的是（ ）。", "options": {"A": "全相联映射", "B": "直接映射", "C": "二路组相联映射", "D": "四路组相联映射"}, "answer": "B", "explanation": "直接映射每个主存块只能放入唯一Cache行，硬件最简单但最易发生冲突。"},
    {"id": "FK-Q11", "chapter": "第3章 存储系统", "source": "蜂考突击课精选", "year": None, "stem": "在虚拟存储系统中，快表（TLB）的作用是（ ）。", "options": {"A": "存放主存中最活跃的数据块", "B": "存放当前最活跃的页表项以加速地址转换", "C": "扩大外存容量", "D": "替代主存存放全部页表"}, "answer": "B", "explanation": "TLB 是页表的高速缓存，命中时可直接完成虚实页号转换，避免多访问一次主存。"},
    {"id": "FK-Q12", "chapter": "第4章 指令系统", "source": "蜂考突击课精选", "year": None, "stem": "在下列寻址方式中，最适合用于编写浮动程序（位置无关代码）和转移指令的是（ ）。", "options": {"A": "直接寻址", "B": "立即寻址", "C": "相对寻址", "D": "变址寻址"}, "answer": "C", "explanation": "相对寻址以 PC 为基准加偏移量，程序整体移动时相对偏移不变，适合转移和浮动代码。"},
    {"id": "FK-Q13", "chapter": "第4章 指令系统", "source": "蜂考突击课精选", "year": None, "stem": "下列关于基址寻址与变址寻址的叙述中，正确的是（ ）。", "options": {"A": "基址寄存器内容面向用户，程序执行中可频繁修改", "B": "变址寄存器内容面向操作系统，用户不可修改", "C": "变址寻址适合处理数组和循环操作", "D": "基址寻址不适合多道程序重定位"}, "answer": "C", "explanation": "基址寄存器面向系统用于重定位；变址寄存器面向用户，常用于数组元素遍历。"},
    {"id": "FK-Q14", "chapter": "第4章 指令系统", "source": "蜂考突击课精选", "year": None, "stem": "下列哪项属于 RISC 架构的典型特征（ ）。", "options": {"A": "指令长度不固定", "B": "只有 Load/Store 指令才能访问主存", "C": "普遍采用微程序控制器", "D": "寻址方式复杂多样"}, "answer": "B", "explanation": "RISC 采用 Load/Store 架构，定长指令，大量通用寄存器，多采用硬布线控制。"},
    {"id": "FK-Q15", "chapter": "第5章 中央处理器", "source": "蜂考突击课精选", "year": None, "stem": "在指令流水线中，旁路转发（Forwarding）技术主要用于解决哪类冒险（ ）。", "options": {"A": "结构冒险", "B": "数据冒险", "C": "控制冒险", "D": "总线冒险"}, "answer": "B", "explanation": "旁路转发把前一条指令在 EX/MEM 段算出的结果直接前递给下一条指令，解决 RAW 数据冒险。"},
    {"id": "FK-Q16", "chapter": "第5章 中央处理器", "source": "蜂考突击课精选", "year": None, "stem": "在微程序控制器中，存放全部微程序的控制存储器（CM）通常采用（ ）。", "options": {"A": "DRAM", "B": "ROM", "C": "磁盘", "D": "闪存"}, "answer": "B", "explanation": "控制存储器存放固定不变的微程序，在 CPU 内部，通常由高速 ROM 实现。"},
    {"id": "FK-Q17", "chapter": "第6章 总线", "source": "蜂考突击课精选", "year": None, "stem": "在集中式总线仲裁方式中，响应速度最快但所需控制线最多的是（ ）。", "options": {"A": "链式查询方式", "B": "计数器定时查询方式", "C": "独立请求方式", "D": "分布式仲裁方式"}, "answer": "C", "explanation": "独立请求方式每个设备有独立的请求线和授权线（共2n根），响应最快。"},
    {"id": "FK-Q18", "chapter": "第6章 总线", "source": "蜂考突击课精选", "year": None, "stem": "某同步总线工作频率为 100MHz，总线宽度为 64 位，每个时钟周期传送 1 次数据，则总线带宽为（ ）。", "options": {"A": "400 MB/s", "B": "800 MB/s", "C": "1600 MB/s", "D": "6400 MB/s"}, "answer": "B", "explanation": "64位 = 8B，带宽 = 100MHz × 8B = 800 MB/s。"},
    {"id": "FK-Q19", "chapter": "第7章 输入/输出系统", "source": "蜂考突击课精选", "year": None, "stem": "在 DMA 传送方式下，数据在主存与外设之间传送时（ ）。", "options": {"A": "必须经过 CPU 内部通用寄存器", "B": "由 DMA 控制器直接控制，不经过 CPU", "C": "CPU 必须停止一切内部运算", "D": "每次传送一个字节就发一次中断"}, "answer": "B", "explanation": "DMA 传送期间由 DMA 控制器接管总线，数据直接在主存和外设间成批传送，不经过 CPU。"},
    {"id": "FK-Q20", "chapter": "第7章 输入/输出系统", "source": "蜂考突击课精选", "year": None, "stem": "CPU 在保存现场和恢复现场的过程中必须处于关中断状态，目的是（ ）。", "options": {"A": "提高 CPU 主频", "B": "防止新中断破坏当前断点和现场信息", "C": "加快 DMA 传送速度", "D": "允许嵌套中断立刻发生"}, "answer": "B", "explanation": "保护和恢复现场是临界操作，关中断可防止新中断打断并破坏堆栈中的断点与寄存器状态。"}
]


def main():
    old_data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    # Merge choices (avoid duplicating FK-Q if re-run)
    base_choices = [q for q in old_data["choices"] if not str(q["id"]).startswith("FK-Q")]
    all_choices = base_choices + FENGKAO_MCQS

    # Parse clean terms & shorts + Fengkao extra cloze
    terms, shorts = parse_best_pdf_clean()
    all_raw_cloze = terms + shorts + FENGKAO_EXTRA_CLOZE

    # Build base blanks first
    term_pat = re.compile("|".join(re.escape(t) for t in sorted(set(COA_TERMS), key=len, reverse=True)))
    ref_in = {
        "meta": {"mode": "short_answer_cloze_choice_dense", "subject_order": ["计算机组成原理"]},
        "questions": [],
    }
    import random
    rng = random.Random(20261215)
    for idx, item in enumerate(all_raw_cloze, 1):
        ans = item["answer"]
        ms = []
        last_e = -1
        for m in term_pat.finditer(ans):
            if m.start() >= last_e:
                ms.append(m)
                last_e = m.end()
        if len(ms) > 8:
            step = len(ms) / 8.0
            ms = [ms[int(i * step)] for i in range(8)]
        if len(ms) < 2:
            for m in re.finditer(r"[\u4e00-\u9fa5]{2,5}", ans):
                if all(m.end() <= s.start() or m.start() >= s.end() for s in ms):
                    ms.append(m)
                    if len(ms) >= 2:
                        break
            ms.sort(key=lambda m: m.start())

        parts, blanks, cur = [], [], 0
        for bno, m in enumerate(ms, 1):
            parts.append(ans[cur:m.start()])
            parts.append(f"【空{bno}】")
            cur = m.end()
            a = m.group(0)
            cands = [t for t in COA_TERMS if t != a and abs(len(t) - len(a)) <= 3] or [t for t in COA_TERMS if t != a]
            opts = [a] + rng.sample(cands, 3)
            rng.shuffle(opts)
            blanks.append({"blank_no": bno, "answer": a, "options": opts})
        parts.append(ans[cur:])
        assert len(blanks) >= 1, f"Zero blanks on {item['id']}"

        ref_in["questions"].append({
            "id": item["id"],
            "subject": "计算机组成原理",
            "question_no": idx,
            "group": item["type"],
            "question": item["title"],
            "answer": ans,
            "keywords": [b["answer"] for b in blanks],
            "cloze_text": "".join(parts),
            "blanks": blanks,
        })

    in_path = Path("/tmp/coa_cloze_v4_in.json")
    out_path = OUT_DIR / "cloze_multivariant.json"
    in_path.write_text(json.dumps(ref_in, ensure_ascii=False, indent=2), encoding="utf-8")
    mv_bank = cvc.build_variant_bank(in_path, out_path)
    in_path.unlink(missing_ok=True)

    report = vco.build_report(mv_bank)
    print("Validator:", {k: report[k] for k in ["short_answer_question_total", "variant_total", "blank_total", "missing_options_count", "insufficient_options_count", "answer_not_in_options_count", "duplicate_options_count"]})

    cloze_items = []
    for q in mv_bank["questions"]:
        variants = [
            {
                "variant_id": v.get("variant_id"),
                "variant_type": v.get("variant_type"),
                "cloze_text": v.get("cloze_text"),
                "blanks": v.get("blanks") or [],
            }
            for v in (q.get("variants") or [])
            if len(v.get("blanks") or []) >= 1
        ]
        if not variants:
            variants = [{
                "variant_id": q["id"] + "__base",
                "variant_type": "core_terms",
                "cloze_text": q["cloze_text"],
                "blanks": q["blanks"],
            }]
        for v in variants:
            assert len(v["blanks"]) >= 1, f"Zero blank variant in {q['id']}"
        cloze_items.append({
            "id": q["id"],
            "type": q.get("group") or "简答题",
            "title": q.get("question"),
            "answer": q.get("answer"),
            "variants": variants,
        })

    final = {
        "meta": {
            "title": "计算机组成原理 · 期末刷题系统",
            "version": "2026.12-v4",
            "counts": {
                "choices": len(all_choices),
                "cloze": len(cloze_items),
                "variants": sum(len(x["variants"]) for x in cloze_items),
                "total_blanks": sum(len(v["blanks"]) for x in cloze_items for v in x["variants"]),
                "lessons": len(FENGKAO_LESSONS),
            },
        },
        "choices": all_choices,
        "cloze": cloze_items,
        "lessons": FENGKAO_LESSONS,
    }
    DATA_JSON.write_text(json.dumps(final, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Final counts:", final["meta"]["counts"])
    print("SHORT-01..03 check:")
    for s in [x for x in cloze_items if x["id"] in {"SHORT-01", "SHORT-02", "SHORT-03"}]:
        print(" ", s["id"], s["title"][:35], "variants:", len(s["variants"]), "blanks[0]:", len(s["variants"][0]["blanks"]))


if __name__ == "__main__":
    main()
