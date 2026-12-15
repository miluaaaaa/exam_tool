import json, glob, os
import os
S = os.path.dirname(os.path.abspath(__file__))  # in/ = input chunks, reviewed_chunks/ = LLM output
chunks = sorted(glob.glob(f"{S}/in/chunk_*.json"))

RULES = """
你是《计算机组成原理》期末命题专家。为每道题设计“简答题挖空四选一”练习。规则：
1. 先判断题目是否值得保留：answer 残缺、与 title 不对应、纯符号罗列看不懂、或无考点价值 -> keep=false 并写 reason。
2. clean_answer：在忠于原答案的前提下整理成通顺、完整、学生能看懂的标准答案（修正断行、补全明显缺失的连接词；不得编造新知识点；可用 \\n 分条）。
3. 每道保留题给 2~3 个 variant，每个 variant 的 cloze_text 必须是 clean_answer（或其连续片段，≥60% 内容）把若干关键词替换成【空1】【空2】…（从 1 连续编号）。
4. 挖空只挖“核心术语/关键数值/关键概念”，答案 2~8 个汉字（英文缩写如 CF、DMA 可以）；严禁挖整句、动宾短语、“以减少访存次数”这类分句；每个 variant 2~5 个空；不同 variant 挖不同位置。
5. 每空 4 个选项（含正确答案，随机位置，互不相同）。3 个干扰项必须：同一知识领域、同词性同类别、长度相近、看起来合理但确定错误（如“阶码”配“尾数/基数/符号位”，“微程序控制”配“硬布线控制/中断控制/DMA 控制”）。严禁“因为/不用/外存”等无关词，严禁干扰项其实也正确（同义词）。
6. 把 【空N】 代回答案后句子必须通顺且与 clean_answer 完全一致。
7. variant_type 取值：core_terms / logic_structure / function_effect / detail_back_half / exam_mixed。
"""

SCHEMA = {
  "type": "array",
  "items": {"type": "object", "required": ["id", "keep"], "properties": {
    "id": {"type": "string"}, "keep": {"type": "boolean"}, "reason": {"type": "string"},
    "clean_answer": {"type": "string"},
    "variants": {"type": "array", "items": {"type": "object", "required": ["variant_type", "cloze_text", "blanks"], "properties": {
      "variant_type": {"type": "string"}, "cloze_text": {"type": "string"},
      "blanks": {"type": "array", "items": {"type": "object", "required": ["blank_no", "answer", "options"], "properties": {
        "blank_no": {"type": "integer"}, "answer": {"type": "string"},
        "options": {"type": "array", "items": {"type": "string"}, "minItems": 4, "maxItems": 4}}}}}}}}}
}

async def do_chunk(path):
    name = os.path.basename(path)
    items = open(path, encoding="utf-8").read()
    draft = await agent(f"简答题挖空重制 {name}\n{RULES}\n题目（JSON）：\n{items}\n\n直接用 finish 返回结果数组（每个输入 id 一条），不要写文件。",
                        schema=SCHEMA, role=f"Gemini Flash 出题 {name}", model="flash")
    final = await agent(f"独立审稿 {name}\n{RULES}\n下面是原题与另一位出题人的草稿。逐题逐空严格审查：答案是否正确、干扰项是否同类且确定错误、是否有挖整句、代回是否通顺、clean_answer 是否忠于原文、该删的题是否该删（或误删）。直接修正所有问题，用 finish 返回修正后的完整数组（同 schema）。\n原题：\n{items}\n草稿：\n{json.dumps(draft, ensure_ascii=False)}",
                        schema=SCHEMA, role=f"Gemini Pro 审稿 {name}", model="pro")
    json.dump(final, open(f"{S}/reviewed_chunks/{name}", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log(f"{name}: {sum(1 for x in final if x.get('keep'))}/{len(final)} kept")
    return len(final)

phase("出题+审稿")
res = await parallel(chunks, lambda p: do_chunk(p))
print("total items", sum(res))
