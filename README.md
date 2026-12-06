# MCM/ICM Summary Sheet Skill

> 把美赛论文压成**一页**能打的执行摘要 —— 五段式框架 + 定量证据 + 合规排版 + 自动评分。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![Agent Skill](https://img.shields.io/badge/agent-skill-7c3aed.svg)](SKILL.md)

一个给 AI Agent（DeepSeek Harness / 兼容 `SKILL.md` 的 agent）用的技能包：**写、改、查** MCM/ICM（美赛）第一页 Summary Sheet。

![preview](assets/preview.png)

---

## 它解决什么问题

美赛评委只看第一页就开始分档，但大多数摘要栽在同样的地方：

| 病症 | 本技能怎么治 |
|---|---|
| 写成"研究计划"或论文目录复述 | 强制按 **成果** 写，六问自检 |
| 通篇 `high accuracy` / `the effect is good` | 每个任务必须有 **数字 + 指标 + 对比基准** |
| 模型堆砌，看不出子问题之间关系 | 强制写 **输入→输出→下一模型** 的衔接句 |
| 没有验证却宣称 `robust` | 验证段必须有真实检验 + 适用边界 |
| 内容太多溢出第二页 | 生成器按 COMAP 模板排版，检查器预估页容量 |

---

## 安装

仓库根目录**就是** skill 目录（含 `SKILL.md`），所以直接 clone 到 agent 的 skills 目录即可。

### 方式 A：git clone（推荐，可 `git pull` 更新）

**Windows PowerShell**

```powershell
git clone https://github.com/Rfheii/mcm-summary-sheet.git "$env:USERPROFILE\.dsh\skills\mcm-summary-sheet"
```

**macOS / Linux**

```bash
git clone https://github.com/Rfheii/mcm-summary-sheet.git "$HOME/.dsh/skills/mcm-summary-sheet"
```

### 方式 B：一行脚本安装

**Windows**

```powershell
irm https://raw.githubusercontent.com/Rfheii/mcm-summary-sheet/main/install.ps1 | iex
```

**macOS / Linux**

```bash
curl -fsSL https://raw.githubusercontent.com/Rfheii/mcm-summary-sheet/main/install.sh | bash
```

> 若 Windows 提示「在此系统上禁止运行脚本」，改用
> `powershell -ExecutionPolicy Bypass -File .\install.ps1`，
> 或直接用上面的 `irm ... | iex`（走管道执行，不受执行策略限制）。

### 方式 C：手动

下载 ZIP → 解压 → 把整个文件夹放进下面任一目录（按顺序查找，先命中先用）：

| 作用域 | 路径 |
|---|---|
| 全局（所有项目） | `~/.dsh/skills/mcm-summary-sheet/` |
| 全局（兼容约定） | `~/.agents/skills/mcm-summary-sheet/` |
| 单项目 | `<项目>/.dsh/skills/mcm-summary-sheet/` |

> 目录名建议保持 `mcm-summary-sheet`，与 `SKILL.md` 里的 `name` 一致，避免 `/` 菜单里对不上。

### 依赖

```bash
pip install -r requirements.txt   # python-docx, Pillow
```

> 只写不改 docx 的话，纯 Markdown 输出不需要任何依赖；`build` / `check` / `preview` 才需要。

---

## 怎么用

安装后在对话里 **`/`** 选 `mcm-summary-sheet`，或直接输入 `/mcm-summary-sheet`，也可以直接用自然语言点名：

> 用 mcm-summary-sheet，帮我写 2021 年 MCM A 题的摘要页

Agent 会自动加载技能，然后按流程走：抽取结果 → 一句话主张 → 五段式初稿 → 数字审计 → 润色 → 生成 docx → 评分返工。

### 命令行用法

```bash
# 1) 生成 JSON 骨架
python scripts/make_summary.py new -o draft.json

# 2) 填好内容后生成符合 COMAP 模板的 docx
python scripts/make_summary.py build draft.json -o Summary_Sheet.docx

# 3) 自检评分（85 分通过线）
python scripts/make_summary.py check Summary_Sheet.docx

# 4) CI 用：低于阈值返回非零
python scripts/make_summary.py check Summary_Sheet.docx --strict --json report.json

# 5) 不装 Word 也能看单页效果（96 dpi 模拟渲染）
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

直接用示例跑通：

```bash
python scripts/make_summary.py build assets/example.json -o demo.docx
python scripts/make_summary.py check demo.docx
```

---

## 里面有什么

| 文件 | 内容 |
|---|---|
| `SKILL.md` | 主入口：五段式框架、每段验收标准、硬性排版规范、7 步工作流、11 问自检 |
| `references/framework.md` | 方法详解：为什么摘要权重高、普通 vs 优秀对照案例、写作时机、AI 提示词全文 |
| `references/phrasebank.md` | 17 组高频句式、占位符万能模板、5 组 before/after 改写、英文写作微规则 |
| `references/checklist.md` | 提交前 11 问、排版硬指标表、结果一致性核查表模板 |
| `scripts/make_summary.py` | `new` / `build` / `check`：docx 生成 + 100 分制评分 |
| `scripts/preview_page.py` | 96 dpi 单页模拟渲染，输出 `fill_ratio` / 溢出像素 |
| `assets/example.json` | 可直接构建的三任务示例（城市交通优化） |

### 评分维度（`check` 输出）

| 维度 | 分值 | 看什么 |
|---|---|---|
| structure | 30 | 背景 / 框架 / 每任务结果 / 验证 / 结论是否齐全 |
| quantitative | 25 | 数字密度，以及**每个任务段**是否都有数字 |
| linkage | 10 | `building upon`、`using the predicted … as input` 等衔接 |
| validation | 10 | 灵敏度 / 交叉验证 / 不确定性 + 验证得到的数字 |
| language | 15 | 模糊词、超长句（>35 词） |
| compliance | 10 | 图表公式引用、词数区间、单页估算 |

> 示例稿 98 分，占位符骨架 70 分，堆模型名的劣质稿 15 分并给出 3 条 CRITICAL。

---

## 常见问题

**Q：一定要用 DeepSeek Harness 吗？**
A：不。任何读取 `SKILL.md`（或 `~/.agents/skills/`）的 agent 都能用；`scripts/` 是纯 Python，可以脱离 agent 单独跑。

**Q：会给摘要编造数据吗？**
A：技能里写死了红线——数字必须能在正文/结果文件里找到出处，缺了就标 `[待补]` 并告知，不许编。

**Q：生成的 docx 能直接交吗？**
A：能作为底稿。页眉三栏、12 pt Times New Roman、1 英寸页边距、单页都已按 COMAP 要求排好，但**提交前仍要用 Word 打开确认只占一页**（不同机器字体度量略有差异）。

**Q：为什么我的 `/` 菜单里没有它？**
A：`/` 的候选列表按会话缓存。装完请**新建一个对话**（或按 F5 刷新页面）再看。

---

## 仓库结构

```
mcm-summary-sheet/
├── SKILL.md                  # 技能主文件（frontmatter + 正文）
├── README.md
├── LICENSE
├── requirements.txt
├── install.ps1 / install.sh
├── assets/
│   ├── example.json
│   └── preview.png
├── references/
│   ├── framework.md
│   ├── phrasebank.md
│   └── checklist.md
└── scripts/
    ├── make_summary.py
    └── preview_page.py
```

## 贡献

Issue / PR 都欢迎。改内容请优先改 `references/`，`SKILL.md` 只放"必须每次读"的骨架，避免把上下文撑爆。

## License

[MIT](LICENSE)

---

### English

A drop-in agent skill for writing the one-page **MCM/ICM Summary Sheet**: a five-block structure (background 10% / framework 10% / models & results 60% / validation 15% / conclusion 5%), a quantified-evidence rule per task, a COMAP-compliant docx builder, and a 100-point linter. Install by cloning this repo into `~/.dsh/skills/` (or `~/.agents/skills/`), then invoke `/mcm-summary-sheet`.
