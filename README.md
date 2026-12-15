# exam_tool

计算机组成原理期末刷题工具：零后端单文件网页，手机和电脑自适应，可离线使用（PWA）。

在线体验：https://coa-exam.pages.dev/

## 功能

- **选择题刷题**：按章节、未做、错题、收藏筛选，支持顺序或随机；答对后自动翻页。
- **随机抽 25 题**：可全库随机、优先未做或优先错题；答完显示得分。
- **简答填空选择**：65 道名词解释、简答题和蜂考考点，共 170 个挖空变体，每空四选一，全对后 1.5 s 跳到下一题。
- **蜂考速通知识点**，以及全库检索。
- 进度保存在浏览器本地（localStorage），可导出或导入 JSON；支持深色模式、快捷键（`?` 查看）、手机滑动切题和下拉关闭抽屉。

## 构建

```bash
python3 build_html.py          # coa_webapp/data.json -> coa_webapp/index.html (+ sw.js / manifest / icon)
python3 -m http.server -d coa_webapp 8000
```

`coa_webapp/` 目录可以直接部署到任意静态托管（Cloudflare Pages、GitHub Pages 等）。

## 目录

| 路径 | 说明 |
|---|---|
| `build_html.py` | 单文件应用模板与打包 |
| `coa_webapp/data.json` | 题库（选择题、挖空题、知识点） |
| `build_coa_webapp.py` / `rebuild_cloze_data.py` / `polish_data.py` / `update_with_fengkao.py` | 早期题库抽取与清洗脚本（依赖本地原始资料，未入库） |
| `ref_cloze_scripts/` | 规则式挖空变体生成器 |
| `tools/llm_cloze_review/` | LLM 两阶段挖空重制（出题 + 审稿）与机器校验 |
| `DEVLOG.md` | 开发日志 |

题目内容整理自课程复习资料，仅供学习交流。
