from __future__ import annotations

from cloze_variant_builder import *
from cloze_variant_rules import *


def build_variant_bank(input_path: Path, output_path: Path) -> dict[str, Any]:
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    questions = payload.get("questions") or []
    subject_pools = build_subject_pools(questions)
    warnings = []
    total_variants = 0
    total_variant_blanks = 0
    variant_counts: Counter[str] = Counter()
    updated_questions = []
    for question in questions:
        copied = augment_question_blanks(copy.deepcopy(question), subject_pools.get(str(question.get("subject") or ""), []))
        variants, question_warnings = build_variants_for_question(copied)
        warnings.extend(question_warnings)
        copied["blanks"] = copy.deepcopy(question.get("blanks") or [])
        copied["variants"] = variants
        updated_questions.append(copied)
        total_variants += len(variants)
        for variant in variants:
            variant_counts[str(variant.get("variant_type") or "")] += 1
            total_variant_blanks += len(variant.get("blanks") or [])

    meta = dict(payload.get("meta") or {})
    meta.update(
        {
            "variant_version": "multi_variant_v1",
            "variant_types": [spec[0] for spec in VARIANT_SPECS],
            "generated_at": utc_now(),
            "total_questions": len(updated_questions),
            "total_variants": total_variants,
            "average_variants_per_question": round(total_variants / len(updated_questions), 2) if updated_questions else 0,
            "average_blanks_per_variant": round(total_variant_blanks / total_variants, 2) if total_variants else 0,
            "variant_counts": dict(variant_counts),
            "warnings": warnings[:200],
            "warning_count": len(warnings),
        }
    )
    output = {"meta": meta, "questions": updated_questions}
    output, repair_report = repair_existing_bank_options(output)
    output["meta"]["options_repair_report"] = {
        key: value
        for key, value in repair_report.items()
        if key not in {"invalid_blanks"}
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return output


def repair_existing_bank_options(payload: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """Repair options in an already-built legacy or variant bank without changing schema."""
    output = copy.deepcopy(payload)
    questions = output.get("questions") or []
    subject_pools = build_subject_pools(questions)
    changed_blanks = 0
    invalid_blanks: list[str] = []

    for question in questions:
        subject = str(question.get("subject") or "")
        pool = subject_pools.get(subject, [])
        recent_distractors: list[str] = []
        blank_containers: list[list[dict[str, Any]]] = []
        if isinstance(question.get("blanks"), list):
            blank_containers.append(question["blanks"])
        for variant in question.get("variants") or []:
            if isinstance(variant, dict) and isinstance(variant.get("blanks"), list):
                blank_containers.append(variant["blanks"])

        for blanks in blank_containers:
            for blank in blanks:
                answer = str(blank.get("answer") or "").strip()
                if not answer:
                    invalid_blanks.append(f"{question.get('id')}::{blank.get('blank_no')}")
                    continue
                old = [str(item) for item in blank.get("options") or []]
                candidate_pool = [item for item in old + pool if option_key(item) != option_key(answer)]
                soft_avoid = {
                    item for item, count in Counter(recent_distractors).items()
                    if count >= 2 and option_key(item) != option_key(answer)
                }
                options = make_options(
                    answer,
                    subject,
                    candidate_pool,
                    is_code=is_code_question(question) or is_code_like_answer(answer),
                    avoid=soft_avoid,
                )
                if len(options) < 4:
                    options = make_options(
                        answer,
                        subject,
                        candidate_pool,
                        is_code=is_code_question(question) or is_code_like_answer(answer),
                        avoid=None,
                    )
                if old != options:
                    changed_blanks += 1
                    blank["options"] = options
                recent_distractors.extend([item for item in options if item != answer])

    meta = dict(output.get("meta") or {})
    meta.update(
        {
            "options_repaired_at": utc_now(),
            "options_repair_version": "option_quality_v1",
        }
    )
    output["meta"] = meta
    report = {
        "ok": not invalid_blanks,
        "question_count": len(questions),
        "changed_blank_count": changed_blanks,
        "invalid_blank_count": len(invalid_blanks),
        "invalid_blanks": invalid_blanks[:50],
    }
    return output, report


def option_quality_issues(payload: dict[str, Any], *, sample_limit: int = 20) -> dict[str, Any]:
    issues: list[dict[str, Any]] = []
    samples: list[dict[str, Any]] = []
    for question in payload.get("questions") or []:
        code = is_code_question(question)
        containers = [(None, question.get("blanks") or [])]
        containers.extend(
            (variant, variant.get("blanks") or [])
            for variant in question.get("variants") or []
            if isinstance(variant, dict)
        )
        repeated = Counter()
        for variant, blanks in containers:
            for blank in blanks:
                answer = str(blank.get("answer") or "")
                options = [str(item) for item in blank.get("options") or []]
                reason = []
                if len(options) != 4:
                    reason.append("option_count")
                normalized = [option_key(item) for item in options if option_key(item)]
                if len(normalized) != len(set(normalized)):
                    reason.append("duplicate_options")
                if option_key(answer) not in set(normalized):
                    reason.append("missing_answer")
                if code and any(item != answer and not is_code_like_option(item) and not CODE_SYNTAX_RE.search(item) for item in options):
                    reason.append("non_code_distractor")
                if reason:
                    issues.append(
                        {
                            "question_id": question.get("id"),
                            "variant_id": (variant or {}).get("variant_id"),
                            "blank_no": blank.get("blank_no"),
                            "answer": answer,
                            "options": options,
                            "reason": reason,
                        }
                    )
                if len(samples) < sample_limit:
                    samples.append(
                        {
                            "question_id": question.get("id"),
                            "variant_id": (variant or {}).get("variant_id"),
                            "blank_no": blank.get("blank_no"),
                            "answer": answer,
                            "options": options,
                        }
                    )
                repeated.update(item for item in options if item != answer)
        for option, count in repeated.items():
            if count > 12:
                issues.append({"question_id": question.get("id"), "option": option, "reason": ["repeated_distractor"], "count": count})
    return {
        "ok": not issues,
        "question_count": len(payload.get("questions") or []),
        "issue_count": len(issues),
        "issues": issues[:200],
        "sample_blanks": samples,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="为五科简答填空选择题库生成多套 variants")
    parser.add_argument(
        "command",
        nargs="?",
        choices=["build", "repair-options", "validate-options"],
        default="build",
        help="build=重建 variants；repair-options=修复现有题库 options；validate-options=仅检查 options",
    )
    parser.add_argument("--input", default=str(DEFAULT_INPUT), help="输入高密度题库 JSON")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="输出多 variant 题库 JSON")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "repair-options":
        payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
        output, report = repair_existing_bank_options(payload)
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({**report, "output": str(Path(args.output))}, ensure_ascii=False, indent=2))
        return 0 if report["ok"] else 1
    if args.command == "validate-options":
        payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
