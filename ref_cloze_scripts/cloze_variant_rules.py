#!/usr/bin/env python3
from __future__ import annotations

import argparse
import copy
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = PROJECT_ROOT / "data" / "short_answer_cloze" / "五科简答填空选择题库.json"
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "short_answer_cloze" / "五科简答填空选择题库_207题_多variant版.json"

VARIANT_SPECS = [
    ("core_terms", "核心概念版", "核心术语和关键名词"),
    ("logic_structure", "逻辑结构版", "分类、阶段顺序、因果、条件和对比关系"),
    ("function_effect", "作用效果版", "作用、目的、提高、降低、支持和保证等表达"),
    ("detail_back_half", "后半句细节版", "答案后半段的补充说明、意义、适用场景和评价结果"),
    ("exam_mixed", "考试混合版", "均匀覆盖核心术语、逻辑词、作用词和后半段细节"),
]

TYPE_LABEL = {
    "core_terms": "核心概念版",
    "logic_structure": "逻辑结构版",
    "function_effect": "作用效果版",
    "detail_back_half": "后半句细节版",
    "exam_mixed": "考试混合版",
}

FUNCTION_WORDS = {
    "提高", "降低", "减少", "增强", "保证", "支持", "用于", "帮助", "避免", "发现", "验证", "管理",
    "维护", "保留", "减小", "改进", "控制", "促进", "满足", "适用", "适用于", "提供", "描述", "记录",
    "组织", "协调", "优化", "实现", "识别", "评估", "预测", "分类", "聚类", "分析",
}

LOGIC_WORDS = {
    "包括", "分为", "首先", "然后", "最后", "由于", "因此", "从而", "同时", "此外", "区别",
    "前者", "后者", "不是", "而是", "条件", "阶段", "过程", "步骤", "顺序", "组成", "主要",
    "常见", "一方面", "另一方面",
}

STOP_ANSWERS = {
    "的", "和", "是", "在", "进行", "以及", "等", "中", "对", "与", "或", "为", "由", "把", "被",
    "一个", "一种", "通过", "可以", "能够", "具有", "需要", "主要", "软件", "数据",
}

SUBJECT_DISTRACTORS = {
    "软件工程": [
        "需求分析", "概要设计", "详细设计", "编码", "测试", "维护", "高内聚", "低耦合",
        "模块", "软件危机", "可维护性", "可靠性",
    ],
    "机器学习": [
        "准确率", "精确率", "召回率", "F1", "训练集", "验证集", "测试集", "支持向量",
        "最大间隔", "分类", "聚类", "回归",
    ],
    "并行式计算": [
        "GFS", "MapReduce", "Chubby", "Bigtable", "Dapper", "Dremel", "PowerDrill",
        "EC2", "S3", "数据分片", "容错", "负载均衡",
    ],
    "数据可视化": [
        "柱状图", "折线图", "散点图", "饼图", "热力图", "视觉通道", "几何标记",
        "颜色", "位置", "比例", "构成分析", "交互",
    ],
    "文本数据挖掘": [
        "分词", "去停用词", "TF-IDF", "词袋模型", "向量空间模型", "支持度",
        "置信度", "提升度", "文本分类", "聚类", "主题模型",
    ],
}

TEXT_TYPE_DISTRACTORS = {
    "metric": [
        "准确率", "精确率", "召回率", "F1", "AUC", "ROC", "支持度", "置信度", "提升度",
        "覆盖率", "错误率", "吞吐率", "响应时间", "加速比", "效率", "纯度", "信息增益率",
        "MAE", "MSE", "RMSE",
    ],
    "algorithm": [
        "K-means", "KNN", "SVM", "朴素贝叶斯", "决策树", "随机森林", "Apriori算法",
        "FP-Growth算法", "PageRank", "最大匹配算法", "TF-IDF", "LDA",
    ],
    "stage": [
        "需求分析", "概要设计", "详细设计", "编码", "测试", "维护", "数据预处理",
        "特征提取", "模型训练", "模型评估", "结果展示", "部署阶段",
    ],
    "concept": [
        "模块", "模型", "特征", "样本", "数据集", "视觉通道", "几何标记", "主题模型",
        "向量空间模型", "负载均衡", "容错", "可维护性", "可靠性",
    ],
}

CODE_DISTRACTORS = {
    "html": [
        '<canvas id="main"></canvas>',
        '<div id="chart"></div>',
        '<svg id="main"></svg>',
        '<section id="main"></section>',
    ],
    "call": [
        "plt.figure",
        "d3.select",
        "Chart",
        "Bar",
        "np.array",
        "jieba.cut",
        "document.querySelector",
        "chart.setOption",
        "pd.read_csv",
    ],
    "identifier": [
        "data", "option", "chart", "tokens", "words", "labels", "values", "result", "model",
    ],
    "keyword": [
        "let", "var", "function", "return", "import", "from", "class", "for", "if",
    ],
    "property": [
        "xAxis", "yAxis", "series", "tooltip", "legend", "dataset", "grid", "visualMap",
        "type: 'category'", "type: 'value'", "type: 'line'", "type: 'bar'",
    ],
    "literal": [
        "'main'", '"main"', "'line'", "'bar'", "'category'", "'value'", "'utf-8'", "'content'",
    ],
    "expression": [
        "len(words)", "range(n)", "items[i]", "df['text']", "x + y", "word.lower()",
        "sorted(freq.items())", "Counter(words)",
    ],
    "statement": [
        "import jieba",
        "from pyecharts.charts import Bar",
        "chart.setOption(option);",
        "plt.show()",
        "return result",
        "print(result)",
    ],
}

CODE_KEYWORDS = {
    "const", "let", "var", "function", "return", "import", "from", "class", "def", "for",
    "while", "if", "else", "elif", "in", "new",
}

CODE_PROPERTY_TOKENS = {
    "xAxis", "yAxis", "series", "tooltip", "legend", "dataset", "grid", "visualMap",
    "XAxis", "YAxis", "Series",
}

PLACEHOLDER_DISTRACTOR_RE = re.compile(r"(?:备选\d*|_alt\d*|相关项\d*|干扰项\d*)", re.IGNORECASE)
CODE_SYNTAX_RE = re.compile(
    r"<[^>]+>"
    r"|[{}();:=<>]"
    r"|\b(?:import|from|def|class|return|for|while|if|else|elif|try|except|with|const|let|var|function|new)\b"
    r"|[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)+\s*(?:\([^)]*\))?"
    r"|[A-Za-z_$][\w$]*\s*\([^)]*\)"
)

SUBJECT_TYPE_DISTRACTORS = {
    "软件工程": {
        "metric": ["开发进度", "开发成本", "维护难度", "开发效率", "用户满意度", "缺陷率", "可靠性", "可维护性"],
        "concept": ["软件危机", "需求变更", "成本超支", "质量下降", "维护困难", "项目延期", "模块接口", "需求规格说明"],
        "stage": ["需求分析", "概要设计", "详细设计", "编码", "测试", "维护"],
    },
    "机器学习": {
        "metric": ["准确率", "精确率", "召回率", "F1", "AUC", "ROC", "MAE", "MSE", "RMSE"],
        "algorithm": ["K-means", "KNN", "SVM", "朴素贝叶斯", "决策树", "随机森林"],
        "concept": ["训练集", "验证集", "测试集", "特征向量", "支持向量", "核函数", "决策边界"],
    },
    "并行式计算": {
        "metric": ["吞吐率", "响应时间", "加速比", "资源利用率", "负载均衡度"],
        "concept": ["GFS", "MapReduce", "Chubby", "Bigtable", "数据分片", "容错机制", "副本管理"],
    },
    "数据可视化": {
        "metric": ["比例", "总量", "占比", "趋势", "分布", "相关性"],
        "concept": ["视觉通道", "几何标记", "坐标轴", "图例", "颜色映射", "交互过滤"],
    },
    "文本数据挖掘": {
        "metric": ["支持度", "置信度", "提升度", "准确率", "召回率", "F1"],
        "algorithm": ["TF-IDF", "TextRank", "朴素贝叶斯", "K-means", "Apriori算法", "FP-Growth算法"],
        "concept": ["分词", "停用词", "词袋模型", "向量空间模型", "主题模型", "文本分类"],
    },
}

LAST_RESORT_TEXT_DISTRACTORS = {
    "metric": [
        "准确率", "精确率", "召回率", "F1", "AUC", "ROC", "支持度", "置信度", "提升度",
        "开发进度", "开发成本", "维护难度", "响应时间", "吞吐率", "加速比",
    ],
    "algorithm": [
        "K-means", "KNN", "SVM", "朴素贝叶斯", "决策树", "随机森林", "Apriori算法", "FP-Growth算法",
    ],
    "stage": [
        "需求分析", "概要设计", "详细设计", "编码", "测试", "维护", "数据预处理", "模型训练", "模型评估",
    ],
    "concept": [
        "模块接口", "数据流向", "质量下降", "维护困难", "需求变更", "视觉通道", "几何标记",
        "训练样本", "特征向量", "数据分片", "容错机制", "主题模型", "词袋模型",
    ],
}

CODE_FALLBACK_DISTRACTORS = {
    "html": ['<canvas id="main"></canvas>', '<svg id="main"></svg>', '<div id="chart"></div>', '<section id="main"></section>'],
    "call": ["chart.setOption", "bar.add_xaxis", "bar.add_yaxis", "pie.add_yaxis", "plt.show", "model.fit"],
    "identifier": ["data", "option", "chart", "result", "model", "tokens", "labels", "values"],
    "keyword": ["return", "import", "from", "for", "if", "class", "def", "while"],
    "property": ["xAxis", "yAxis", "series", "tooltip", "legend", "dataset", "grid", "visualMap"],
    "literal": ["'main'", '"main"', "'line'", "'bar'", "'category'", "'value'", "'utf-8'"],
    "expression": ["len(words)", "range(n)", "items[i]", "df['text']", "x + y", "word.lower()", "Counter(words)"],
    "statement": ["import jieba", "from pyecharts.charts import Bar", "chart.setOption(option);", "plt.show()", "return result"],
}

TERM_SUFFIXES = (
    "工程", "系统", "模型", "算法", "方法", "阶段", "过程", "结构", "组件", "指标", "特征",
    "数据", "文档", "测试", "分析", "分类", "聚类", "回归", "图", "表", "率", "度", "性",
    "量", "比例", "总计", "文字", "对象", "功能", "质量", "效率", "环境", "条件", "成本",
    "收益", "习惯", "设备", "人员", "技术", "场景", "结果", "风险", "资源",
)

MAX_AUGMENTED_BLANKS = 24
MAX_TEXT_VARIANT_BLANKS = 12


def has_chinese(value: str) -> bool:
    return bool(re.search(r"[\u4e00-\u9fff]", value))


def is_code_question(question: dict[str, Any]) -> bool:
    if question.get("is_code"):
        return True
    if str(question.get("group") or "") == "编程大题":
        return True
    qid = str(question.get("id") or "")
    return qid.startswith(("DV-PROG-", "TM-PROG-"))


def code_option_kind(value: str) -> str:
    text = str(value or "").strip()
    if text.startswith("<") and text.endswith(">"):
        return "html"
    if "\n" in text or ";" in text or re.search(r"\b(import|from|return|print|def|const|let|var)\b", text):
        if text in CODE_KEYWORDS:
            return "keyword"
        return "statement"
    if re.fullmatch(r"[A-Za-z_$][\w$]*", text):
        return "keyword" if text in CODE_KEYWORDS else "identifier"
    if text in CODE_PROPERTY_TOKENS or re.search(r"^[a-z][A-Za-z0-9]*[A-Z][A-Za-z0-9]*$", text):
        return "property"
    if re.search(r"[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)+\s*(?:\([^)]*\))?$", text):
        return "call"
    if re.search(r"[A-Za-z_$][\w$]*\s*\([^)]*\)", text):
        return "call"
    if re.search(r"^[A-Za-z_$][\w$-]*\s*:", text):
        return "property"
    if re.fullmatch(r"['\"].*['\"]", text):
        return "literal"
    if any(char in text for char in "[]{}()+-*/=<>."):
        return "expression"
    return "identifier"


def is_code_like_option(value: str) -> bool:
    text = str(value or "").strip()
    if not text or has_chinese(text):
        return False
    return bool(re.search(r"[A-Za-z0-9_.$(){}<>:'\"=\[\];,+\-]", text))


def is_code_like_answer(value: str) -> bool:
    text = str(value or "").strip()
    if not text:
        return False
    if bool(CODE_SYNTAX_RE.search(text)):
        return True
    if text in CODE_PROPERTY_TOKENS:
        return True
    return bool(re.search(r"^[a-z][A-Za-z0-9]*[A-Z][A-Za-z0-9]*$", text))


def option_key(value: str) -> str:
    return re.sub(r"\s+", "", str(value or "").strip()).casefold()


def text_option_kind(value: str) -> str:
    text = str(value or "")
    metric_markers = (
        "率", "度", "F1", "AUC", "ROC", "MAE", "MSE", "RMSE", "准确", "精确", "召回",
        "支持度", "置信度", "提升度", "加速比", "响应时间", "吞吐",
    )
    if any(marker in text for marker in metric_markers):
        return "metric"
    algorithm_markers = (
        "算法", "K-means", "KNN", "SVM", "贝叶斯", "决策树", "随机森林", "回归树",
        "Apriori", "FP-Growth", "PageRank", "TF-IDF", "LDA",
    )
    if any(marker in text for marker in algorithm_markers):
        return "algorithm"
    stage_markers = (
        "阶段", "步骤", "过程", "需求分析", "概要设计", "详细设计", "编码", "测试", "维护",
        "预处理", "训练", "评估", "部署",
    )
    if any(marker in text for marker in stage_markers):
        return "stage"
    return "concept"


def _valid_distractor(answer: str, item: str) -> bool:
    item = str(item or "").strip()
    if not item or item == answer:
        return False
    if item in STOP_ANSWERS:
        return False
    if PLACEHOLDER_DISTRACTOR_RE.search(item):
        return False
    answer_key = option_key(answer)
    item_key = option_key(item)
    if not answer_key or not item_key or item_key == answer_key:
        return False
    return answer_key not in item_key and item_key not in answer_key


def _append_unique(values: list[str], item: str) -> None:
    item = str(item or "").strip()
    if item and item not in values:
        values.append(item)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def answer_positions(answer: str, text: str) -> list[int]:
    if not answer:
        return []
    return [match.start() for match in re.finditer(re.escape(answer), text)]


def blank_position(blank: dict[str, Any], answer_text: str) -> int:
    source_span = blank.get("source_span")
    if (
        isinstance(source_span, list)
        and len(source_span) == 2
        and isinstance(source_span[0], int)
    ):
        return source_span[0]
    answer = str(blank.get("answer") or "")
    positions = answer_positions(answer, answer_text)
    if positions:
        return positions[0]
    return int(blank.get("blank_no") or 0) * 1000


def candidate_spans(blank: dict[str, Any], answer_text: str) -> list[tuple[int, int]]:
    answer = str(blank.get("answer") or "")
    if not answer:
        return []
    return [(start, start + len(answer)) for start in answer_positions(answer, answer_text)]


def overlaps(span: tuple[int, int], used: list[tuple[int, int]]) -> bool:
    start, end = span
    return any(start < used_end and end > used_start for used_start, used_end in used)


def select_non_overlapping(
    answer_text: str,
    priority_blanks: list[dict[str, Any]],
    limit: int,
) -> list[dict[str, Any]]:
    selected: list[dict[str, Any]] = []
    used: list[tuple[int, int]] = []
    seen_blank_numbers: set[int] = set()
    for blank in priority_blanks:
        if len(selected) >= limit:
            break
        no = int(blank.get("blank_no") or 0)
        if no in seen_blank_numbers:
            continue
        for span in candidate_spans(blank, answer_text):
            if overlaps(span, used):
                continue
            copied = copy.deepcopy(blank)
            copied["source_span"] = [span[0], span[1]]
            selected.append(copied)
            used.append(span)
            seen_blank_numbers.add(no)
            break
    selected.sort(key=lambda item: (blank_position(item, answer_text), int(item.get("blank_no") or 0)))
    return selected


def clean_candidate(value: str) -> str:
    value = re.sub(r"^[，。；、：,.()\s]+|[，。；、：,.()\s]+$", "", value)
    value = re.sub(r"^(必要时|同时|此外|因此|从而)", "", value)
    value = re.sub(r"^(的)?(优点|缺点|特点|作用)(是|为)?", "", value)
    while True:
        cleaned = re.sub(r"^(环形图还可以|还可以|两者|它|其|这|并|及|和|与|都|能)", "", value)
        if cleaned == value:
            break
        value = cleaned
    for marker in ("主要包括", "包括", "分析", "考虑", "符合", "满足"):
        index = value.find(marker)
        if index > 0:
            value = value[index + len(marker):]
            break
    if value.startswith("合") and len(value) > 2 and not value.startswith(("合法", "合格", "合理", "合并", "合作", "合同", "合计", "合成", "合适")):
        value = value[1:]
    if value.startswith("否") and not value.startswith("否则") and len(value) > 2:
        value = value[1:]
    value = re.sub(r"(的|地)$", "", value)
    return value.strip()


def is_valid_candidate(candidate: str, answer_text: str) -> bool:
    if candidate in STOP_ANSWERS:
        return False
    if len(candidate) < 2 or answer_text.find(candidate) < 0:
        return False
    if candidate.startswith(("性分析", "时还", "研究主要", "的优点", "的缺点", "的特点")):
        return False
    if candidate.startswith("否") and not candidate.startswith("否则"):
        return False
    if candidate.endswith(("和", "与", "及", "或", "、", "，")):
        return False
    if ("是否" in candidate or "能否" in candidate) and len(candidate) > 6:
        return False
    if ("和" in candidate or "与" in candidate or "及" in candidate or "或" in candidate) and len(candidate) > 8:
        return False
    return True


def normalize_blank_answer(answer: str, answer_text: str) -> str:
    answer = clean_candidate(answer)
    if answer_text.find(answer) >= 0 and is_valid_candidate(answer, answer_text):
        return answer
    if answer.startswith("否") and not answer.startswith("否则") and len(answer) > 2:
        repaired = clean_candidate(answer[1:])
        if answer_text.find(repaired) >= 0 and is_valid_candidate(repaired, answer_text):
            return repaired
    if answer.startswith("条件和"):
        repaired = "实际使用环境"
        if answer_text.find(repaired) >= 0:
            return repaired
    return answer


def normalize_question_blanks(question: dict[str, Any]) -> list[dict[str, Any]]:
    answer_text = str(question.get("answer") or "")
    subject = str(question.get("subject") or "")
    is_code = is_code_question(question)
    normalized: list[dict[str, Any]] = []
    seen: set[str] = set()
    for blank in question.get("blanks") or []:
        copied = copy.deepcopy(blank)
        answer = normalize_blank_answer(str(copied.get("answer") or ""), answer_text)
        if not is_valid_candidate(answer, answer_text):
            continue
        copied["answer"] = answer
        options = [str(item) for item in copied.get("options") or [] if str(item)]
        options = [normalize_blank_answer(item, answer_text) if item == str(blank.get("answer") or "") else item for item in options]
        options = [item for item in options if item]
        if answer not in options:
            options.insert(0, answer)
        copied["options"] = make_options(answer, subject, options, is_code=is_code)
        if answer in seen:
            normalized.append(copied)
            continue
        normalized.append(copied)
        seen.add(answer)
    return normalized


def term_candidates_from_answer(answer_text: str) -> list[str]:
    candidates: list[str] = []
    chunks = [clean_candidate(item) for item in re.split(r"[，。；、：,.；;]", answer_text)]

    def add_candidate(value: str) -> None:
        value = clean_candidate(value)
        if 2 <= len(value) <= 12:
            candidates.append(value)

    for chunk in chunks:
        if not chunk:
            continue
        if 2 <= len(chunk) <= 10 and not (re.search(r"[和与及或]", chunk) and len(chunk) > 6):
            candidates.append(chunk)

        for match in re.finditer(r"[A-Za-z][A-Za-z0-9_.:-]{1,24}", chunk):
            add_candidate(match.group(0))

        for part in re.split(r"(?:以及|或者|并且|和|与|及|或)", chunk):
            part = clean_candidate(re.sub(r"(?:是否|能否).*$", "", part))
            add_candidate(part)

        if "的" in chunk:
            left, right = chunk.rsplit("的", 1)
            left = clean_candidate(left)
            right = clean_candidate(right)
            if 2 <= len(left) <= 10:
                candidates.append(left)
            if 2 <= len(right) <= 10:
                candidates.append(right)

        for pattern in (
            r"(?:用于|用来|为了|通过|分析|考虑|包括|实现|满足|符合|支持|提高|降低|减少|增强|保证|避免|发现|验证|管理|维护|保留|减小|改进|控制|促进|提供|描述|记录|组织|协调|优化|识别|评估|预测)([\u4e00-\u9fffA-Za-z0-9-]{2,12})",
            r"(?:是否|能否)([\u4e00-\u9fffA-Za-z0-9-]{2,12})",
        ):
            for match in re.finditer(pattern, chunk):
                add_candidate(match.group(1))
                verb_start = max(0, match.start())
                add_candidate(chunk[verb_start:match.end()])

        for suffix in TERM_SUFFIXES:
            for match in re.finditer(rf"[\u4e00-\u9fffA-Za-z0-9-]{{1,10}}{re.escape(suffix)}", chunk):
                tail = chunk[match.end():]
                if tail and re.match(r"[\u4e00-\u9fffA-Za-z0-9-]", tail[0]) and not tail.startswith(("是否", "能否", "和", "与", "及", "或")):
                    continue
                token = clean_candidate(match.group(0))
                if 2 <= len(token) <= 12:
                    candidates.append(token)

    seen: set[str] = set()
    result: list[str] = []
    for candidate in candidates:
        if candidate in seen or candidate in STOP_ANSWERS:
            continue
        if not is_valid_candidate(candidate, answer_text):
            continue
        seen.add(candidate)
        result.append(candidate)
    result.sort(key=lambda item: (answer_text.find(item), len(item)))
    return result



__all__ = [name for name in globals() if not name.startswith("__")]
