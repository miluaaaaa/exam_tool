#!/usr/bin/env python3
"""Validate short-answer cloze option quality for the real question bank.

Reports bank-wide counts plus deterministic sample blanks for manual review.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = PROJECT_ROOT / "data" / "short_answer_cloze" / "五科简答填空选择题库_207题_多variant版.json"
FALLBACK_INPUT = PROJECT_ROOT / "data" / "short_answer_cloze" / "五科简答填空选择题库.json"

CODE_RE = re.compile(
    r"<[^>]+>"
    r"|[{}\[\]();:=<>]"
    r"|\b(?:def|class|for|while|if|else|return|import|from|SELECT|FROM|WHERE|const|let|var|function|new)\b"
    r"|[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)+\s*(?:\([^)]*\))?"
    r"|[A-Za-z_$][\w$]*\s*\([^)]*\)"
)
PLACEHOLDER_RE = re.compile(r"(?:备选\d*|_alt\d*|相关项\d*|干扰项\d*)", re.IGNORECASE)


def normalize_option(value: Any) -> str:
    return str(value or "").strip()


def normalized_key(value: Any) -> str:
    return re.sub(r"\s+", "", normalize_option(value)).casefold()


def load_bank(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as fh:
        payload = json.load(fh)
    if isinstance(payload, list):
        return {"meta": {}, "questions": payload}
    if not isinstance(payload, dict):
        raise ValueError(f"Unsupported bank payload type: {type(payload).__name__}")
    return payload


def iter_blank_records(bank: dict[str, Any]) -> Iterable[dict[str, Any]]:
    for q_index, question in enumerate(bank.get("questions") or [], 1):
        base = {
            "subject": question.get("subject"),
            "question_id": question.get("id") or question.get("question_no") or q_index,
            "question": question.get("question"),
            "answer_text": question.get("answer"),
            "is_code": question.get("is_code"),
            "group": question.get("group"),
        }
        for blank in question.get("blanks") or []:
            yield {**base, "scope": "question", "variant_id": None, "variant_type": None, "blank": blank}
        for variant in question.get("variants") or []:
            for blank in variant.get("blanks") or []:
                yield {
                    **base,
                    "scope": "variant",
                    "variant_id": variant.get("variant_id"),
                    "variant_type": variant.get("variant_type"),
                    "blank": blank,
                }


def is_code_context(record: dict[str, Any]) -> bool:
    qid = str(record.get("question_id") or "")
    question_text = str(record.get("question") or "")
    return (
        bool(record.get("is_code"))
        or str(record.get("group") or "") == "编程大题"
        or qid.startswith(("DV-PROG-", "TM-PROG-"))
        or "编程题" in question_text
    )


def is_code_like_option(value: str, *, code_context: bool = False) -> bool:
    text = normalize_option(value)
    if not text:
        return False
    if CODE_RE.search(text):
        return True
    if code_context and re.fullmatch(r"['\"].*['\"]", text):
        return True
    if code_context and not re.search(r"[\u4e00-\u9fff]", text):
        return bool(re.fullmatch(r"[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*", text))
    return False


def option_issue_flags(answer: str, options: list[str], *, code_context: bool = False) -> dict[str, bool]:
    keys = [normalized_key(item) for item in options]
    non_empty_keys = [key for key in keys if key]
    answer_key = normalized_key(answer)
    unique_keys = set(non_empty_keys)
    distractors = [item for item in options if normalized_key(item) != answer_key]
    answer_has_code = code_context or bool(CODE_RE.search(answer))
    code_like_options = [item for item in distractors if is_code_like_option(item, code_context=code_context)]
    substring_overlaps = [
        item for item in distractors
        if answer_key and normalized_key(item) and (answer_key in normalized_key(item) or normalized_key(item) in answer_key)
    ]
    return {
        "missing_options": not options,
        "insufficient_options": len(options) < 4,
        "answer_not_in_options": bool(options and answer_key and answer_key not in unique_keys),
        "duplicate_options": len(non_empty_keys) != len(unique_keys),
        "placeholder_distractor": any(PLACEHOLDER_RE.search(item) for item in distractors),
        "substring_overlap_distractor": bool(substring_overlaps),
        "code_answer_without_code_distractor": answer_has_code and not code_like_options,
        "non_code_answer_with_code_distractor": (not answer_has_code) and bool(code_like_options),
    }


def build_report(bank: dict[str, Any], sample_size: int = 20) -> dict[str, Any]:
    records = list(iter_blank_records(bank))
    counts: Counter[str] = Counter()
    issue_examples: dict[str, list[dict[str, Any]]] = {}
    sample_records = [record for record in records if record["scope"] == "variant"] or records

    for record in records:
        blank = record["blank"] or {}
        answer = normalize_option(blank.get("answer"))
        options = [normalize_option(item) for item in (blank.get("options") or [])]
        flags = option_issue_flags(answer, options, code_context=is_code_context(record))
        for name, flagged in flags.items():
            if flagged:
                counts[name] += 1
                issue_examples.setdefault(name, [])
                if len(issue_examples[name]) < 10:
                    issue_examples[name].append(format_sample(record))

    questions = bank.get("questions") or []
    variant_total = sum(len(q.get("variants") or []) for q in questions)
    original_blank_total = sum(len(q.get("blanks") or []) for q in questions)
    variant_blank_total = sum(len(v.get("blanks") or []) for q in questions for v in (q.get("variants") or []))

    samples = [format_sample(record) for record in sample_records[:sample_size]]
    by_scope = Counter(record["scope"] for record in records)
    by_subject = Counter(str(record.get("subject") or "") for record in records)

    return {
        "short_answer_question_total": len(questions),
        "variant_total": variant_total,
        "blank_total": len(records),
        "original_blank_total": original_blank_total,
        "variant_blank_total": variant_blank_total,
        "blank_total_by_scope": dict(sorted(by_scope.items())),
        "blank_total_by_subject": dict(sorted(by_subject.items())),
        "missing_options_count": counts["missing_options"],
        "insufficient_options_count": counts["insufficient_options"],
        "answer_not_in_options_count": counts["answer_not_in_options"],
        "duplicate_options_count": counts["duplicate_options"],
        "distractor_quality_counts": {
            "placeholder_distractor_count": counts["placeholder_distractor"],
            "substring_overlap_distractor_count": counts["substring_overlap_distractor"],
            "code_answer_without_code_distractor_count": counts["code_answer_without_code_distractor"],
            "non_code_answer_with_code_distractor_count": counts["non_code_answer_with_code_distractor"],
        },
        "issue_examples": issue_examples,
        "sample_upgraded_blanks": samples,
    }


def format_sample(record: dict[str, Any]) -> dict[str, Any]:
    blank = record.get("blank") or {}
    return {
        "subject": record.get("subject"),
        "question_id": record.get("question_id"),
        "question": record.get("question"),
        "scope": record.get("scope"),
        "variant_type": record.get("variant_type"),
        "blank_no": blank.get("blank_no"),
        "answer": blank.get("answer"),
        "options": blank.get("options") or [],
    }


def default_input() -> Path:
    return DEFAULT_INPUT if DEFAULT_INPUT.exists() else FALLBACK_INPUT


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate short-answer cloze option quality")
    parser.add_argument("--input", default=str(default_input()), help="Bank JSON path")
    parser.add_argument("--sample-size", type=int, default=20, help="Number of sample upgraded blanks to print")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    input_path = Path(args.input)
    report = build_report(load_bank(input_path), sample_size=args.sample_size)
    report = {"input": str(input_path), **report}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
