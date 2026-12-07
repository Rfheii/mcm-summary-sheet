---
name: mcm-summary-sheet
description: 撰写、改写与校验 MCM/ICM（美赛）第一页 Summary Sheet 摘要页。当任务涉及美赛摘要页、summary sheet、O 奖风格英文执行摘要、把论文成果压缩成一页、按 COMAP 单页模板生成 docx，或检查摘要是否单页合规/有定量结果/与正文一致时调用。内置五段式框架、17 组高频句式、八大失分点、docx 生成器，以及"脚本查形式 + 人工查质量"的两层审查。
whenToUse: 用户要做美赛 summary sheet 或摘要页；已有模型与实验结果需要写成英文摘要；需要把中文论文/结果压缩成一页英文；需要检查摘要页的单页合规性、字数、定量证据、模型逻辑衔接；需要生成带 Problem Chosen / MCM-ICM Summary Sheet / Team Control Number 页眉的 docx。
user-invocable: true
---

# MCM/ICM Summary Sheet 写作与校验

## 0. 核心判断（先读这一段）

Summary Sheet 不是论文的"简介"，而是**执行摘要（Executive Summary）**：评委在 1–3 分钟内只看这一页就决定论文档位。
因此摘要必须能**独立回答**六个问题：

1. 研究了什么问题（研究对象 + 现实矛盾 + 研究目标）
2. 用了什么解决方案（总体建模框架，不是算法清单）
3. 模型有什么特点（为什么这样选、模型之间怎么衔接）
4. 得到什么结果（**定量**，带数字与对比）
5. 结果是否可信（验证、灵敏度、不确定性、情景）
6. 有什么现实意义（决策建议）

一句话准则：**普通摘要告诉评委"你做了什么"，优秀摘要告诉评委"你做出了什么成果"。**
摘要写的是**研究成果，不是研究计划**。

## 0.5 两层质量模型（不要混用）

| 层级 | 谁来做 | 判断什么 | 输出 |
|---|---|---|---|
| Level 1 形式合规 | 脚本 `check` | 单页、字数、段落数、关键词、数字密度、图表公式引用、页眉与字号 | PASS / WARN / FAIL |
| Level 2 学术质量 | 人或 agent（`--review`） | 研究逻辑、模型选择理由、结果解释、证据一致性、贡献、科学表达 | 六维 1–5 分 + 原句证据 |

规则：

- Level 1 全 PASS **不等于**摘要优秀，只说明"形式上能交"。六维全 1 分的摘要同样能过 Level 1。
- Level 2 每条评分必须引用摘要原句；引不出证据就记 1 分。
- 交付时两层结果分开陈述，禁止把形式合规说成"质量达标"。

## 1. 开工前必须收集的输入

缺任何一项都要先向用户要，不要编造：

| # | 输入 | 用途 |
|---|---|---|
| 1 | 完整赛题与各子问题 | 保证覆盖所有 task |
| 2 | 总体建模思路（模型链条） | 写第 2 段与段间衔接 |
| 3 | 各子问题的模型、参数、求解方法 | 写第 3 段 |
| 4 | 实际计算结果（含基准对比、误差指标、改善比例） | 摘要的数字来源 |
| 5 | 验证结果（交叉验证/灵敏度/不确定性/情景） | 写第 4 段 |
| 6 | 结论、建议、局限性 | 写第 5 段 |
| 7 | 年份、题号、控制号、论文标题 | 页眉与标题 |

**红线**：所有数字必须能在正文、代码输出或结果文件中找到出处；找不到就标 `[待补]` 并告知用户，禁止虚构。

## 2. 五段式框架（建议篇幅，非官方评分标准）

| 段落 | 模块 | 核心内容 | 建议篇幅 |
|---|---|---|---|
| 1 | 研究背景 | 现实问题与研究目标 | 10%（1–3 句） |
| 2 | 总体思路 | 核心建模框架与研究路线 | 10%（2–3 句） |
| 3 | 模型与结果 | 各子问题的方法及关键结果 | **60%**（每 task 3–5 句） |
| 4 | 模型验证 | 误差、灵敏度、稳定性 | 15%（2–3 句） |
| 5 | 最终结论 | 现实意义与决策建议 | 5%（1–2 句） |
| — | Keywords | 4–6 个方法/对象关键词 | 1 行 |

### 2.1 研究背景（10%）

只回答三件事：**研究对象是什么？现实矛盾是什么？本文希望解决什么？**
作用是把问题"自然引出来"，不是展示行业资料。控制在 1–3 句。

- ✅ `With the rapid growth of urban populations, the increasing imbalance between transportation demand and infrastructure capacity has become a major challenge for sustainable urban development.`
- ❌ 用 5 句话铺陈城市化率、GDP、政策文件。

### 2.2 总体建模思路（10%）

告诉评委"整套解决方案是什么"，重点是**逻辑关系**，不是罗列算法名。

- ✅ `To address these challenges, we develop an integrated modeling framework that combines demand forecasting, resource allocation, and scenario-based sensitivity analysis.`
- ❌ `We use Random Forest, NSGA-II, TOPSIS, ARIMA and K-means.`

读完这一段，评委应能画出：`Problem → Method → Results → Validation → Implications`。

### 2.3 模型建立与关键结果（60%，最重要）

每个子问题固定写作逻辑：**研究目标 → 建模方法 → 模型特点 → 定量结果 → 研究发​现**。

- 预测类：`For Task 1, we construct a Random Forest model to capture the nonlinear relationships between traffic demand and environmental factors. On the held-out test set, the model achieves a MAPE of 4.8%, outperforming the linear regression baseline (6.1%).`
- 优化类：`For Task 2, we formulate a multi-objective optimization model to balance commuting efficiency and operational costs. The optimized allocation reduces average commuting time by 12.6% while increasing operational costs by only 3.2%.`

每类模型该展示什么结果：

| 模型类型 | 摘要中值得展示的结果 |
|---|---|
| 预测模型 | 预测值、RMSE、MAE、MAPE、R² |
| 优化模型 | 最优方案、成本、收益、改善比例、帕累托前沿 |
| 评价模型 | 综合得分、排名、关键影响因素及权重 |
| 分类模型 | Accuracy、Precision、Recall、F1 |
| 仿真模型 | 系统演化规律、关键阈值、情景差异 |
| 网络模型 | 网络效率、关键节点、连通性变化 |
| 决策模型 | 推荐策略、适用条件、风险与收益 |

**禁止**所有模型都用 "accuracy is high" "the effect is good" 这类模糊评价。

### 2.4 模型验证（15%）

没有验证的结果无法建立可信度。至少覆盖其中两项，并给出**验证得到的数字或条件**：

- 与基准模型对比
- 独立测试集 / 交叉验证
- 参数灵敏度分析（如 ±15% 扰动）
- 不确定性分析（置信区间、蒙特卡洛）
- 不同情景下的表现

- ✅ `Sensitivity analysis reveals that the proposed allocation strategy continues to reduce commuting time when transportation demand varies by ±15% around its baseline level.`
- 注意：灵敏度分析只能支撑**实际测试范围内**的结论，不能宣称"模型在所有条件下都稳定"。验证段要写清适用边界。

### 2.5 现实意义与决策建议（5%）

建模的终点不是算出一个数，而是解决现实问题。用 1–2 句把模型重新接回现实，形成闭环：

- ✅ `Our findings suggest that prioritizing transportation resources in underserved areas can improve overall commuting efficiency under limited budget constraints.`

## 3. 让英文"有科研感"的五组升级

问题往往不是词汇量，而是缺少科学写作逻辑：

| 类型 | 普通表达 | 升级表达 |
|---|---|---|
| 介绍模型 → 解释动机 | We use the Random Forest model. | **To capture the nonlinear relationships between explanatory variables**, we employ a Random Forest model. |
| 主观评价 → 客观结果 | Our model has high prediction accuracy. | The proposed model **achieves a MAPE of 4.8% on the held-out test set**. |
| 模型堆砌 → 逻辑衔接 | Then, we establish an optimization model. | **Using the predicted demand as input**, we formulate a multi-objective optimization model. |
| 简单结果 → 现实解释 | Region A has the highest score. | Region A receives the highest priority score, **primarily due to its high transportation demand and limited infrastructure capacity**. |
| 绝对结论 → 科学结论 | Our model is applicable to all situations. | The model demonstrates consistent performance **across the tested scenarios**, although its applicability depends on data quality and model assumptions. |

完整句式库与占位符模板见 `references/phrasebank.md`。

## 4. 硬性规范（排版，必须逐条满足）

1. Summary Sheet 是解答报告**第一页**，**只能一页**，且计入总页数限制。
2. 12 pt、Times New Roman、单倍行距、1 英寸页边距；英文用清晰可读字号。
3. 页眉三栏：`Problem Chosen` / `<YEAR> MCM/ICM Summary Sheet` / `Team Control Number`（控制号）。
4. **不得**出现学校、导师、队员姓名。
5. 摘要页**不放**图、表、公式、参考文献编号、脚注。
6. 不为塞内容压缩字号、行距、页边距——**删信息**才是正确做法。
7. 篇幅参考：**350–450 words**（五段式 + 段间 6 pt 时，单页有效容量约 400 词）；硬上限 500 词。段落越多、段间距越大，容量越低。不要靠压字号腾空间。
8. 摘要中出现的每个数字、结论，正文必须能对应；不得出现正文没有的算法或实验。

## 5. 工作流（按顺序执行）

**Step 1 — 建"摘要结果提取表"**
先整理再写作。用表格列出：`研究任务 | 核心模型 | 关键结果（带数字） | 验证依据`。这一步能把"写摘要"变成"填表 + 造句"，效率远高于对着空白文档硬写。

**Step 2 — 写一句话主张（one-sentence claim）**
用一句话说清：`为了解决【问题】，我们建立了【框架】，使【指标】从【A】改善到【B】。`
这句话决定摘要重心，写不出来说明结果还没提炼好。

**Step 3 — 按五段式出初稿**
每段先写"信息点"再润色成句；第 3 段每个 task 一段，段首用 `For Task k, ...` 或按研究主题组织（问题高度关联时不要机械分 task）。

**Step 4 — 数字审计**
逐个数字回查正文/结果文件（CSV、json、日志）；确认单位、口径、对比基准一致；`4.8%` 不能正文写成 `5%`。

**Step 5 — 语言润色**
删空话（"This problem is very important"）、删重复、动词化、统一时态（方法用现在时，实验用过去时/现在完成时）、控制单句 ≤ 35 词。

**Step 6 — 生成合规 docx**
把内容写成 JSON（结构见 `assets/example.json`），运行：

```bash
python scripts/make_summary.py build draft.json -o Summary_Sheet.docx
```

生成件已内置页眉三栏、12 pt Times New Roman、1 英寸页边距、标题与 Summary 标签。
若系统没有 `python` 命令，改用任意 Python 3.9+ 解释器，并确保已安装 `python-docx` 与 `Pillow`。

**Step 7 — 目视确认单页（关键）**
本机没有 Word/LibreOffice 时，用同版式的 96 dpi 模拟渲染判断是否溢出：

```bash
python scripts/preview_page.py Summary_Sheet.docx -o preview.png   # 也接受 draft.json
```

输出 `fill_ratio`（>1.0 即溢出）与 `overflow_px`；`preview.png` 可直接看版面。它按 Times New Roman 字体宽度与同一版式计算，比估算更可靠，但**最终仍以 Word 实际分页为准**。

**Step 8 — 形式合规检查（Level 1）**

```bash
python scripts/make_summary.py check Summary_Sheet.docx
python scripts/make_summary.py check Summary_Sheet.docx --strict   # 任一 FAIL 返回非零
```

脚本只判定**形式**：单页、字数、段落数、关键词数、数字密度、每个 task 是否有数字、有无图表公式引用、页眉/字号/页边距。它**不判断学术质量**，所以输出里没有"总分"，只有 PASS / WARN / FAIL。

**Step 9 — 质量审查（Level 2，不可省略）**

```bash
python scripts/make_summary.py check Summary_Sheet.docx --review review.md
```

得到六维审查表（研究逻辑、模型选择合理性、结果解释、证据一致性、贡献/创新、科学表达），逐项 1–5 分，**每条都必须引用摘要原句作为证据**，引不出证据就记 1 分。

Level 1 PASS 只表示"能交"，不表示"写得好"。一份六维全 1 分的摘要照样能通过 Level 1。**不要把 Level 1 的结果说成"摘要质量达标"**，对外表述统一为"形式合规已通过，学术质量见 review.md"。

## 6. 提交前 11 问（逐项回答 yes/no）

1. 能否独立概括整篇论文？
2. 是否覆盖赛题所有主要研究任务？
3. 是否清楚说明核心建模方法？
4. 是否解释模型选择的合理性？
5. 是否展示关键**定量**结果？
6. 是否体现不同模型之间的关系？
7. 是否展示**实际开展过**的模型验证？
8. 是否解释结论的现实意义？
9. 是否与正文、代码、实验数据一致？
10. 是否避免虚构数据和夸大结论？
11. 是否符合官方摘要页排版规范（单页、12 pt、页眉）？

## 7. 八大失分点（写作时对照排除）

| 常见问题 | 修改方向 |
|---|---|
| 背景介绍过长 | 只保留与建模目标直接相关的信息 |
| 只介绍模型名称 | 补充建模目的与关键结果 |
| 大量模糊评价 | 换成真实定量指标 |
| 子问题之间缺乏联系 | 明确模型之间的输入输出关系 |
| 堆砌复杂算法 | 突出核心方法与研究贡献 |
| 缺少模型验证 | 补充实际开展的验证及结果 |
| 夸大模型适用范围 | 写明假设、情景与局限性 |
| 摘要与正文结果不一致 | 逐项核查模型、数据及结论 |

最需警惕的"高级低质摘要"：堆满术语和十几个模型名，却没有一条有价值的研究结论——本质仍是算法清单。

## 8. 产出物

默认交付三件：

1. `Summary_Sheet.docx`（单页、合规排版）
2. 英文摘要正文 + 中文参考译文（便于队内核对）
3. 一致性检查表（数字 → 正文出处）+ Level 1 合规报告 + 已填写的 Level 2 审查表

## 9. 参考文件

- `references/framework.md` — 五段式方法详解、每段验收标准、验证与建议写法、写作时机与 AI 提示词全文
- `references/phrasebank.md` — 17 组高频句式、占位符万能模板、五组 before/after 对照
- `references/checklist.md` — 提交前 11 问、排版规范、结果一致性核查表模板
- `scripts/make_summary.py` — docx 生成器（`build`）、Level 1 形式检查（`check`）、Level 2 审查表（`--review`）、JSON 骨架（`new`）
- `scripts/preview_page.py` — 96 dpi 单页版式模拟渲染，先于 Word 发现溢出
- `assets/example.json` — 可直接构建的示例（城市交通优化，三任务，Level 1 全 PASS）

## 10. 安装位置

本 skill 需要放在所用 agent 的 skills 目录下：全局通常为 `~/.agents/skills/` 或 `~/.claude/skills/`，项目级为 `<项目>/.agents/skills/`。同名技能以项目级优先，具体目录名以该 agent 的文档为准。目录名建议与 `name` 字段一致，否则 `/` 菜单中的名称可能对不上。
