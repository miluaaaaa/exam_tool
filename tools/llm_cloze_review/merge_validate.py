import json, glob, re, shutil, sys
import os
S = os.path.dirname(os.path.abspath(__file__))  # in/ = input chunks, reviewed_chunks/ = LLM output
DATA = os.path.join(S, "..", "..", "coa_webapp", "data.json")
d = json.load(open(DATA, encoding="utf-8"))
orig = {x["id"]: x for x in d["cloze"]}
res = {}
for f in sorted(glob.glob(f"{S}/reviewed_chunks/chunk_*.json")):
    for x in json.load(open(f, encoding="utf-8")):
        res[x["id"]] = x

problems, dropped, new_cloze = [], [], []
for cid, o in orig.items():
    r = res.get(cid)
    if r is None:
        problems.append(f"{cid}: missing result"); new_cloze.append(o); continue
    if not r.get("keep"):
        dropped.append(f"{cid} 《{o['title']}》: {r.get('reason','')}"); continue
    ans = r.get("clean_answer") or o["answer"]
    good = []
    for vi, v in enumerate(r.get("variants") or []):
        txt, bl = v["cloze_text"], v["blanks"]
        nums = [int(n) for n in re.findall(r"【空(\d+)】", txt)]
        errs = []
        if nums != list(range(1, len(nums) + 1)) or len(nums) != len(bl) or not (1 <= len(bl) <= 6):
            errs.append(f"blank numbering {nums} vs {len(bl)}")
        filled = txt
        for b in sorted(bl, key=lambda b: b["blank_no"]):
            opts = b["options"]
            if b["answer"] not in opts or len(set(opts)) != 4: errs.append(f"opts bad {b}")
            if len(b["answer"]) > 12: errs.append(f"long answer {b['answer']}")
            filled = filled.replace(f"【空{b['blank_no']}】", b["answer"], 1)
        norm = lambda s: re.sub(r"\s+", "", s)
        if norm(filled) not in norm(ans): errs.append("fill-back mismatch")
        if errs: problems.append(f"{cid} v{vi}: {'; '.join(errs)}"); continue
        good.append({"variant_id": f"{cid}_{v['variant_type']}_{vi}", "variant_type": v["variant_type"],
                     "cloze_text": txt, "blanks": [{"blank_no": b["blank_no"], "answer": b["answer"], "options": b["options"]} for b in bl]})
    if not good:
        problems.append(f"{cid}: no valid variants -> dropped"); dropped.append(f"{cid} 《{o['title']}》: 无合格变体"); continue
    new_cloze.append({**{k: o[k] for k in ("id", "type", "title")}, "answer": ans, "variants": good})

print(f"kept {len(new_cloze)}/{len(orig)}  variants {sum(len(x['variants']) for x in new_cloze)}  blanks {sum(len(v['blanks']) for x in new_cloze for v in x['variants'])}")
print("DROPPED:"); [print("  ", x) for x in dropped]
print("PROBLEMS:"); [print("  ", x) for x in problems]
if "--write" in sys.argv:
    shutil.copy(DATA, f"{S}/data.json.bak")
    d["cloze"] = new_cloze
    c = d["meta"].setdefault("counts", {})
    c["variants"] = sum(len(x["variants"]) for x in new_cloze)
    c["total_blanks"] = sum(len(v["blanks"]) for x in new_cloze for v in x["variants"])
    json.dump(d, open(DATA, "w", encoding="utf-8"), ensure_ascii=False)
    print("written")
