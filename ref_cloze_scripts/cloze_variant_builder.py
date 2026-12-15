from __future__ import annotations

from cloze_variant_rules import *


def build_subject_pools(questions: list[dict[str, Any]]) -> dict[str, list[str]]:
    pools: dict[str, list[str]] = {}
    for question in questions:
        subject = str(question.get("subject") or "")
        pool = pools.setdefault(subject, [])
        for blank in question.get("blanks") or []:
            values = [blank.get("answer"), *(blank.get("options") or [])]
            for value in values:
                text = str(value or "").strip()
                if text and text not in STOP_ANSWERS and not PLACEHOLDER_DISTRACTOR_RE.search(text):
                    pool.append(text)
        pool.extend(SUBJECT_DISTRACTORS.get(subject, []))

    normalized: dict[str, list[str]] = {}
    for subject, values in pools.items():
        seen: set[str] = set()
        items: list[str] = []
        for value in values:
            key = option_key(value)
            if not key or key in seen:
                continue
            seen.add(key)
            items.append(value)
        normalized[subject] = items
    return normalized


def make_options(
    answer: str,
    subject: str,
    subject_pool: list[str],
    *,
    is_code: bool = False,
    avoid: set[str] | None = None,
) -> list[str]:
    answer = str(answer or "").strip()
    answer_key = option_key(answer)
    avoid_keys = {option_key(item) for item in (avoid or set()) if option_key(item)}
    options = [answer]
    seen_keys = {answer_key}
    answer_is_code = is_code or is_code_like_answer(answer)

    def append_candidate(item: str) -> bool:
        text = str(item or "").strip()
        key = option_key(text)
        if not text or not key or key in seen_keys or key in avoid_keys:
            return False
        if not _valid_distractor(answer, text):
            return False
        options.append(text)
        seen_keys.add(key)
        return True

    if answer_is_code:
        kind = code_option_kind(answer)
        distractors = [
            item for item in subject_pool
            if is_code_like_option(item) and code_option_kind(item) == kind and option_key(item) != answer_key
        ]
        distractors.sort(key=lambda item: (abs(len(item) - len(answer)), item.casefold()))
        for item in distractors:
            if append_candidate(item) and len(options) >= 4:
                break
        if len(options) < 4:
            for item in CODE_DISTRACTORS.get(kind, []):
                if code_option_kind(item) != kind:
                    continue
                if append_candidate(item) and len(options) >= 4:
                    break
        if len(options) < 4:
            for item in CODE_FALLBACK_DISTRACTORS.get(kind, []):
                if code_option_kind(item) != kind and not (kind == "html" and str(item).startswith("<")):
                    continue
                if append_candidate(item) and len(options) >= 4:
                    break
        return options[:4]

    kind = text_option_kind(answer)
    distractors = [
        item for item in subject_pool
        if not is_code_like_option(item) and text_option_kind(item) == kind
    ]
    distractors.sort(key=lambda item: (abs(len(item) - len(answer)), item.casefold()))
    for item in distractors:
        if append_candidate(item) and len(options) >= 4:
            break
    if len(options) < 4:
        for item in SUBJECT_TYPE_DISTRACTORS.get(subject, {}).get(kind, []):
            if append_candidate(item) and len(options) >= 4:
                break
    if len(options) < 4:
        for item in TEXT_TYPE_DISTRACTORS.get(kind, []):
            if append_candidate(item) and len(options) >= 4:
                break
    if len(options) < 4:
        for item in LAST_RESORT_TEXT_DISTRACTORS.get(kind, []):
            if append_candidate(item) and len(options) >= 4:
                break
    return options[:4]


def augment_question_blanks(question: dict[str, Any], subject_pool: list[str]) -> dict[str, Any]:
    answer_text = str(question.get("answer") or "")
    subject = str(question.get("subject") or "")
    is_code = is_code_question(question)
    blanks = normalize_question_blanks(question)
    if len(blanks) >= MAX_AUGMENTED_BLANKS:
        return question

    existing_answers = {str(blank.get("answer") or "") for blank in blanks}
    next_no = max([int(blank.get("blank_no") or 0) for blank in blanks] or [0]) + 1
    extra: list[dict[str, Any]] = []
    extras: list[dict[str, Any]] = []
    for candidate in term_candidates_from_answer(answer_text):
        if candidate in existing_answers:
            continue
        if any(candidate in answer for answer in existing_answers if answer):
            continue
        extras.append(
            {
                "blank_no": next_no,
                "answer": candidate,
                "options": make_options(candidate, subject, subject_pool, is_code=is_code),
                "source": "derived_from_answer",
            }
        )
        existing_answers.add(candidate)
        next_no += 1
    if extras:
        answer_len = max(1, len(answer_text))
        extras.sort(
            key=lambda item: (
                blank_position(item, answer_text) < answer_len // 2,
                blank_position(item, answer_text),
            )
        )
        limit = max(0, MAX_AUGMENTED_BLANKS - len(blanks))
        extra.extend(extras[:limit])

    if not extra:
        return question
    return {**question, "blanks": blanks + extra}


def target_count(answer_text: str, blank_total: int, variant_type: str) -> int:
    length = len(answer_text)
    if blank_total <= 0:
        return 0
    if blank_total <= 5:
        small_targets = {
            "core_terms": min(blank_total, max(3, blank_total - 1)),
            "logic_structure": min(blank_total, 3),
            "function_effect": min(blank_total, max(3, blank_total - 2)),
            "detail_back_half": min(blank_total, max(3, blank_total - 1)),
            "exam_mixed": min(blank_total, max(4, blank_total)),
        }
        return max(1, small_targets.get(variant_type, min(blank_total, 3)))
    if length < 60:
        base = max(5, (blank_total * 3 + 3) // 4)
    elif length < 130:
        base = max(8, (blank_total * 5 + 5) // 6)
    else:
        base = max(10, (blank_total * 9 + 9) // 10)
    if variant_type == "exam_mixed":
        base = max(base, (blank_total * 9 + 9) // 10)
    if variant_type == "detail_back_half":
        base = max(base, (blank_total * 4 + 4) // 5)
    return max(1, min(blank_total, MAX_TEXT_VARIANT_BLANKS, base))


def classify_score(blank: dict[str, Any], question: dict[str, Any], variant_type: str) -> tuple[Any, ...]:
    answer_text = str(question.get("answer") or "")
    answer = str(blank.get("answer") or "")
    raw_keywords = set(str(question.get("raw_keywords") or "").replace("，", "、").split("、"))
    keywords = {str(item) for item in question.get("keywords") or []}
    position = blank_position(blank, answer_text)
    half = max(1, len(answer_text) // 2)
    answer_len = len(answer)
    is_keyword = answer in keywords or answer in raw_keywords
    has_function = any(word in answer for word in FUNCTION_WORDS)
    has_logic = any(word in answer for word in LOGIC_WORDS)
    is_stop = answer in STOP_ANSWERS or answer_len <= 1

    if variant_type == "core_terms":
        score = 0
        score += 80 if is_keyword else 0
        score += 20 if answer_len >= 2 else 0
        score += 10 if re.search(r"[A-Za-z0-9-]", answer) else 0
        score -= 60 if is_stop else 0
        return (-score, position, int(blank.get("blank_no") or 0))

    if variant_type == "logic_structure":
        score = 0
        score += 70 if has_logic else 0
        score += 20 if answer_len >= 2 else 0
        score += 10 if "阶段" in answer or "过程" in answer or "模型" in answer else 0
        score -= 50 if is_stop else 0
        return (-score, position, int(blank.get("blank_no") or 0))

    if variant_type == "function_effect":
        score = 0
        score += 80 if has_function else 0
        score += 20 if answer_len >= 2 else 0
        score -= 50 if is_stop else 0
        return (-score, position, int(blank.get("blank_no") or 0))

    if variant_type == "detail_back_half":
        score = 0
        score += 100 if position >= half else 0
        score += 30 if position >= int(len(answer_text) * 0.65) else 0
        score += 10 if answer_len >= 2 else 0
        score -= 60 if is_stop else 0
        return (-score, -position, int(blank.get("blank_no") or 0))

    # exam_mixed is handled by segment balancing first, then this score.
    score = 0
    score += 50 if is_keyword else 0
    score += 30 if has_function else 0
    score += 25 if has_logic else 0
    score += 10 if position >= half else 0
    score -= 70 if is_stop else 0
    return (-score, position, int(blank.get("blank_no") or 0))


def unique_blanks(blanks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[int] = set()
    result = []
    for blank in blanks:
        no = int(blank.get("blank_no") or 0)
        if no in seen:
            continue
        seen.add(no)
        result.append(blank)
    result.sort(key=lambda item: int(item.get("blank_no") or 0))
    return result


def mixed_blanks(question: dict[str, Any], count: int) -> list[dict[str, Any]]:
    blanks = list(question.get("blanks") or [])
    answer_text = str(question.get("answer") or "")
    if not blanks:
        return []
    thirds = [[], [], []]
    length = max(1, len(answer_text))
    for blank in blanks:
        pos = blank_position(blank, answer_text)
        index = min(2, int(pos / length * 3))
        thirds[index].append(blank)
    priority: list[dict[str, Any]] = []
    for bucket in thirds:
        bucket.sort(key=lambda item: classify_score(item, question, "exam_mixed"))
    while len(priority) < count * 3 and any(thirds):
        for bucket in thirds:
            if bucket and len(priority) < count * 3:
                priority.append(bucket.pop(0))
    remainder = sorted(
        [blank for bucket in thirds for blank in bucket],
        key=lambda item: classify_score(item, question, "exam_mixed"),
    )
    return select_non_overlapping(answer_text, priority + remainder, count)


def enforce_late_coverage(
    question: dict[str, Any],
    selected: list[dict[str, Any]],
    candidate_blanks: list[dict[str, Any]],
    count: int,
    variant_type: str,
) -> list[dict[str, Any]]:
    answer_text = str(question.get("answer") or "")
    if not selected or count <= 0 or len(answer_text) < 50:
        return selected

    half = len(answer_text) // 2
    late_min = 1 if count < 6 else max(2, count // 3)
    if variant_type in {"detail_back_half", "exam_mixed"}:
        late_min = max(late_min, count // 2)

    selected_late = [
        blank for blank in selected
        if blank_position(blank, answer_text) >= half
    ]
    if len(selected_late) >= late_min:
        return selected

    front = [
        blank for blank in selected
        if blank_position(blank, answer_text) < half
    ]
    late_pool = [
        blank for blank in sorted(candidate_blanks, key=lambda item: classify_score(item, question, "detail_back_half"))
        if blank_position(blank, answer_text) >= half
    ]
    priority = late_pool + selected_late + front
    repaired = select_non_overlapping(answer_text, priority, count)
    if len(repaired) >= len(selected):
        return repaired
    return selected


def select_blanks(question: dict[str, Any], variant_type: str) -> list[dict[str, Any]]:
    blanks = [
        blank for blank in question.get("blanks") or []
        if str(blank.get("answer") or "") not in STOP_ANSWERS
    ]
    if not blanks:
        blanks = list(question.get("blanks") or [])
    count = target_count(str(question.get("answer") or ""), len(blanks), variant_type)
    if variant_type == "exam_mixed":
        selected = mixed_blanks({**question, "blanks": blanks}, count)
    else:
        ranked = sorted(blanks, key=lambda item: classify_score(item, question, variant_type))
        selected = select_non_overlapping(str(question.get("answer") or ""), ranked, count)
        if variant_type == "detail_back_half" and len(blanks) > count:
            answer_text = str(question.get("answer") or "")
            half = len(answer_text) // 2
            back = [blank for blank in ranked if blank_position(blank, answer_text) >= half]
            if back:
                selected = select_non_overlapping(answer_text, back + ranked, count)
        selected = enforce_late_coverage(question, selected, blanks, count, variant_type)
    if len(selected) < min(3, len(blanks)):
        filler = sorted(blanks, key=lambda item: int(item.get("blank_no") or 0))
        if variant_type == "detail_back_half":
            answer_text = str(question.get("answer") or "")
            filler = sorted(
                blanks,
                key=lambda item: (
                    blank_position(item, answer_text) < len(answer_text) // 2,
                    -blank_position(item, answer_text),
                    int(item.get("blank_no") or 0),
                ),
            )
        selected = select_non_overlapping(
            str(question.get("answer") or ""),
            selected + filler,
            min(3, len(blanks)),
        )
    return enforce_late_coverage(question, selected, blanks, count, variant_type)


def cloze_from_answer(answer_text: str, blanks: list[dict[str, Any]]) -> str:
    pieces: list[tuple[int, int, int]] = []
    for index, blank in enumerate(sorted(blanks, key=lambda item: blank_position(item, answer_text)), 1):
        source_span = blank.get("source_span")
        if (
            isinstance(source_span, list)
            and len(source_span) == 2
            and isinstance(source_span[0], int)
            and isinstance(source_span[1], int)
        ):
            start, end = source_span
        else:
            spans = candidate_spans(blank, answer_text)
            if not spans:
                continue
            start, end = spans[0]
        pieces.append((start, end, index))

    output = []
    cursor = 0
    for start, end, number in sorted(pieces, key=lambda item: item[0]):
        if start < cursor:
            continue
        output.append(answer_text[cursor:start])
        output.append(f"【空{number}】")
        cursor = end
    output.append(answer_text[cursor:])
    return "".join(output)


def renumber_blanks(blanks: list[dict[str, Any]], answer_text: str) -> list[dict[str, Any]]:
    ordered = sorted(blanks, key=lambda item: blank_position(item, answer_text))
    result = []
    for index, blank in enumerate(ordered, 1):
        copied = copy.deepcopy(blank)
        copied["source_blank_no"] = int(blank.get("blank_no") or index)
        copied["blank_no"] = index
        source_span = copied.get("source_span")
        if not (
            isinstance(source_span, list)
            and len(source_span) == 2
            and isinstance(source_span[0], int)
            and isinstance(source_span[1], int)
        ):
            spans = candidate_spans(copied, answer_text)
            if spans:
                copied["source_span"] = [spans[0][0], spans[0][1]]
        result.append(copied)
    return result


def diversify_variant_selection(
    selected: list[dict[str, Any]],
    variant_type: str,
    answer_text: str,
) -> list[dict[str, Any]]:
    if len(selected) < 5 or variant_type == "exam_mixed":
        return selected
    ordered = sorted(selected, key=lambda item: blank_position(item, answer_text))
    remove_index_by_type = {
        "core_terms": len(ordered) - 1,
        "logic_structure": 0,
        "function_effect": max(0, len(ordered) // 3),
        "detail_back_half": min(len(ordered) - 1, max(0, len(ordered) // 2 - 1)),
    }
    remove_index = remove_index_by_type.get(variant_type)
    if remove_index is None:
        return selected
    diversified = [blank for index, blank in enumerate(ordered) if index != remove_index]
    return diversified if len(diversified) >= 3 else selected


def build_variants_for_question(question: dict[str, Any]) -> tuple[list[dict[str, Any]], list[str]]:
    warnings = []
    answer_text = str(question.get("answer") or "")
    variants = []
    seen_cloze: Counter[str] = Counter()
    for variant_type, variant_name, focus in VARIANT_SPECS:
        selected = select_blanks(question, variant_type)
        if not selected:
            continue
        selected = diversify_variant_selection(selected, variant_type, answer_text)
        numbered = renumber_blanks(selected, answer_text)
        cloze_text = cloze_from_answer(answer_text, selected)
        if not cloze_text:
            cloze_text = str(question.get("cloze_text") or "")
        vid = f"{question.get('id')}_{variant_type}"
        variants.append(
            {
                "variant_id": vid,
                "variant_type": variant_type,
                "variant_name": variant_name,
                "focus": focus,
                "cloze_text": cloze_text,
                "blanks": numbered,
            }
        )
        seen_cloze[cloze_text] += 1
    if len(variants) < 4:
        warnings.append(f"{question.get('id')} only generated {len(variants)} variants")
    if len(seen_cloze) <= 1 and len(variants) > 1:
        warnings.append(f"{question.get('id')} variants have identical cloze_text")
    return variants, warnings



__all__ = [name for name in globals() if not name.startswith("__")]
