# 句式库与模板

## 一、17 组高频句式（按写作场景）

使用时替换 `[...]`，并确保每个空都来自真实结果。

| # | 写作场景 | 推荐英文表达 |
|---|---|---|
| 1 | 引出研究背景 | With the increasing demand for / importance of `[...]`, ... |
| 2 | 提出研究问题 | A major challenge lies in `[...]`. |
| 3 | 明确研究目标 | This study aims to `[...]`. |
| 4 | 引出建模框架 | To address this issue, we develop `[...]`. |
| 5 | 介绍第一个模型 | For Task 1, we construct `[...]`. |
| 6 | 解释建模目的 | To capture the relationship between `[...]`, ... |
| 7 | 衔接不同模型 | Building upon the results of `[...]`, ... |
| 8 | 描述优化目标 | With the objective of minimizing `[...]`, ... |
| 9 | 介绍模型约束 | Subject to the constraints of `[...]`, ... |
| 10 | 展示实验结果 | The results demonstrate that `[...]`. |
| 11 | 展示具体数值 | The proposed model achieves `[...]`. |
| 12 | 对比基准模型 | Compared with the baseline model, `[...]`. |
| 13 | 分析关键因素 | Further analysis identifies `[...]`. |
| 14 | 介绍灵敏度分析 | Sensitivity analysis reveals that `[...]`. |
| 15 | 描述模型局限 | The applicability of the model depends on `[...]`. |
| 16 | 提出决策建议 | Our findings suggest that `[...]`. |
| 17 | 总结研究价值 | This framework provides a quantitative basis for `[...]`. |

**不要全部背下来**。理解每组承担的"研究表达任务"，按赛题挑选 8–12 组即可覆盖整篇摘要。

## 二、占位符万能模板

> **Summary**
>
> With the increasing importance of [研究背景], [核心现实问题] has become a significant challenge. To address this issue, we develop an integrated modeling framework incorporating [核心研究方法].
>
> For Task 1, we establish a [模型名称] model to [研究目标]. By considering [关键影响因素], the model achieves [关键定量结果]. The results indicate that [重要研究发​现].
>
> For Task 2, building upon the results of Task 1, we formulate a [模型名称] model to [研究目标]. Using [求解方法], we obtain [关键结果]. Compared with [基准方案], the proposed approach [具体改善效果].
>
> For Task 3, we investigate [研究问题] through [模型或分析方法]. The results reveal that [主要发现]. Furthermore, [关键结果或现实解释].
>
> To evaluate the reliability of our framework, we conduct [模型验证方法]. The analysis demonstrates that [实际验证结论及适用条件].
>
> Based on these findings, we recommend [决策建议]. The proposed framework provides a quantitative basis for [现实应用价值].
>
> **Keywords:** [关键词1]; [关键词2]; [关键词3]; [关键词4]

### 使用原则

1. 不要机械使用 `For Task 1 / 2 / 3`；问题高度关联时按研究主题重组。
2. 每个模型段落尽可能包含真实的关键结果（数字 + 指标 + 对比）。
3. 不要为了语言高级而引入正文不存在的算法、实验或结论。
4. 没有做模型对比，就不要用 `outperform`、`superior`、`significantly better`。

## 三、五组"普通 → 科研感"改写对照

| 类型 | 普通 | 升级 |
|---|---|---|
| 介绍模型 → 解释动机 | We use the Random Forest model. | To capture the nonlinear relationships between explanatory variables, we employ a Random Forest model. |
| 主观评价 → 客观结果 | Our model has high prediction accuracy. | The proposed model achieves a MAPE of 4.8% on the held-out test set. |
| 模型堆砌 → 逻辑衔接 | Then, we establish an optimization model. | Using the predicted demand as input, we formulate a multi-objective optimization model. |
| 简单结果 → 现实解释 | Region A has the highest score. | Region A receives the highest priority score, primarily due to its high transportation demand and limited infrastructure capacity. |
| 绝对结论 → 科学结论 | Our model is applicable to all situations. | The model demonstrates consistent performance across the tested scenarios, although its applicability depends on data quality and model assumptions. |

## 四、可直接套用的完整范文（城市交通优化，三任务）

**Title:** Balancing Mobility and Cost: An Integrated Framework for Urban Transportation Optimization

**Summary**

Rapid urbanization has intensified the imbalance between transportation demand and infrastructure capacity, creating significant challenges for sustainable urban mobility. To address this issue, we develop an integrated modeling framework combining traffic demand forecasting, multi-objective optimization, and scenario-based sensitivity analysis.

For Task 1, we construct a Random Forest model to capture the nonlinear relationships among historical traffic flows, weather conditions, and temporal characteristics. The model achieves a mean absolute percentage error (MAPE) of 4.8% on the held-out test set, compared with 6.1% for the linear regression baseline. Further analysis identifies commuting patterns and population density as major factors associated with transportation demand.

For Task 2, using the predicted traffic demand as input, we formulate a multi-objective optimization model that balances commuting efficiency and operational costs. A nondominated sorting genetic algorithm (NSGA-II) is employed to generate alternative resource allocation strategies. The selected solution reduces average commuting time by 12.6% while increasing operational costs by 3.2%, with the greatest improvements observed in areas with limited public transportation services.

For Task 3, we conduct sensitivity analysis under varying demand and budget scenarios. When transportation demand fluctuates within ±15% of its baseline level, the proposed allocation strategy consistently yields shorter average commuting times than the original allocation. However, its effectiveness decreases under severe budget restrictions.

Based on these findings, we recommend prioritizing transportation investment in underserved areas and dynamically adjusting service capacity according to predicted demand. The proposed framework provides a quantitative basis for urban transportation planning under resource constraints.

**Keywords:** Traffic Demand Forecasting; Random Forest; Multi-objective Optimization; NSGA-II; Sensitivity Analysis.

> 注：以上为数学示例，数值不代表任何真实获奖论文结果。使用时必须换成你们自己的结果。

## 五、英文写作微规则

- **时态**：方法/模型用现在时（`we construct`），已完成的实验用过去时或现在完成时（`the model achieved` / `has achieved`），全文保持一致。
- **语态**：以主动语态为主（`we formulate`），被动只用于强调对象（`A nondominated sorting genetic algorithm is employed`）。
- **动词优先于名词化**：用 `we optimize the allocation`，不用 `the optimization of the allocation is performed`。
- **数字格式**：小于 10 用文字（`three scenarios`），指标值用阿拉伯数字（`4.8%`）；区间写 `±15%`；千分位 `1,250`。
- **避免绝对化**：`can`、`suggests`、`under the tested scenarios` 优于 `will`、`proves`、`in all cases`。
- **一句话一个论点**：单句 > 35 词就拆。
- **不用口语连接词**：`Besides`、`What's more`、`Last but not least` 换成 `Furthermore`、`In addition`、`Finally`。
