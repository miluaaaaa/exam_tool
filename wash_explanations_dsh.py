#!/usr/bin/env python3
"""Wash/generate high-quality COA explanations in parallel using `dsh --profile headless`."""
import argparse
import concurrent.futures
import json
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA_JSON = BASE / "coa_webapp" / "data.json"
CACHE_JSONL = BASE / "coa_webapp" / "washed_explanations_cache.jsonl"

PROMPT_HEADER = """你是资深《计算机组成原理》（高校期末 & 408 考研）授课教师与解析专家。
请为下面这批选择题撰写高质量、简洁易懂、适合手机/网页端刷题复习的中文解析。

严格要求：
1. 不要调用任何工具、不要读写文件，直接输出一个严格合法的 JSON 对象，键为题目 id，值为解析字符串，例如：
   {"SCH-C030": "解析内容...", "408-2009-12": "解析内容..."}
2. 每条解析结构清晰、纯文本可读（前端会原样渲染，支持换行 \\n，严禁使用 LaTeX 符号如 $...$ 或 \\frac，幂次请写 2^16、10^6，乘除用 ×、÷）：
   - 概念题（60~140字）：先直击考点说明为什么选标准答案，再简明点出核心干扰项错在哪里或给出一句记忆要点。
   - 计算/编码/Cache/流水线题（100~220字）：写出清晰公式与关键代入步骤，算到最终结果并与正确选项对应。
3. 严禁只写“标准答案：X”或复述题干；不要以“正确答案是X。”这种废话开头（界面顶部已经显示了正确答案）。
4. 若某题有原始来源说明（如本校期末测试、教学PPT等），不需要重复写“来源：...”，直接写干货解析即可。
5. 严格忠于给定的标准答案进行严谨推导；仅当原题标答确实存在极明显教材口径争议时，在末尾加一句简短提示。
6. 必须覆盖输入列表中的每一个 id，一个都不能漏。

待解析题目列表（JSON）：
"""


def needs_wash(q: dict) -> bool:
    pfx = q["id"].split("-")[0]
    exp = (q.get("explanation") or "").strip()
    if pfx in ("SCH", "408", "PPT"):
        return True
    if not exp or "标准答案：" in exp or "【教学PPT解析" in exp or len(exp) < 20:
        return True
    return False


def extract_json_obj(text: str) -> dict:
    text = text.strip()
    # Strip markdown fences if present
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S)
    if m:
        text = m.group(1)
    else:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            text = text[start : end + 1]
    return json.loads(text)


def call_dsh_batch(batch: list[dict], batch_idx: int, total_batches: int, timeout: int = 240) -> dict[str, str]:
    payload = []
    for q in batch:
        payload.append({
            "id": q["id"],
            "chapter": q.get("chapter", ""),
            "stem": q["stem"],
            "options": q["options"],
            "answer": q["answer"],
        })
    prompt = PROMPT_HEADER + json.dumps(payload, ensure_ascii=False, indent=2)
    t0 = time.time()
    proc = subprocess.run(
        ["dsh", "--profile", "headless", "-"],
        input=prompt,
        text=True,
        capture_output=True,
        timeout=timeout,
    )
    dt = time.time() - t0
    if proc.returncode != 0:
        raise RuntimeError(f"batch {batch_idx}/{total_batches} dsh rc={proc.returncode} ({dt:.1f}s): {proc.stderr[-300:]}")
    out = proc.stdout.strip()
    parsed = extract_json_obj(out)
    if not isinstance(parsed, dict):
        raise RuntimeError(f"batch {batch_idx}/{total_batches} non-dict JSON")
    cleaned = {}
    for q in batch:
        qid = q["id"]
        val = parsed.get(qid)
        if isinstance(val, str) and len(val.strip()) >= 15:
            cleaned[qid] = val.strip()
    print(f"[batch {batch_idx:02d}/{total_batches:02d}] got {len(cleaned)}/{len(batch)} in {dt:.1f}s", flush=True)
    return cleaned


def load_cache() -> dict[str, str]:
    cache: dict[str, str] = {}
    if CACHE_JSONL.exists():
        for line in CACHE_JSONL.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                if "id" in obj and isinstance(obj.get("explanation"), str) and obj["explanation"].strip():
                    cache[obj["id"]] = obj["explanation"].strip()
            except Exception:
                continue
    return cache


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch-size", type=int, default=12)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0, help="If >0, only process this many uncached questions")
    ap.add_argument("--only-ids", type=str, default="", help="Comma-separated IDs to test first")
    ap.add_argument("--apply", action="store_true", help="Write cached explanations into data.json and bump version")
    args = ap.parse_args()

    data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    choices = data["choices"]
    cache = load_cache()

    if args.only_ids:
        want = {x.strip() for x in args.only_ids.split(",") if x.strip()}
        targets = [q for q in choices if q["id"] in want]
    else:
        targets = [q for q in choices if needs_wash(q)]

    todo = [q for q in targets if q["id"] not in cache]
    if args.limit > 0:
        todo = todo[: args.limit]

    print(f"Targets: {len(targets)}, already cached: {len(targets) - len([q for q in targets if q['id'] not in cache])}, todo now: {len(todo)}", flush=True)

    lock = threading.Lock()

    def append_cache(items: dict[str, str]):
        with lock:
            with CACHE_JSONL.open("a", encoding="utf-8") as f:
                for qid, exp in items.items():
                    f.write(json.dumps({"id": qid, "explanation": exp}, ensure_ascii=False) + "\n")
                    cache[qid] = exp

    if todo:
        batches = [todo[i : i + args.batch_size] for i in range(0, len(todo), args.batch_size)]
        failed_qs: list[dict] = []

        def run_one(idx_batch):
            idx, b = idx_batch
            for attempt in range(1, 3):
                try:
                    res = call_dsh_batch(b, idx, len(batches))
                    append_cache(res)
                    missing = [q for q in b if q["id"] not in res]
                    return missing
                except Exception as e:
                    print(f"[batch {idx:02d}/{len(batches):02d}] attempt {attempt} failed: {e}", file=sys.stderr, flush=True)
                    time.sleep(2)
            return b

        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            for missing in ex.map(run_one, enumerate(batches, 1)):
                failed_qs.extend(missing)

        # Retry any stragglers in smaller batches of 6
        if failed_qs:
            print(f"Retrying {len(failed_qs)} missing/failed questions in batches of 6...", flush=True)
            retry_batches = [failed_qs[i : i + 6] for i in range(0, len(failed_qs), 6)]
            with concurrent.futures.ThreadPoolExecutor(max_workers=min(4, args.workers)) as ex:
                for idx, b in enumerate(retry_batches, 1):
                    try:
                        res = call_dsh_batch(b, idx, len(retry_batches))
                        append_cache(res)
                    except Exception as e:
                        print(f"[retry {idx}/{len(retry_batches)}] failed: {e}", file=sys.stderr, flush=True)

    still_missing = [q["id"] for q in targets if q["id"] not in cache]
    print(f"Cache coverage for targets: {len(targets) - len(still_missing)}/{len(targets)}", flush=True)
    if still_missing:
        print("Still missing:", still_missing[:20], flush=True)

    if args.apply:
        updated = 0
        for q in choices:
            if q["id"] in cache and needs_wash(q):
                q["explanation"] = cache[q["id"]]
                updated += 1
        data["meta"]["version"] = "2026.12-v5"
        DATA_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Applied {updated} explanations to {DATA_JSON} (version -> 2026.12-v5)", flush=True)


if __name__ == "__main__":
    main()
