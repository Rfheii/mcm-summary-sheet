# MCM/ICM Summary Sheet Skill

> 为 MCM/ICM（美赛）第一页 Summary Sheet 提供写作规范、句式库、单页 docx 生成器与检查脚本。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![Agent Skill](https://img.shields.io/badge/agent-skill-7c3aed.svg)](SKILL.md)

![preview](assets/preview.png)

---

## 这个仓库是什么

一个遵循 `SKILL.md` 约定的 agent 技能包，同时也可以脱离 agent 单独使用。它把摘要写作拆成四件可执行的事：

1. **写作规范**：五段式框架、每段的验收标准、COMAP 排版要求。
2. **句式库**：17 组高频句式与占位符模板，覆盖从背景到决策建议。
3. **生成器**：由 JSON 生成符合官方模板的单页 docx（页眉三栏、12 pt、1 英寸页边距）。
4. **检查脚本**：按结构、定量证据、模型衔接、验证、语言、排版六项打分，并估算是否会溢出到第二页。

### 适用

- 已有模型与实验结果，需要把它们压缩成一页英文摘要。
- 需要检查现有摘要是否存在"只报模型名、没有数字、缺验证、超出单页"等问题。
- 需要一个可复用、可版本管理的摘要写作流程与模板。

### 不适用

- 没有真实结果时，它不会替你生成结论。脚本只做排版与形式检查，不判断研究本身的价值。
- 分数是启发式估计，不是官方评分标准；最终仍应以人工判断和 Word 中的实际排版为准。
- 它不替代对赛题的理解，也不保证任何奖项。

---

## 安装

把整个文件夹放进你所用 agent 的 **skills 目录**即可。不同 agent 的目录名不同，常见约定：

| 作用域 | 目录示例 |
|---|---|
| 全局（所有项目） | `~/.claude/skills/`、`~/.agents/skills/` |
| 单项目 | `<项目>/.claude/skills/`、`<项目>/.agents/skills/` |

如果表里没有你用的 agent，查它文档中关于 skills 的章节，把文件夹放进去即可；目录名建议保持 `mcm-summary-sheet`，与 `SKILL.md` 中的 `name` 一致。

### 方式 A：git clone（推荐，可 `git pull` 更新）

```powershell
# Windows：把 .agents 换成你所用 agent 的目录名
git clone https://github.com/Rfheii/mcm-summary-sheet.git "$env:USERPROFILE\.agents\skills\mcm-summary-sheet"
```

```bash
# macOS / Linux
git clone https://github.com/Rfheii/mcm-summary-sheet.git "$HOME/.agents/skills/mcm-summary-sheet"
```

仓库根目录就是技能目录（`SKILL.md` 在根上），因此 clone 下来即可被识别，不需要再移动文件。

### 方式 B：一键脚本

```powershell
irm https://raw.githubusercontent.com/Rfheii/mcm-summary-sheet/main/install.ps1 | iex
```

```bash
curl -fsSL https://raw.githubusercontent.com/Rfheii/mcm-summary-sheet/main/install.sh | bash
```

脚本会依次检查 `.claude`、`.agents` 等常见 skills 目录，选一个已存在的写入；都找不到时默认创建 `~/.agents/skills/mcm-summary-sheet`。也可以显式指定：

```powershell
.\install.ps1 -Target "D:\path\to\skills\mcm-summary-sheet"
# 若系统禁止运行脚本：
# powershell -ExecutionPolicy Bypass -File .\install.ps1 -Target ...
```

```bash
SKILL_DIR="$HOME/.claude/skills/mcm-summary-sheet" ./install.sh
```

### 方式 C：手动

下载 ZIP，解压后把 `mcm-summary-sheet` 文件夹复制到上表任一目录。

### 依赖

```bash
pip install -r requirements.txt   # python-docx, Pillow
```

只输出 Markdown 文本时不需要任何依赖；`build`、`check`、`preview` 三个命令才需要 Python 包。

---

## 使用

### 通过 agent

在对话里输入 `/mcm-summary-sheet`（部分客户端需要先新建对话才会出现在 `/` 列表中），或直接说明：

> 用 mcm-summary-sheet，把这些结果写成摘要页

agent 会读取 `SKILL.md` 并按 7 步流程执行：整理结果 → 一句话主张 → 五段式初稿 → 数字审计 → 润色 → 生成 docx → 评分返工。

### 通过命令行

```bash
# 1) 生成 JSON 骨架
python scripts/make_summary.py new -o draft.json

# 2) 生成符合 COMAP 模板的 docx
python scripts/make_summary.py build draft.json -o Summary_Sheet.docx

# 3) 自检评分
python scripts/make_summary.py check Summary_Sheet.docx

# 4) CI 用：未达标时返回非零
python scripts/make_summary.py check Summary_Sheet.docx --strict --json report.json

# 5) 没有 Word 时预览单页效果（96 dpi 模拟渲染）
python scripts/preview_page.py Summary_Sheet.docx -o preview.png
```

`draft.json` 结构：

```json
{
  "year": "2027",
  "contest": "MCM/ICM",
  "problem": "B",
  "control_number": "2300000",
  "title": "Balancing Mobility and Cost: An Integrated Framework for Urban Transportation Optimization",
  "summary": ["第一段背景…", "第二段总体框架…", "第三段 Task 1…", "…", "结论段…"],
  "keywords": ["Traffic Demand Forecasting", "Random Forest", "NSGA-II"]
}
```

用仓库自带示例跑通全流程：

```bash
python scripts/make_summary.py build assets/example.json -o demo.docx
python scripts/make_summary.py check demo.docx
```

---

## 五段式框架

摘要篇幅按功能分配，而非平均切分。以下比例是写作建议，不是官方评分标准：

| 段落 | 模块 | 内容 | 篇幅 |
|---|---|---|---|
| 1 | 研究背景 | 研究对象、现实矛盾、本文目标 | 10%（1–3 句） |
| 2 | 总体思路 | 建模框架与研究路线 | 10% |
| 3 | 模型与结果 | 每个子问题的方法与关键结果 | **60%** |
| 4 | 模型验证 | 基准对比、灵敏度、不确定性 | 15% |
| 5 | 结论 | 现实意义与决策建议 | 5% |
| — | Keywords | 4–6 个方法或对象 | 1 行 |

第三段的固定写法是：研究目标 → 建模方法 → 模型特点 → 定量结果 → 研究发​现，并且每个任务段至少要有一个数字与对比基准。

## 检查维度

`check` 按六项打分，总分 100，通过线 85：

| 维度 | 分值 | 检查内容 |
|---|---|---|
| structure | 30 | 背景、框架、各任务结果、验证、结论是否齐全 |
| quantitative | 25 | 数字密度，以及每个任务段是否都有数字 |
| linkage | 10 | 模型之间的衔接表述 |
| validation | 10 | 灵敏度、交叉验证、不确定性，且给出验证结果 |
| language | 15 | 模糊表述、超长句（>35 词） |
| compliance | 10 | 图表公式引用、词数区间、单页估算 |

同时输出 CRITICAL 项（超出单页、含图表公式、无任何定量结果等）。示例稿 98 分，占位符骨架 70 分，堆模型名且无数字的稿件 15 分。

## 目录内容

| 文件 | 内容 |
|---|---|
| `SKILL.md` | 主文件：框架、验收标准、排版规范、工作流、自检清单 |
| `references/framework.md` | 方法详解、普通与优秀摘要对照、写作时机、可复用提示词 |
| `references/phrasebank.md` | 17 组句式、占位符模板、5 组改写对照、英文写作细则 |
| `references/checklist.md` | 提交前 11 问、排版硬指标、结果一致性核查表模板 |
| `scripts/make_summary.py` | `new` / `build` / `check` |
| `scripts/preview_page.py` | 单页版式模拟渲染，输出 `fill_ratio` 与溢出像素 |
| `assets/example.json` | 三任务示例（城市交通优化） |

## 已知限制

- 页容量估算基于字体度量与行数近似，不同机器、不同字体版本可能相差几行，**提交前务必用 Word 打开确认只占一页**。
- 评分是规则匹配，不理解语义：写得再通顺但缺少数字，分数依然会低；反之亦然。
- 示例中的数值均为虚构的演示数据，不代表任何真实获奖论文的结果。
- 关键词、页眉信息需要使用者自行核对，脚本不会校验控制号是否真实。

## License

[MIT](LICENSE)

---

### English

A `SKILL.md`-based agent skill for the one-page **MCM/ICM Summary Sheet**, usable with or without an agent. It ships a five-block writing framework (background 10% / framework 10% / models & results 60% / validation 15% / conclusion 5%), a sentence bank, a COMAP-compliant docx builder, and a six-dimension linter (100 points, pass at 85) with a single-page overflow estimate. Install by copying this folder into your agent's skills directory (e.g. `~/.agents/skills/` or `~/.claude/skills/`), then invoke `/mcm-summary-sheet`. The score is heuristic: always confirm the final layout in Word.
