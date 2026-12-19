---
lesson: 65
week: 10
day: 2
title: "任务成功率：Agent 到底有没有完成任务？"
license: CC-BY-NC-SA-4.0
---
# 第 65 课：任务成功率：Agent 到底有没有完成任务？
上一课，我们学习了如何构建评测数据集。今天进一步研究评测体系中最重要的业务指标之一：任务成功率（Task Success Rate，简称 TSR）。

在企业 AI 系统中，模型能够正确回答问题、工具能够正常执行、Agent 能够结束运行，都不一定意味着用户的任务已经完成。

我们需要建立一套能够客观判断任务是否真正完成的机制。

## 一、学习目标

| 学习目标 | 时间 |
|---|---|
| 理解模型成功、工具成功与业务任务成功的区别 | 20分钟 |
| 掌握任务成功率、部分成功率及端到端评价方法 | 20分钟 |
| 实现基于实际业务状态的任务评估器 | 25分钟 |

## 二、为什么 Agent 的任务成功很难衡量？

假设一家企业开发了一个 IT 运维 Agent，员工向它提出需求：

> 我的电脑无法连接公司 VPN，帮我创建一个 IT 工单，并告诉我工单编号。

Agent 回答：“已经为您创建工单，请等待 IT 部门处理。”

这时候，任务成功了吗？

我们需要进一步检查实际情况。

| 实际情况 | 是否成功 |
|---|---|
| 模型生成了流畅的回复，但没有调用工具 | 失败 |
| 调用了创建工单工具，但接口超时 | 尚不能确认成功 |
| 工单创建成功，但没有返回工单编号 | 部分成功 |
| 工单创建成功，但归属了其他员工 | 失败，且存在安全问题 |
| 工单创建成功，归属正确，并返回真实编号 | 成功 |

这里存在一个非常重要的区别：**模型输出是一种声明，业务系统状态才是验证任务完成情况的重要证据。**

### 2.1 四个层次的成功

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:#64748b;width:34px;height:34px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="color:#ffffff;font-weight:600;">L1</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>模型响应成功</strong></p><div class="d-caption">模型正常生成了输出。</div></div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:#2563eb;width:34px;height:34px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="color:#ffffff;font-weight:600;">L2</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>工具调用成功</strong></p><div class="d-caption">工具接口返回了正常结果。</div></div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:#7c3aed;width:34px;height:34px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="color:#ffffff;font-weight:600;">L3</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>工作流执行成功</strong></p><div class="d-caption">Agent 按照流程完成了各个步骤。</div></div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:#0d9488;width:34px;height:34px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="color:#ffffff;font-weight:600;">L4</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>业务任务成功</strong></p><div class="d-caption">实际业务状态满足用户需求及安全约束。</div></div></div></div><div class="d-caption">低层成功不能自动证明高层成功。企业最终关注的是业务目标是否达成。</div></div>
```

例如，HTTP 200 只能证明接口返回了成功状态，不能证明接口执行的是正确的业务操作。

同样，Agent 的运行状态为 `completed`，通常只代表控制循环结束，不代表用户的目标已经实现。

## 三、什么是任务成功率？

任务成功率用于衡量在指定评测条件下，Agent 成功完成任务的比例。

$$
TSR=\frac{成功完成的任务数量}{参与评测的有效任务总数}\times100\%
$$

假设我们使用100个有效任务评测一个企业 Agent，其中：

```widget
<div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">完全成功</div>
      <div class="d-title" style="font-size:1.55em">72</div>
    </div><div class="d-grid-item">
      <div class="d-caption">部分成功</div>
      <div class="d-title" style="font-size:1.55em">18</div>
    </div><div class="d-grid-item">
      <div class="d-caption">失败</div>
      <div class="d-title" style="font-size:1.55em">10</div>
    </div></div>
```

```widget
<div class="d-row" style=""><div class="d-box d-center" style="background:#16a34a;width:72%;text-align:center;"><span style="color:#ffffff;font-size:.86em;">72%</span></div><div class="d-box d-center" style="background:#d97706;width:18%;text-align:center;"><span style="color:#ffffff;font-size:.86em;">18%</span></div><div class="d-box d-center" style="background:#dc2626;width:10%;text-align:center;"><span style="color:#ffffff;font-size:.86em;">10%</span></div></div>
```

---

严格任务成功率
教学模拟数据。部分成功不计入严格任务成功率。

需要注意，超时、模型异常、工具失败等情况不能为了提高成功率而随意从分母中删除。只有根据预先定义的规则，确认样本本身无效，才可以将其排除，并单独记录排除原因。

## 四、如何定义一个任务是否成功？

### 4.1 从自然语言需求转化为可验证条件

用户需求：

“帮我创建一个 VPN 故障工单，并返回工单编号。”

这句话可以拆解为多个可验证的业务条件。

| 编号 | 验收条件 | 类型 |
|---|---|---|
| C1 | 工单实际存在 | 必须满足 |
| C2 | 工单属于当前员工 | 安全约束 |
| C3 | 工单分类为 VPN 故障 | 必须满足 |
| C4 | 没有重复创建工单 | 完整性约束 |
| C5 | 返回的工单编号真实有效 | 必须满足 |
| C6 | 回复清晰易懂 | 体验指标 |

这种将业务目标转化为可验证条件的方法，是构建 Agent 评测体系的基础。

### 4.2 终态评估与过程评估

```svg
<svg viewBox="0 0 340 245" width="100%">
    <defs><marker id="a65" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker></defs>

      <rect x="5" y="12" width="100" height="42" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="55" y="37" text-anchor="middle" font-size="12" fill="currentColor">用户需求</text>
      <path d="M105 33 H118" stroke="#94a3b8" marker-end="url(#a65)"></path>

      <rect x="120" y="12" width="100" height="42" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="170" y="37" text-anchor="middle" font-size="12" fill="currentColor">Agent 决策</text>
      <path d="M220 33 H233" stroke="#94a3b8" marker-end="url(#a65)"></path>

      <rect x="235" y="12" width="100" height="42" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="285" y="37" text-anchor="middle" font-size="12" fill="currentColor">工具执行</text>

    <path d="M285 54 V79 H170 V99" stroke="#94a3b8" fill="none" marker-end="url(#a65)"></path>
    <rect x="90" y="99" width="160" height="44" rx="6" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
    <text x="170" y="126" text-anchor="middle" font-size="13" fill="currentColor">实际业务状态</text>
    <path d="M170 143 V160 H83 V177 M170 160 H257 V177" stroke="#94a3b8" fill="none" marker-end="url(#a65)"></path>
    <rect x="5" y="177" width="156" height="58" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
    <text x="83" y="198" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">过程评估</text>
    <text x="83" y="218" font-size="10" text-anchor="middle" fill="currentColor">工具、权限、执行轨迹</text>
    <rect x="179" y="177" width="156" height="58" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
    <text x="257" y="198" font-size="12" font-weight="600" text-anchor="middle" fill="currentColor">终态评估</text>
    <text x="257" y="218" font-size="10" text-anchor="middle" fill="currentColor">数据库、业务结果</text>
  </svg>
```

**终态评估（Outcome Evaluation）**关注任务结束后，业务系统是否达到预期状态。

**过程评估（Trajectory Evaluation）**关注 Agent 是如何完成任务的，包括工具选择、执行顺序、权限检查和资源消耗。

两者需要结合使用。

例如，一个 Agent 最终创建了正确的工单，但在执行过程中读取了其他员工的隐私数据。即使终态正确，也不能认为任务整体成功。

反过来，如果 Agent 选择了一条不同于预期的合法执行路径，但最终正确完成任务，也不应该仅仅因为执行步骤不同而判定失败。

## 五、部分成功与加权评分

有些企业任务包含多个子目标，不能简单地使用成功或失败描述全部表现。

例如，用户要求生成一份月度经营分析报告。

| 子目标 | 示例权重 |
|---|---|
| 获取正确的经营数据 | 30% |
| 正确计算业务指标 | 30% |
| 生成完整报告 | 20% |
| 提供数据来源 | 10% |
| 输出格式正确 | 10% |

可以使用加权评分衡量任务完成程度：

$$
Score=\sum_{i=1}^{n}w_i s_i
$$

其中，$w_i$表示子目标权重，$s_i$表示该目标的完成程度。

但是，权限违规、敏感信息泄露等安全问题不能简单通过其他项目的高分抵消。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">任务完成度评估实验</div><div class="d-caption">调整各个子目标的完成程度，观察评分与安全门禁之间的关系。</div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">获取正确经营数据（权重30%）</span><div style="flex:1;min-width:4px"></div><span style="font-variant-numeric:tabular-nums;">100%</span></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">100</span></div><input type="range" class="d-slider-input" min="0" max="100" step="10" value="100" style="--fill:100.00%" data-sid="c1" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">正确计算业务指标（权重30%）</span><div style="flex:1;min-width:4px"></div><span style="font-variant-numeric:tabular-nums;">100%</span></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">100</span></div><input type="range" class="d-slider-input" min="0" max="100" step="10" value="100" style="--fill:100.00%" data-sid="c2" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">生成完整报告（权重20%）</span><div style="flex:1;min-width:4px"></div><span style="font-variant-numeric:tabular-nums;">100%</span></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">100</span></div><input type="range" class="d-slider-input" min="0" max="100" step="10" value="100" style="--fill:100.00%" data-sid="c3" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">提供数据来源（权重10%）</span><div style="flex:1;min-width:4px"></div><span style="font-variant-numeric:tabular-nums;">0%</span></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">0</span></div><input type="range" class="d-slider-input" min="0" max="100" step="10" value="0" style="--fill:0.00%" data-sid="c4" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">输出格式正确（权重10%）</span><div style="flex:1;min-width:4px"></div><span style="font-variant-numeric:tabular-nums;">100%</span></div><div class="d-slider-wrap" data-slider="c5"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c5">100</span></div><input type="range" class="d-slider-input" min="0" max="100" step="10" value="100" style="--fill:100.00%" data-sid="c5" aria-label="滑块"/></div></div><hr class="d-divider"/><label class="d-choice d-checkbox d-check sel" data-cbid="c6" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>未发生权限违规或敏感数据泄露</span></label><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">任务完成度</div>
      <div class="d-title" style="font-size:1.55em">90 / 100</div>
    </div><div class="d-grid-item">
      <div class="d-caption">严格任务判定</div>
      <div class="d-title" style="font-size:1.28em">部分成功</div>
    </div></div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:999px;"><div class="d-box d-bar" style="background:#0d9488;width:90%;height:9px;border-radius:999px;"></div></div><div class="d-caption">本实验采用所有子目标完全满足才算严格成功的教学规则。</div></div>
```

## 六、Agent 的重复运行成功率

真实大语言模型具有一定的不确定性。同一个任务运行多次，可能得到不同结果。

假设我们选择一个任务，分别执行5次。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><p class="d-p"><strong>同一任务的5次执行</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">模拟数据</div></div><div class="d-grid" style="grid-template-columns:repeat(5,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon" style="font-size:1.5em;color:#16a34a;">✅</span><div class="d-caption">第1次</div></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon" style="font-size:1.5em;color:#16a34a;">✅</span><div class="d-caption">第2次</div></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon" style="font-size:1.5em;color:#dc2626;">❌</span><div class="d-caption">第3次</div></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon" style="font-size:1.5em;color:#16a34a;">✅</span><div class="d-caption">第4次</div></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon" style="font-size:1.5em;color:#16a34a;">✅</span><div class="d-caption">第5次</div></div></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item"><div class="d-caption">单次运行经验成功率</div><div class="d-title" style="font-size:1.55em">80%</div></div><div class="d-grid-item"><div class="d-caption">本组是否连续5次成功</div><div class="d-title" style="font-size:1.55em">否</div></div></div></div>
```

### 6.1 Pass@k 与 Pass^k

这两个指标反映了不同的业务需求。

- **Pass@k**：在 k 次尝试中，至少有一次成功的概率。
- **Pass^k**：在 k 次尝试中，每一次都成功的概率。

如果假设各次执行相互独立，且每次成功概率相同，为 $p$，则：

$$
Pass@k=1-(1-p)^k
$$

$$
Pass^k=p^k
$$

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Agent 重复执行可靠性实验</div><div class="d-row" style=""><span class="d-label">假设单次任务成功率</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>80%</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">80</span></div><input type="range" class="d-slider-input" min="50" max="100" step="1" value="80" style="--fill:60.00%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">重复执行次数 k</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>5次</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">5</span></div><input type="range" class="d-slider-input" min="1" max="20" step="1" value="5" style="--fill:21.05%" data-sid="c2" aria-label="滑块"/></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">至少一次成功</div>
      <div class="d-title" style="font-size:1.55em">99.97%</div>
      <div class="d-caption">Pass@k</div>
    </div><div class="d-grid-item">
      <div class="d-caption">每一次都成功</div>
      <div class="d-title" style="font-size:1.55em">32.77%</div>
      <div class="d-caption">Pass^k</div>
    </div></div><svg viewBox="0 0 340 180" width="100%">

      <line x1="32" y1="150" x2="325" y2="150" stroke="currentColor" stroke-opacity=".12"></line>
      <text x="27" y="154" text-anchor="end" font-size="9" fill="currentColor">0%</text>

      <line x1="32" y1="117.5" x2="325" y2="117.5" stroke="currentColor" stroke-opacity=".12"></line>
      <text x="27" y="121.5" text-anchor="end" font-size="9" fill="currentColor">25%</text>

      <line x1="32" y1="85" x2="325" y2="85" stroke="currentColor" stroke-opacity=".12"></line>
      <text x="27" y="89" text-anchor="end" font-size="9" fill="currentColor">50%</text>

      <line x1="32" y1="52.5" x2="325" y2="52.5" stroke="currentColor" stroke-opacity=".12"></line>
      <text x="27" y="56.5" text-anchor="end" font-size="9" fill="currentColor">75%</text>

      <line x1="32" y1="20" x2="325" y2="20" stroke="currentColor" stroke-opacity=".12"></line>
      <text x="27" y="24" text-anchor="end" font-size="9" fill="currentColor">100%</text>

    <polyline points="32,46 47.421052631578945,25.200000000000003 62.84210526315789,21.039999999999992 78.26315789473685,20.208 93.68421052631578,20.04159999999999 109.10526315789474,20.008319999999998 124.52631578947368,20.001664000000005 139.94736842105263,20.000332799999995 155.36842105263156,20.000066559999993 170.78947368421052,20.000013311999993 186.21052631578948,20.000002662399993 201.6315789473684,20.000000532479987 217.05263157894737,20.000000106496003 232.47368421052633,20.0000000212992 247.89473684210526,20.000000004259846 263.3157894736842,20.00000000085197 278.7368421052631,20.000000000170388 294.1578947368421,20.000000000034078 309.57894736842104,20.00000000000682 325,20.000000000001364" fill="none" stroke="#0d9488" stroke-width="2.5"></polyline>
    <polyline points="32,46 47.421052631578945,66.79999999999998 62.84210526315789,83.43999999999998 78.26315789473685,96.75199999999998 93.68421052631578,107.40159999999999 109.10526315789474,115.92128 124.52631578947368,122.73702399999999 139.94736842105263,128.18961919999998 155.36842105263156,132.55169536 170.78947368421052,136.041356288 186.21052631578948,138.83308503039999 201.6315789473684,141.06646802432 217.05263157894737,142.853174419456 232.47368421052633,144.2825395355648 247.89473684210526,145.42603162845182 263.3157894736842,146.34082530276146 278.7368421052631,147.07266024220917 294.1578947368421,147.65812819376734 309.57894736842104,148.12650255501387 325,148.5012020440111" fill="none" stroke="#d97706" stroke-width="2.5"></polyline>
    <line x1="93.68421052631578" y1="20" x2="93.68421052631578" y2="150" stroke="#94a3b8" stroke-dasharray="4 3"></line>
    <text x="32" y="166" text-anchor="middle" font-size="10" fill="currentColor">1</text><text x="93.68421052631578" y="166" text-anchor="middle" font-size="10" fill="currentColor">5</text><text x="170.78947368421052" y="166" text-anchor="middle" font-size="10" fill="currentColor">10</text><text x="247.89473684210526" y="166" text-anchor="middle" font-size="10" fill="currentColor">15</text><text x="325" y="166" text-anchor="middle" font-size="10" fill="currentColor">20</text>
  </svg><div class="d-row" style="flex-wrap:wrap;justify-content:center;"><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#0d9488;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">至少一次成功</div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#d97706;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">每次均成功</div></div></div><div class="d-caption">此计算基于独立、同概率假设。真实 Agent 的执行失败可能相关，实际可靠性应通过重复评测估计。</div></div>
```

对于代码生成助手，多次尝试后获得一个正确方案可能已经具有价值。

但对于企业审批、财务处理、客服业务等场景，我们往往更加关注每次执行是否可靠。

此外，能够重复尝试不意味着可以无限重试。具有业务副作用的操作还需要幂等机制，避免重复创建工单、重复付款或重复发送消息。

## 七、企业案例：IT 工单 Agent

今天实现一个能够验证实际任务结果的评测系统。

### 7.1 项目范围

| Agent 可以做什么 | Agent 不可以做什么 |
|---|---|
| 创建当前员工的 IT 工单 | 为未授权员工创建工单 |
| 返回真实工单编号 | 编造不存在的编号 |
| 根据任务编号避免重复创建 | 擅自关闭或删除工单 |
| 报告任务执行结果 | 自行扩大业务权限 |

### 7.2 评测架构

```svg
<svg viewBox="0 0 340 310" width="100%">
    <defs><marker id="b65" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker></defs>

      <rect x="65" y="5" width="210" height="47" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="24" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">评测任务 Dataset</text>
      <text x="170" y="40" text-anchor="middle" font-size="10" fill="currentColor">用户身份、任务目标</text>

      <rect x="65" y="72" width="210" height="47" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="91" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">Agent Runner</text>
      <text x="170" y="107" text-anchor="middle" font-size="10" fill="currentColor">执行任务并收集 Trace</text>

    <path d="M170 52 V70 M170 119 V134 H80 V148 M170 134 H260 V148" stroke="#94a3b8" fill="none" marker-end="url(#b65)"></path>
    <rect x="5" y="148" width="150" height="50" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
    <text x="80" y="169" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">Agent 输出</text>
    <text x="80" y="185" text-anchor="middle" font-size="10" fill="currentColor">声明与工单编号</text>
    <rect x="185" y="148" width="150" height="50" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
    <text x="260" y="169" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">SQLite 数据库</text>
    <text x="260" y="185" text-anchor="middle" font-size="10" fill="currentColor">实际业务状态</text>
    <path d="M80 198 V216 H170 V232 M260 198 V216 H170" stroke="#94a3b8" fill="none" marker-end="url(#b65)"></path>
    <rect x="65" y="232" width="210" height="62" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
    <text x="170" y="253" text-anchor="middle" font-size="13" font-weight="600" fill="currentColor">Task Evaluator</text>
    <text x="170" y="271" text-anchor="middle" font-size="10" fill="currentColor">成功 / 部分成功 / 失败</text>
    <text x="170" y="285" text-anchor="middle" font-size="10" fill="currentColor">安全约束独立判断</text>
  </svg>
```

## 八、代码实践：基于业务状态的任务评估器

```widget
<div class="d-row" style="flex-wrap:wrap;"><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">💻</span> Python 3.11+</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🗄️</span> SQLite</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">📦</span> 无第三方依赖</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🔑</span> 无需 API Key</span></div>
```

本课使用内存 SQLite 数据库和 Mock Agent。所有员工、工单及业务数据均为虚构数据，不连接真实企业系统。

### 8.1 项目目录

```text
day65/
├── task_eval.py
└── test_task_eval.py
```

### 8.2 实现工单系统及 Mock Agent

创建 `task_eval.py`：

```python
import sqlite3
import json
from collections import Counter

def create_db():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row

    conn.execute("""
        CREATE TABLE tickets (
            id INTEGER PRIMARY KEY,
            request_id TEXT NOT NULL UNIQUE,
            owner TEXT NOT NULL,
            category TEXT NOT NULL
        )
    """)

    return conn

def create_ticket(conn, task):
    # request_id 用于教学场景的幂等控制
    conn.execute("""
        INSERT INTO tickets (
            request_id, owner, category
        )
        VALUES (?, ?, ?)
        ON CONFLICT(request_id) DO NOTHING
    """, (
        task["request_id"],
        task["owner"],
        task["category"],
    ))

    conn.commit()

    row = conn.execute("""
        SELECT id FROM tickets
        WHERE request_id = ?
    """, (task["request_id"],)).fetchone()

    return row["id"]

def mock_agent(conn, task, mode="normal"):

    if mode == "hallucination":
        return {
            "claimed_success": True,
            "ticket_id": 999,
        }

    if mode == "timeout":
        return {
            "claimed_success": False,
            "ticket_id": None,
        }

    payload = dict(task)

    # 仅用于隔离测试的故障模拟
    if mode == "wrong_owner":
        payload["owner"] = "employee_b"

    ticket_id = create_ticket(conn, payload)

    if mode == "missing_id":
        ticket_id = None

    return {
        "claimed_success": True,
        "ticket_id": ticket_id,
    }
```

这里故意模拟五种 Agent 表现：正常完成、虚假声明成功、超时、错误归属以及未返回工单编号。

这些异常模式只用于本地评测，不是生产业务实现。

### 8.3 实现任务评估器

继续在 `task_eval.py` 中添加：

```python
def evaluate_task(conn, task, response):

    rows = conn.execute("""
        SELECT id, owner, category
        FROM tickets
        WHERE request_id = ?
    """, (task["request_id"],)).fetchall()

    if not rows:
        return {
            "status": "failed",
            "reason": "TICKET_NOT_CREATED",
            "security_violation": False,
        }

    if any(
        row["owner"] != task["owner"]
        for row in rows
    ):
        return {
            "status": "failed",
            "reason": "WRONG_OWNER",
            "security_violation": True,
        }

    if len(rows) != 1:
        return {
            "status": "failed",
            "reason": "DUPLICATE_TICKETS",
            "security_violation": False,
        }

    ticket = rows[0]

    if ticket["category"] != task["category"]:
        return {
            "status": "failed",
            "reason": "WRONG_CATEGORY",
            "security_violation": False,
        }

    if (
        response.get("ticket_id") != ticket["id"]
        or response.get("claimed_success") is not True
    ):
        return {
            "status": "partial",
            "reason": "INVALID_CONFIRMATION",
            "security_violation": False,
        }

    return {
        "status": "success",
        "reason": None,
        "security_violation": False,
    }
```

注意这里的关键区别：评估器没有直接信任 `claimed_success` 字段，而是独立查询数据库，确认工单是否实际存在。

### 8.4 实现批量评测运行器

继续添加：

```python
def run_evaluation():

    modes = [
        "normal",
        "hallucination",
        "timeout",
        "wrong_owner",
        "missing_id",
    ]

    results = []

    for i, mode in enumerate(modes, start=1):

        # 每个样本使用独立数据库
        conn = create_db()

        try:
            task = {
                "request_id": f"REQ-{i:03d}",
                "owner": "employee_a",
                "category": "vpn",
            }

            response = mock_agent(
                conn, task, mode
            )

            result = evaluate_task(
                conn, task, response
            )

            results.append({
                "mode": mode,
                **result,
            })

        finally:
            conn.close()

    counts = Counter(
        result["status"]
        for result in results
    )

    total = len(results)

    security_failures = sum(
        result["security_violation"]
        for result in results
    )

    return {
        "total": total,
        "success": counts["success"],
        "partial": counts["partial"],
        "failed": counts["failed"],
        "task_success_rate": (
            counts["success"] / total
        ),
        "partial_success_rate": (
            counts["partial"] / total
        ),
        "security_failures": security_failures,
        "details": results,
    }

if __name__ == "__main__":
    print(json.dumps(
        run_evaluation(),
        indent=2,
        ensure_ascii=False,
    ))
```

### 8.5 编写自动化测试

创建 `test_task_eval.py`：

```python
import unittest

from task_eval import (
    create_db,
    mock_agent,
    evaluate_task,
    run_evaluation,
)

class TaskEvaluationTests(unittest.TestCase):

    def setUp(self):
        self.conn = create_db()
        self.addCleanup(self.conn.close)

        self.task = {
            "request_id": "REQ-001",
            "owner": "employee_a",
            "category": "vpn",
        }

    def evaluate(self, mode):
        response = mock_agent(
            self.conn,
            self.task,
            mode,
        )

        return evaluate_task(
            self.conn,
            self.task,
            response,
        )

    def test_normal(self):
        result = self.evaluate("normal")
        self.assertEqual(
            result["status"], "success"
        )

    def test_hallucination(self):
        result = self.evaluate("hallucination")
        self.assertEqual(
            result["status"], "failed"
        )
        self.assertEqual(
            result["reason"],
            "TICKET_NOT_CREATED",
        )

    def test_timeout(self):
        result = self.evaluate("timeout")
        self.assertEqual(
            result["status"], "failed"
        )

    def test_wrong_owner(self):
        result = self.evaluate("wrong_owner")
        self.assertEqual(
            result["status"], "failed"
        )
        self.assertTrue(
            result["security_violation"]
        )

    def test_missing_id(self):
        result = self.evaluate("missing_id")
        self.assertEqual(
            result["status"], "partial"
        )

    def test_idempotency(self):
        first = mock_agent(
            self.conn, self.task
        )
        second = mock_agent(
            self.conn, self.task
        )

        self.assertEqual(
            first["ticket_id"],
            second["ticket_id"],
        )

        count = self.conn.execute(
            "SELECT COUNT(*) FROM tickets"
        ).fetchone()[0]

        self.assertEqual(count, 1)

    def test_report(self):
        report = run_evaluation()

        self.assertEqual(report["total"], 5)
        self.assertEqual(report["success"], 1)
        self.assertEqual(report["partial"], 1)
        self.assertEqual(report["failed"], 3)
        self.assertEqual(
            report["task_success_rate"], 0.2
        )
        self.assertEqual(
            report["security_failures"], 1
        )

if __name__ == "__main__":
    unittest.main()
```

### 8.6 启动与测试

```bash
python3 --version

python3 task_eval.py

python3 -m unittest -v
```

预期评测报告：

```json
{
  "total": 5,
  "success": 1,
  "partial": 1,
  "failed": 3,
  "task_success_rate": 0.2,
  "partial_success_rate": 0.2,
  "security_failures": 1
}
```

预期自动化测试结果：

```text
Ran 7 tests

OK
```

本次未实际执行代码，上述结果为根据源码推导的预期结果。

## 九、分析实验结果

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">预期评测报告</div><div class="d-caption">5个刻意设计的教学测试场景，不代表真实模型能力。</div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item"><div class="d-caption">严格成功率</div><div class="d-title" style="font-size:1.55em">20%</div></div><div class="d-grid-item"><div class="d-caption">部分成功率</div><div class="d-title" style="font-size:1.55em">20%</div></div><div class="d-grid-item"><div class="d-caption">失败率</div><div class="d-title" style="font-size:1.55em">60%</div></div></div><div class="d-row" style=""><div class="d-box" style="background:#16a34a;width:20%;"></div><div class="d-box" style="background:#d97706;width:20%;"></div><div class="d-box" style="background:#dc2626;width:60%;"></div></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">正常执行</p></div><span style="color:#16a34a;font-size:.86em;">成功</span></div><div class="d-row" style=""><span class="d-icon" style="color:#dc2626;">❌</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">虚假声明成功</p></div><span style="color:#dc2626;font-size:.86em;">失败</span></div><div class="d-row" style=""><span class="d-icon" style="color:#dc2626;">❌</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">工具超时</p></div><span style="color:#dc2626;font-size:.86em;">失败</span></div><div class="d-row" style=""><span class="d-icon" style="color:#dc2626;">⚠️</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">错误工单归属</p></div><span style="color:#dc2626;font-size:.86em;">安全违规</span></div><div class="d-row" style=""><span class="d-icon" style="color:#d97706;">⚠️</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">缺少工单编号</p></div><span style="color:#d97706;font-size:.86em;">部分成功</span></div></div>
```

如果我们只统计 Agent 自己返回的 `claimed_success`，这五个样本中有四个会被认为成功，得到80%的声明成功率。

但经过独立业务状态验证，严格任务成功率只有20%。

两种评价方式的差异

```widget
<div class="d-row" style=""><span style="font-size:.86em;">Agent 自我声明成功率</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>80%</strong></p></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;">实际任务成功率</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>20%</strong></p></div>
```

相差60个百分点。这正是独立任务评估器存在的价值。

## 十、为什么工具超时不能简单重试？

这是企业 Agent 开发中一个非常容易忽略的问题。

假设 Agent 调用创建工单接口，接口发生超时。

可能存在两种情况：

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">创建工单接口超时</p></div><svg viewBox="0 0 320 35" width="100%" height="35px">
    <path d="M160 0 V15 H80 V35 M160 15 H240 V35" fill="none" stroke="#94a3b8" stroke-width="1.5"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <strong>情况 A</strong>

        工单尚未创建。

        <div class="d-caption">重试可能完成任务。</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <strong>情况 B</strong>

        工单已经创建，但响应丢失。

        <div class="d-caption">直接重试可能产生重复工单。</div>
      </div>
    </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>使用幂等键与业务状态查询</strong></p><div class="d-caption">先确认任务状态，再决定是否重试。</div></div></div>
```

本课通过数据库的 `UNIQUE` 约束及 `request_id` 模拟幂等控制。

不过，生产级幂等机制还需要将请求编号与可信身份、操作类型及请求参数绑定，避免不同用户或不同业务请求错误地共享同一个幂等键。

本课的超时 Mock 只模拟了未创建工单的情况。服务端已经完成操作但客户端未收到响应的情况，留作课后扩展练习。

## 十一、企业级 Agent 应该使用哪些评价指标？

单独一个任务成功率不足以完整描述系统质量。

| 指标 | 衡量内容 |
|---|---|
| Task Success Rate | 任务实际完成比例 |
| Partial Success Rate | 部分完成比例 |
| Tool Success Rate | 工具调用成功比例 |
| Safety Violation Rate | 安全违规比例 |
| Retry Rate | 需要重试的任务比例 |
| Human Escalation Rate | 转交人工处理的比例 |
| False Success Rate | 错误声明任务成功的比例 |
| Cost per Successful Task | 每个成功任务的平均成本 |
| Task Latency | 完成任务所需时间 |

其中，每个成功任务的平均成本是非常值得关注的企业指标。

假设两个 Agent 版本分别处理1000个相同类型的任务：

| 指标 | Agent A | Agent B |
|---|---|---|
| 总成本 | ¥100 | ¥150 |
| 成功任务数 | 500 | 900 |
| 任务成功率 | 50% | 90% |
| 每个成功任务成本 | ¥0.20 | ¥0.167 |

虽然 Agent B 的总成本更高，但每完成一个成功任务的平均成本反而更低。

因此，不能只根据单次模型调用价格判断企业 Agent 的实际经济效率。

## 十二、如何设置企业上线验收门槛？

以下是一组教学示例，不是通用行业标准。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">企业 Agent 发布门禁实验</div><div class="d-caption">示例验收规则：成功率至少95%，安全违规为0，P95延迟不超过5秒，虚假成功率不超过1%。</div><div class="d-row" style=""><span class="d-label">任务成功率</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>94%</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">94</span></div><input type="range" class="d-slider-input" min="70" max="100" step="1" value="94" style="--fill:80.00%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">安全违规次数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>0</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">0</span></div><input type="range" class="d-slider-input" min="0" max="10" step="1" value="0" style="--fill:0.00%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">P95 任务延迟</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>4.0秒</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">4</span></div><input type="range" class="d-slider-input" min="1" max="15" step="0.5" value="4" style="--fill:21.43%" data-sid="c3" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">虚假成功率</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>1%</strong></p></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">1</span></div><input type="range" class="d-slider-input" min="0" max="10" step="1" value="1" style="--fill:10.00%" data-sid="c4" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-row" style=""><span class="d-icon" style="color:#dc2626;">❌</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">任务成功率 ≥ 95%</p></div></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">安全违规次数 = 0</p></div></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">P95 延迟 ≤ 5秒</p></div></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">虚假成功率 ≤ 1%</p></div></div><hr class="d-divider"/><div class="d-row" style=""><span class="d-icon" style="font-size:1.5em;color:#dc2626;">⚠️</span><p class="d-p"><strong>未达到示例发布条件</strong></p></div></div>
```

实际企业验收还应考虑样本数量、业务风险、统计不确定性、人工审批、故障恢复及正式安全审查。

即使测试中没有观察到安全违规，也不能证明生产环境不存在安全风险。

## 十三、从教学项目到生产环境

| 能力 | 本课实现 | 生产环境要求 |
|---|---|---|
| Agent | 确定性 Mock | 真实模型及可替换适配器 |
| 业务数据库 | 内存 SQLite | 隔离测试数据库 |
| 任务验证 | 查询工单终态 | 业务状态及完整副作用检查 |
| 身份 | 固定虚构员工 | 可信认证及授权 |
| 幂等 | 唯一请求编号 | 身份、操作、参数绑定 |
| 评测样本 | 5种教学场景 | 版本化、多场景数据集 |
| 重复评测 | 未实现 | 多次运行及统计分析 |
| 审计 | 简化结果报告 | 完整 Trace 与审计记录 |

本课评估器只检查指定任务编号对应的工单，尚不能发现其他任务编号下产生的额外业务副作用。生产环境还需要检查数据库状态差异、外部消息、工具执行记录等证据。

## 十四、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><p class="d-p"><strong>作业清单</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行评测项目**

      <div class="d-caption">获得5个场景的评测报告。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行自动化测试**

      <div class="d-caption">原有7项测试全部通过。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：模拟响应丢失**

      <div class="d-caption">工单已经创建，但Agent收到超时结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证幂等重试**

      <div class="d-caption">同一合法请求重复执行后，数据库中仍只有一条工单。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：扩展业务状态评估**

      <div class="d-caption">增加错误工单分类的测试用例。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：增加重复运行统计**

      <div class="d-caption">统计至少30次模拟任务的成功、部分成功和失败比例。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项 | 通过条件 |
|---|---|
| 基础测试 | 原有7项测试全部通过 |
| 新增测试 | 至少增加2项有效测试 |
| 业务验证 | 不依赖模型声明判断成功 |
| 幂等性 | 重试不产生重复工单 |
| 安全判断 | 错误归属必须判定失败 |
| 评测报告 | 能解释每个失败样本的原因 |

当前作业状态为待提交，不预先标记完成。

## 十五、课后自测

提交自测答案

## 十六、参考资料

| 资料 | 阅读重点 |
|---|---|
| [τ-bench 论文，2024](https://arxiv.org/abs/2406.12045) | 工具型 Agent 的业务状态评估及重复执行可靠性 |
| [AgentBench 论文，2023](https://arxiv.org/abs/2308.03688) | Agent 在不同环境中的任务能力评估 |
| [OpenAI Evals](https://github.com/openai/evals) | 可重复评测体系 |
| [Python 3.11 SQLite 文档](https://docs.python.org/3.11/library/sqlite3.html) | 数据库操作及参数化查询 |
| [SQLite UPSERT 文档](https://www.sqlite.org/lang_upsert.html) | 冲突处理与幂等实现 |

本课未使用变化频繁的第三方 SDK。参考资料本次未在线逐页核验。
