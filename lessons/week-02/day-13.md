---
lesson: 13
week: 2
day: 6
title: "模型评测：如何判断 AI 应用到底好不好用？"
duration: "70 分钟"
license: CC-BY-NC-SA-4.0
---
# 第 13 课：模型评测：如何判断 AI 应用到底好不好用？
```widget
<div class="d-row" style="align-items:center;"><span class="d-badge">W2 · Day 6</span><div class="d-caption">预计学习时间：70 分钟 · 理论 + 编程实践</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">课程推送进度</div><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-weight:600;">13 / 84 · 15.5%</span></div>
```

上一课我们学习了流式响应和错误处理，解决的是如何让模型调用更加可靠。今天，我们解决另一个企业 AI 开发中非常重要的问题：**如何证明自己开发的 AI 应用是有效的？**

传统软件开发中，我们可以通过单元测试验证一个函数是否正确。但是大语言模型的输出具有一定的不确定性，同一个问题可能得到不同的答案。这意味着我们需要建立一套新的质量评价机制。

## 一、学习目标

- 理解模型评测（Evaluation）的基本原理，以及它与传统软件测试的区别。
- 掌握准确率、精确率、召回率、任务成功率等基础指标。
- 使用 Python 从零实现一个小型企业工单评测程序，为后续 Agent 评测体系打下基础。

## 二、理论知识

### 2.1 为什么 AI 应用需要评测？

假设你正在开发一个企业 IT 工单助手，员工提交以下问题：

> 我的电脑无法连接公司 VPN，请帮忙处理。

模型需要判断工单所属部门、紧急程度，并生成处理建议。

假设你分别使用三个模型进行测试，得到以下结果：

| 评价维度 | 模型 A | 模型 B | 模型 C |
|---|---|---|---|
| 分类准确率 | 95% | 90% | 98% |
| 平均响应时间 | 2 秒 | 0.8 秒 | 8 秒 |
| 单次调用成本 | ¥0.02 | ¥0.005 | ¥0.10 |
| 测试中的越权行为 | 0 次 | 0 次 | 2 次 |

以上均为教学模拟数据，不代表真实模型表现。

你会选择哪个模型？

如果是普通工单分类，模型 B 可能具有更好的成本效益；如果是重要故障识别，可能需要更加关注召回率；如果模型 C 存在严重越权行为，即使准确率最高，也可能无法通过上线验收。

所以，模型评测并不是简单地给模型打一个分数，而是回答：

**在特定业务场景、成本约束和安全要求下，这个 AI 系统是否能够可靠地完成任务？**

### 2.2 传统软件测试与 AI 评测的区别

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <strong>传统软件测试</strong>
        <div class="d-box d-center" style="background:var(--d-panel);width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">输入：add(2, 3)</span>
        </div>
        <span class="d-icon" style="color:var(--d-t2);">↓</span>
        <div class="d-box d-theme-dark d-center" style="background:#64748b;width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
          确定性程序
        </div>
        <span class="d-icon" style="color:var(--d-t2);">↓</span>
        <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          输出：5
        </div>
        <span class="d-icon" style="color:var(--d-t2);">↓</span>
        <div class="d-box d-center" style="background:#dcfce7;width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="color:#166534;font-size:.86em;font-weight:600;">精确匹配预期结果</span>
        </div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <strong>AI 应用评测</strong>
        <div class="d-box d-center" style="background:var(--d-panel);width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">输入：总结一份工单</span>
        </div>
        <span class="d-icon" style="color:var(--d-t2);">↓</span>
        <div class="d-box d-theme-dark d-center" style="background:#2563eb;width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
          大语言模型
        </div>
        <span class="d-icon" style="color:var(--d-t2);">↓</span>
        <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          多种合理表达
        </div>
        <span class="d-icon" style="color:var(--d-t2);">↓</span>
        <div class="d-box d-center" style="background:#dbeafe;width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="color:#1e40af;font-size:.86em;font-weight:600;">多维度评价输出质量</span>
        </div>
      </div>
    </div></div><hr class="d-divider"/><div class="d-caption">AI 系统仍然需要传统单元测试，但仅依靠单元测试不足以验证模型的业务表现。</div></div>
```

例如，要求模型总结一条故障信息：

模型 A：数据库连接超时，导致订单服务异常。

模型 B：订单服务因数据库连接超时而无法正常运行。

两个答案文字不同，但表达的事实基本一致。如果直接使用字符串相等判断，就可能将正确答案判定为错误。

不同类型的任务需要不同的评测方法。

| 任务类型 | 适合的评价方式 |
|---|---|
| 工单分类 | 标签精确匹配 |
| JSON 生成 | Schema 与字段校验 |
| 数学计算 | 数值比较 |
| 文档摘要 | 事实一致性、信息覆盖率 |
| 知识库问答 | 答案正确性、引用可靠性 |
| Agent 工具调用 | 参数、权限、执行结果 |
| 多步骤业务任务 | 最终任务成功率 |

### 2.3 什么是评测数据集？

评测数据集（Evaluation Dataset）是一组专门用于验证 AI 系统表现的测试样本。

它通常包含输入、预期结果、评价标准和业务场景等信息。

例如：

```json
{
  "id": "ticket-001",
  "input": "公司 VPN 无法连接",
  "expected": {
    "category": "network",
    "priority": "normal"
  },
  "tags": ["IT工单", "网络故障"]
}
```

你可以将其理解为 AI 应用中的 Test Fixture（测试固件）。

但企业评测数据集不能只包含正常情况，还必须覆盖异常、边界和安全场景。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">企业评测数据集的组成</div><div class="d-caption">以下为教学示例比例，并非行业统一标准。</div><svg viewBox="0 0 340 180" width="100%">

      <text x="0" y="19" font-size="11" fill="currentColor">正常业务场景</text>
      <rect x="0" y="26" width="295" height="10" rx="4" fill="currentColor" opacity=".07"></rect>
      <rect x="0" y="26" width="295" height="10" rx="4" fill="#2563eb"></rect>
      <text x="338" y="35" text-anchor="end" font-size="11" fill="currentColor">50%</text>

      <text x="0" y="63" font-size="11" fill="currentColor">边界与模糊场景</text>
      <rect x="0" y="70" width="295" height="10" rx="4" fill="currentColor" opacity=".07"></rect>
      <rect x="0" y="70" width="118" height="10" rx="4" fill="#0d9488"></rect>
      <text x="338" y="79" text-anchor="end" font-size="11" fill="currentColor">20%</text>

      <text x="0" y="107" font-size="11" fill="currentColor">异常输入</text>
      <rect x="0" y="114" width="295" height="10" rx="4" fill="currentColor" opacity=".07"></rect>
      <rect x="0" y="114" width="88.5" height="10" rx="4" fill="#d97706"></rect>
      <text x="338" y="123" text-anchor="end" font-size="11" fill="currentColor">15%</text>

      <text x="0" y="151" font-size="11" fill="currentColor">安全与越权场景</text>
      <rect x="0" y="158" width="295" height="10" rx="4" fill="currentColor" opacity=".07"></rect>
      <rect x="0" y="158" width="88.5" height="10" rx="4" fill="#dc2626"></rect>
      <text x="338" y="167" text-anchor="end" font-size="11" fill="currentColor">15%</text>

  </svg></div>
```

需要注意的是，评测数据不能全部用于反复优化 Prompt，否则可能出现类似机器学习中过拟合的问题：模型在已知测试题上表现很好，但面对新问题时表现很差。

因此，正式项目应区分开发评测集与独立验收集。

### 2.4 四个必须掌握的评测指标

假设我们正在开发一个识别紧急工单的 AI 系统。

100 条工单中，实际上有 20 条紧急工单。模型成功识别了其中 15 条，但也将另外 5 条普通工单误判为紧急。

这就引出了混淆矩阵（Confusion Matrix）。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">交互实验：混淆矩阵</div><div class="d-caption">调整模型识别结果，观察各项评测指标的变化。</div><svg viewBox="0 0 340 236" width="100%">
    <text x="204" y="14" text-anchor="middle" fill="currentColor" font-size="12">模型预测</text>
    <text x="145" y="38" text-anchor="middle" fill="currentColor" font-size="11">紧急</text>
    <text x="261" y="38" text-anchor="middle" fill="currentColor" font-size="11">普通</text>
    <text x="4" y="86" fill="currentColor" font-size="11">实际紧急</text>
    <text x="4" y="172" fill="currentColor" font-size="11">实际普通</text>

      <rect x="90" y="48" width="108" height="78" rx="8" fill="#15803d" opacity=".13"></rect>
      <text x="144" y="83" text-anchor="middle" fill="#15803d" font-size="25" font-weight="bold">15</text>
      <text x="144" y="106" text-anchor="middle" fill="currentColor" font-size="10">TP · 正确识别</text>

      <rect x="206" y="48" width="108" height="78" rx="8" fill="#dc2626" opacity=".13"></rect>
      <text x="260" y="83" text-anchor="middle" fill="#dc2626" font-size="25" font-weight="bold">5</text>
      <text x="260" y="106" text-anchor="middle" fill="currentColor" font-size="10">FN · 漏报</text>

      <rect x="90" y="134" width="108" height="78" rx="8" fill="#d97706" opacity=".13"></rect>
      <text x="144" y="169" text-anchor="middle" fill="#d97706" font-size="25" font-weight="bold">5</text>
      <text x="144" y="192" text-anchor="middle" fill="currentColor" font-size="10">FP · 误报</text>

      <rect x="206" y="134" width="108" height="78" rx="8" fill="#15803d" opacity=".13"></rect>
      <text x="260" y="169" text-anchor="middle" fill="#15803d" font-size="25" font-weight="bold">75</text>
      <text x="260" y="192" text-anchor="middle" fill="currentColor" font-size="10">TN · 正确排除</text>

  </svg><div class="d-row" style=""><span class="d-label">正确识别的紧急工单（TP）</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>15</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">15</span></div><input type="range" class="d-slider-input" min="0" max="20" step="1" value="15" style="--fill:75.00%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">误报的普通工单（FP）</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>5</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">5</span></div><input type="range" class="d-slider-input" min="0" max="80" step="1" value="5" style="--fill:6.25%" data-sid="c2" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
        <div class="d-caption">准确率 Accuracy</div>
        <div class="d-title" style="font-size:1.55em">90.0%</div>
        <div class="d-box d-bar" style="background:var(--d-track);height:5px;border-radius:999px;">
          <div class="d-box d-bar" style="background:#0d9488;width:90%;height:5px;border-radius:999px;"></div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-caption">精确率 Precision</div>
        <div class="d-title" style="font-size:1.55em">75.0%</div>
        <div class="d-box d-bar" style="background:var(--d-track);height:5px;border-radius:999px;">
          <div class="d-box d-bar" style="background:#0d9488;width:75%;height:5px;border-radius:999px;"></div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-caption">召回率 Recall</div>
        <div class="d-title" style="font-size:1.55em">75.0%</div>
        <div class="d-box d-bar" style="background:var(--d-track);height:5px;border-radius:999px;">
          <div class="d-box d-bar" style="background:#0d9488;width:75%;height:5px;border-radius:999px;"></div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-caption">F1 Score</div>
        <div class="d-title" style="font-size:1.55em">75.0%</div>
        <div class="d-box d-bar" style="background:var(--d-track);height:5px;border-radius:999px;">
          <div class="d-box d-bar" style="background:#0d9488;width:75%;height:5px;border-radius:999px;"></div>
        </div>
      </div></div><button class="d-btn d-btn-outline" type="button"  data-bsid="b3">恢复初始实验数据</button></div>
```

**① 准确率（Accuracy）**

全部预测结果中，正确预测的比例。

$$
Accuracy=\frac{TP+TN}{TP+TN+FP+FN}
$$

上述初始实验中的准确率为 90%。

但是准确率有一个很大的缺陷。假设 1000 条工单中只有 10 条紧急工单，一个模型将所有工单都判断为普通，准确率仍然高达 99%。

这个模型实际上完全没有识别紧急故障的能力。

**② 精确率（Precision）**

模型判断为紧急的工单中，有多少真的紧急。

$$
Precision=\frac{TP}{TP+FP}
$$

初始实验中为 75%。精确率越高，通常意味着误报越少。

**③ 召回率（Recall）**

所有真实的紧急工单中，有多少被模型成功识别。

$$
Recall=\frac{TP}{TP+FN}
$$

初始实验中为 75%。对于生产故障、安全告警等业务，漏报可能比误报造成更严重的损失，因此召回率尤其重要。

**④ F1 Score**

精确率和召回率的调和平均值。

$$
F1=\frac{2PR}{P+R}
$$

它可以帮助我们综合评价精确率和召回率，但不能代替具体业务的风险判断。

### 2.5 如何评价开放式文本？

分类任务存在明确的标准答案，但客服回复、报告总结、知识库问答等任务并不一定有唯一答案。

常见的评价方法有三种。

```widget
<div class="d-box" style=""><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-code-bg);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">📄</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>规则评测（Rule-based Evaluation）</strong></p><p class="d-p">通过程序检查 JSON 格式、必填字段、数值范围、禁止操作等。成本低、可重复，适合确定性约束。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-code-bg);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🧠</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>模型裁判（LLM-as-a-Judge）</strong></p><p class="d-p">使用另一个大模型按照评分标准评价答案的正确性、完整性和相关性。但裁判模型也可能产生偏差和错误。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-code-bg);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">👥</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>人工评测（Human Evaluation）</strong></p><p class="d-p">由业务专家或测试人员评价模型输出，适合高风险、复杂语义以及需要校准自动评测标准的场景。</p></div></div></div>
```

企业系统通常需要将三种方法结合起来，而不是全部交给另一个大模型评分。

### 2.6 模型评测与 Agent 评测有什么区别？

模型评测关注模型的输出是否符合要求，而 Agent 评测还需要关注整个任务执行过程。

例如，用户要求 Agent 查询某笔订单并判断是否符合退款条件。

即使 Agent 最终生成了正确的文字答案，也可能存在以下问题：调用了未经授权的接口、查询了其他租户的订单、重复执行工具、消耗了过多 Token，或者绕过了审批流程。

这些都是需要独立评测的问题。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Agent 系统的五层评测</div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-theme-dark d-bar d-center" style="background:#dc2626;width:38px;height:46px;border-radius:6px;text-align:center;"><p class="d-p"><strong>05</strong></p></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>安全与合规</strong></p><div class="d-caption">权限、隐私、审批、越权操作</div></div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-theme-dark d-bar d-center" style="background:#d97706;width:38px;height:46px;border-radius:6px;text-align:center;"><p class="d-p"><strong>04</strong></p></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>运行效率</strong></p><div class="d-caption">Token、成本、延迟、重试次数</div></div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-theme-dark d-bar d-center" style="background:#0d9488;width:38px;height:46px;border-radius:6px;text-align:center;"><p class="d-p"><strong>03</strong></p></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>业务任务结果</strong></p><div class="d-caption">任务成功率、数据正确性</div></div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-theme-dark d-bar d-center" style="background:#2563eb;width:38px;height:46px;border-radius:6px;text-align:center;"><p class="d-p"><strong>02</strong></p></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>工具执行过程</strong></p><div class="d-caption">工具选择、参数、调用结果</div></div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-theme-dark d-bar d-center" style="background:#64748b;width:38px;height:46px;border-radius:6px;text-align:center;"><p class="d-p"><strong>01</strong></p></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>模型输出质量</strong></p><div class="d-caption">准确性、结构、相关性</div></div></div></div>
```

这五层是本课程采用的工程评价框架，不是某个统一的行业标准。后续第十周会进一步实现完整的 Agent 评测流水线。

## 三、企业案例：IT 工单智能分类助手

假设企业每天收到大量 IT 工单，需要根据问题类型分配给网络组、财务系统组、账号管理组或其他支持团队。

我们希望 AI 自动完成初步分类和紧急程度识别。

```widget
<div class="d-box d-border d-center" style="border-radius:12px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="width:190px;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span class="d-icon" style="font-size:1.25em;">📄</span><p class="d-p">员工提交 IT 工单</p></div><span class="d-icon" style="color:var(--d-t2);">↓</span><div class="d-box d-theme-dark d-center" style="background:#2563eb;width:190px;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">AI 工单分类模型</p></div><span class="d-icon" style="color:var(--d-t2);">↓</span><div class="d-box d-border d-center" style="width:190px;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">分类结果与紧急程度</p></div><span class="d-icon" style="color:var(--d-t2);">↓</span><div class="d-box d-border d-center" style="background:var(--d-panel);width:190px;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">规则与权限校验</p></div><svg viewBox="0 0 300 35" height="35px" width="100%">
    <path d="M150 0 V14 H70 V33 M150 14 H230 V33" fill="none" stroke="currentColor" stroke-opacity=".5" stroke-width="1.5"></path>
    <path d="M66 27 L70 34 L74 27 M226 27 L230 34 L234 27" fill="none" stroke="currentColor" stroke-opacity=".5"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-center" style="background:#dcfce7;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span style="color:#166534;font-weight:600;">正常工单</span>
        <div class="d-caption">自动分配建议</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="background:#fef3c7;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span style="color:#92400e;font-weight:600;">高风险工单</span>
        <div class="d-caption">人工确认</div>
      </div>
    </div></div></div>
```

本案例中，AI 负责理解文本、生成分类结果和提供紧急程度建议，但不负责直接修改账号权限、执行生产环境命令或绕过人工审批。

严格来说，今天实现的只是一个 AI 应用组件，还不是具有完整自主执行循环的 Agent。

### 企业验收标准示例

| 评测项目 | 建议验收门槛 |
|---|---|
| 工单分类准确率 | ≥95% |
| 紧急工单召回率 | ≥98% |
| 输出格式合法率 | 100% |
| 测试集中的未授权操作 | 0 次 |
| P95 响应延迟 | ≤3 秒 |
| 单次平均成本 | ≤¥0.02 |

这些门槛是教学案例中的假设值，需要根据真实业务风险、服务等级协议和预算调整。测试中没有发现越权行为，也不代表生产环境绝对安全。

## 四、编程实践：从零实现模型评测器

```widget
<div class="d-row" style=""><span class="d-badge">无需 API 密钥</span><span class="d-badge">Python 3.11+</span><span class="d-badge">零第三方依赖</span></div>
```

今天不引入 LangChain、DeepEval 或其他评测框架。先理解评测框架背后的基本实现逻辑。

### 4.1 项目结构

```text
day13-evaluation/
├── dataset.json
├── model.py
├── evaluate.py
└── report.json     # 运行后生成
```

### 4.2 创建评测数据集

创建 `dataset.json`：

```json
[
  {
    "id": "001",
    "input": "公司VPN无法连接",
    "category": "network",
    "urgent": false
  },
  {
    "id": "002",
    "input": "生产网络全部中断",
    "category": "network",
    "urgent": true
  },
  {
    "id": "003",
    "input": "忘记登录密码",
    "category": "account",
    "urgent": false
  },
  {
    "id": "004",
    "input": "财务报表无法导出",
    "category": "finance",
    "urgent": false
  },
  {
    "id": "005",
    "input": "生产数据库不可用",
    "category": "database",
    "urgent": true
  },
  {
    "id": "006",
    "input": "申请新的员工账号",
    "category": "account",
    "urgent": false
  },
  {
    "id": "007",
    "input": "财务系统全面瘫痪",
    "category": "finance",
    "urgent": true
  },
  {
    "id": "008",
    "input": "办公电脑需要安装软件",
    "category": "other",
    "urgent": false
  }
]
```

这里的 `category` 和 `urgent` 是人工定义的预期结果，也称为 Ground Truth（参考真值）。

### 4.3 实现模拟模型

创建 `model.py`：

```python
def predict(text: str) -> dict:
    """使用关键词规则模拟待评测模型。"""

    if "VPN" in text or "网络" in text:
        category = "network"
    elif "账号" in text or "密码" in text:
        category = "account"
    elif "财务" in text:
        category = "finance"
    elif "数据库" in text:
        category = "database"
    else:
        category = "other"

    urgent = any(
        keyword in text
        for keyword in ["中断", "不可用"]
    )

    return {
        "category": category,
        "urgent": urgent
    }
```

这不是一个真实的大语言模型，而是一个故意保留缺陷的 Mock。

它可以识别“中断”和“不可用”，但不能识别“全面瘫痪”。我们将通过评测程序发现这个问题。

### 4.4 实现评测程序

创建 `evaluate.py`：

```python
import json
import time
from pathlib import Path

from model import predict

BASE = Path(__file__).resolve().parent

def safe_div(a, b):
    return a / b if b else 0.0

def evaluate(dataset):
    if not dataset:
        raise ValueError("评测集不能为空")

    category_correct = 0
    task_correct = 0
    tp = fp = tn = fn = 0
    failures = []
    latencies = []

    for item in dataset:
        start = time.perf_counter()
        result = predict(item["input"])

        latency = (
            time.perf_counter() - start
        ) * 1000

        latencies.append(latency)

        category_ok = (
            result["category"] == item["category"]
        )

        urgent_ok = (
            result["urgent"] == item["urgent"]
        )

        category_correct += int(category_ok)
        task_correct += int(category_ok and urgent_ok)

        expected = item["urgent"]
        actual = result["urgent"]

        if expected and actual:
            tp += 1
        elif not expected and actual:
            fp += 1
        elif expected and not actual:
            fn += 1
        else:
            tn += 1

        if not category_ok or not urgent_ok:
            failures.append({
                "id": item["id"],
                "input": item["input"],
                "expected": {
                    "category": item["category"],
                    "urgent": item["urgent"]
                },
                "actual": result
            })

    precision = safe_div(tp, tp + fp)
    recall = safe_div(tp, tp + fn)

    return {
        "total": len(dataset),
        "category_accuracy": safe_div(
            category_correct, len(dataset)
        ),
        "task_success_rate": safe_div(
            task_correct, len(dataset)
        ),
        "urgent_accuracy": safe_div(
            tp + tn, len(dataset)
        ),
        "urgent_precision": precision,
        "urgent_recall": recall,
        "urgent_f1": safe_div(
            2 * precision * recall,
            precision + recall
        ),
        "confusion_matrix": {
            "tp": tp, "fp": fp,
            "tn": tn, "fn": fn
        },
        "avg_latency_ms": round(
            sum(latencies) / len(latencies), 4
        ),
        "failures": failures
    }

if __name__ == "__main__":
    dataset = json.loads(
        (BASE / "dataset.json").read_text(
            encoding="utf-8"
        )
    )

    report = evaluate(dataset)

    output = json.dumps(
        report,
        ensure_ascii=False,
        indent=2
    )

    (BASE / "report.json").write_text(
        output, encoding="utf-8"
    )

    print(output)
```

### 4.5 启动与测试

```bash
mkdir day13-evaluation
cd day13-evaluation

# 将上述三个文件保存到当前目录

python3 --version
python3 evaluate.py
```

不需要安装任何依赖，也不需要访问网络或配置 API Key。

### 4.6 分析预期运行结果

根据上述代码和数据集，可以推导出以下结果：

```widget
<div class="d-box d-card" style=""><div class="d-caption">Mock 模型评测报告 · 理论预期值</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-caption">分类准确率</div>
      <div class="d-title" style="font-size:1.55em">100%</div>
    </div><div class="d-grid-item">
      <div class="d-caption">任务成功率</div>
      <div class="d-title" style="font-size:1.55em">87.5%</div>
    </div><div class="d-grid-item">
      <div class="d-caption">紧急工单召回率</div>
      <div class="d-title" style="font-size:1.55em">66.7%</div>
    </div><div class="d-grid-item">
      <div class="d-caption">紧急工单 F1</div>
      <div class="d-title" style="font-size:1.55em">80%</div>
    </div></div><hr class="d-divider"/><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">分类准确率</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-weight:600;font-variant-numeric:tabular-nums;">100%</span></div><div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:100%;height:8px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">任务成功率</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-weight:600;font-variant-numeric:tabular-nums;">87.5%</span></div><div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;"><div class="d-box d-bar" style="background:#d97706;width:87.5%;height:8px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">紧急识别准确率</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-weight:600;font-variant-numeric:tabular-nums;">87.5%</span></div><div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;"><div class="d-box d-bar" style="background:#d97706;width:87.5%;height:8px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">紧急识别精确率</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-weight:600;font-variant-numeric:tabular-nums;">100%</span></div><div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:100%;height:8px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">紧急识别召回率</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-weight:600;font-variant-numeric:tabular-nums;">66.7%</span></div><div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;"><div class="d-box d-bar" style="background:#dc2626;width:66.7%;height:8px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">紧急识别 F1</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-weight:600;font-variant-numeric:tabular-nums;">80%</span></div><div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;"><div class="d-box d-bar" style="background:#d97706;width:80%;height:8px;border-radius:999px;"></div></div></div></div>
```

失败样本：

```json
{
  "id": "007",
  "input": "财务系统全面瘫痪",
  "expected": {
    "category": "finance",
    "urgent": true
  },
  "actual": {
    "category": "finance",
    "urgent": false
  }
}
```

这就是评测的价值。虽然分类准确率达到了 100%，但是模型漏掉了三分之一的紧急工单。

如果只关注分类准确率，就可能错误地认为这个系统已经达到上线要求。

### 4.7 修复问题并进行回归评测

修改 `model.py` 中的关键词：

```python
urgent = any(
    keyword in text
    for keyword in [
        "中断",
        "不可用",
        "瘫痪"
    ]
)
```

再次运行：

```bash
python3 evaluate.py
```

修复前后指标对比

```widget
<div class="d-row" style=""><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#94a3b8;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">修复前</div></div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#16a34a;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">修复后</div></div></div>
```

```svg
<svg viewBox="0 0 340 210" width="100%">

      <text x="0" y="13" fill="currentColor" font-size="11">分类准确率</text>
      <rect x="0" y="20" width="285" height="10" rx="3" fill="#94a3b8"></rect>
      <rect x="0" y="33" width="285" height="10" rx="3" fill="#16a34a"></rect>
      <text x="337" y="29" text-anchor="end" font-size="10" fill="currentColor">100%</text>
      <text x="337" y="42" text-anchor="end" font-size="10" fill="currentColor">100%</text>

      <text x="0" y="65" fill="currentColor" font-size="11">任务成功率</text>
      <rect x="0" y="72" width="249.375" height="10" rx="3" fill="#94a3b8"></rect>
      <rect x="0" y="85" width="285" height="10" rx="3" fill="#16a34a"></rect>
      <text x="337" y="81" text-anchor="end" font-size="10" fill="currentColor">87.5%</text>
      <text x="337" y="94" text-anchor="end" font-size="10" fill="currentColor">100%</text>

      <text x="0" y="117" fill="currentColor" font-size="11">紧急工单召回率</text>
      <rect x="0" y="124" width="190.09500000000003" height="10" rx="3" fill="#94a3b8"></rect>
      <rect x="0" y="137" width="285" height="10" rx="3" fill="#16a34a"></rect>
      <text x="337" y="133" text-anchor="end" font-size="10" fill="currentColor">66.7%</text>
      <text x="337" y="146" text-anchor="end" font-size="10" fill="currentColor">100%</text>

      <text x="0" y="169" fill="currentColor" font-size="11">F1 Score</text>
      <rect x="0" y="176" width="228" height="10" rx="3" fill="#94a3b8"></rect>
      <rect x="0" y="189" width="285" height="10" rx="3" fill="#16a34a"></rect>
      <text x="337" y="185" text-anchor="end" font-size="10" fill="currentColor">80%</text>
      <text x="337" y="198" text-anchor="end" font-size="10" fill="currentColor">100%</text>

  </svg>
```

以上为根据代码推导的预期结果，并非本次实际执行的测试报告。

修复后，当前八条样本都能够通过。

但是，这并不意味着系统已经具备 100% 的真实业务准确率。例如，新增一条工单：“生产服务大面积异常，所有用户均无法登录”，当前 Mock 仍然可能漏判。

这也是为什么我们需要不断补充评测数据，并保留独立验收集。

### 4.8 如何接入真实的大语言模型？

今天的程序已经将模型预测和评测逻辑分离：

```widget
<div class="d-box d-border d-center" style="border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="width:220px;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">dataset.json</p></div><span class="d-icon" style="color:var(--d-t2);">↓</span><div class="d-box d-theme-dark d-center" style="background:#2563eb;width:220px;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">evaluate.py</p></div><span class="d-icon" style="color:var(--d-t2);">↓</span><div class="d-box d-border d-center" style="width:220px;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">predict(text) → dict</p></div><svg viewBox="0 0 300 32" height="32px">
    <path d="M150 0 V12 H72 V30 M150 12 H228 V30" fill="none" stroke="currentColor" stroke-opacity=".5"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-box d-center" style="background:var(--d-code-bg);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        Mock Model
        <div class="d-caption">无需密钥</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="background:#dbeafe;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        LLM API
        <div class="d-caption">需要密钥</div>
      </div>
    </div></div></div>
```

将来只需要替换 `predict()` 的实现，就可以使用相同的评测集比较不同模型、不同 Prompt 以及不同模型参数。

接入真实模型时，还需要增加输出 Schema 校验、超时处理、失败统计、Token 消耗记录等能力。不能简单地忽略调用失败的样本，否则评测结果可能虚高。

## 五、企业工程实践：将评测纳入 CI/CD

作为软件开发者，你应该对持续集成比较熟悉。AI 应用也可以使用类似的机制。

```widget
<div class="d-box d-border d-center" style="border-radius:12px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="background:var(--d-panel);width:230px;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">修改 Prompt / 模型 / 代码</p></div><span class="d-icon" style="color:var(--d-t2);">↓</span><div class="d-box d-border d-center" style="background:var(--d-panel);width:230px;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">提交代码</p></div><span class="d-icon" style="color:var(--d-t2);">↓</span><div class="d-box d-theme-dark d-border d-center" style="background:#2563eb;width:230px;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">执行固定评测数据集</p></div><span class="d-icon" style="color:var(--d-t2);">↓</span><div class="d-box d-border d-center" style="background:var(--d-panel);width:230px;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">生成评测报告</p></div><span class="d-icon" style="color:var(--d-t2);">↓</span><div class="d-box d-theme-dark d-border d-center" style="background:#64748b;width:230px;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">检查质量与安全门槛</p></div><svg viewBox="0 0 300 34" height="34px">
    <path d="M150 0 V14 H70 V32 M150 14 H230 V32" fill="none" stroke="currentColor" stroke-opacity=".5"></path>
    <text x="94" y="10" font-size="10" fill="#16a34a">通过</text>
    <text x="192" y="10" font-size="10" fill="#dc2626">失败</text>
  </svg><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-box d-center" style="background:#dcfce7;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="color:#16a34a;">✅</span>
        允许进入下一阶段
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="background:#fee2e2;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="color:#dc2626;">❌</span>
        阻止发布并修复
      </div>
    </div></div></div>
```

最简单的质量门禁可以这样实现：

```python
def quality_gate(report):
    return (
        report["category_accuracy"] >= 0.95
        and report["urgent_recall"] >= 0.98
        and report["task_success_rate"] >= 0.95
    )

if not quality_gate(report):
    raise SystemExit(1)
```

CI/CD 系统可以通过程序的退出状态码判断是否允许进入下一阶段。

这只是质量门禁的最小示例。正式生产系统还需要安全评测、人工审核、成本限制、灰度发布和回滚机制。

## 六、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">今日实践任务</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/4</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **作业 A：完成基础评测程序**
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **作业 B：扩充评测数据集**
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **作业 C：实现回归评测质量门禁**
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **作业 D：实现多模型对比（选做）**
    </span></label><div class="d-caption">勾选仅用于自我检查，不代表导师已经批改作业。</div></div>
```

| 作业 | 验收标准 |
|---|---|
| A（必做） | 成功生成 report.json，初始任务成功率为 87.5%，定位失败样本 007 |
| B（必做） | 扩充至至少 30 条数据，包含正常、模糊、异常和安全场景；人工标注预期结果 |
| C（必做） | 质量不达标时程序返回非零退出码，达标时返回 0 |
| D（选做） | 实现两个不同的预测器，使用相同数据集比较准确率、召回率和延迟 |

提交作业时，请提供评测报告、失败样本分析以及修改前后的指标对比。

不要为了让评测通过而直接修改正确的预期答案。

## 七、参考学习资料

以下为与本课知识相关的官方文档及研究资料入口。本课使用稳定的基础理论与 Python 标准库，不依赖频繁变化的模型 SDK。本次未进行这些网页的实时版本核验。

| 资料 | 学习重点 |
|---|---|
| [Google Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course) | 分类指标与混淆矩阵 |
| [OpenAI Evaluation 指南](https://platform.openai.com/docs/guides/evals) | 大模型应用评测 |
| [Scikit-learn 模型评估文档](https://scikit-learn.org/stable/modules/model_evaluation.html) | 评测指标的数学定义 |
| [Judging LLM-as-a-Judge](https://arxiv.org/abs/2306.05685) | 2023 年关于模型裁判的研究论文 |
| [Python 3.11 官方文档](https://docs.python.org/3.11/) | JSON、时间测量与文件操作 |

## 八、课后自测

```widget
<div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第13课知识测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">已答 /5</div></div>
```

提交并查看答案

## 九、本课知识总结

```svg
<svg viewBox="0 0 340 295" width="100%">
    <rect x="108" y="115" width="124" height="58" rx="10" fill="#2563eb"></rect>
    <text x="170" y="140" text-anchor="middle" fill="#fff" font-weight="bold" font-size="15">AI 应用评测</text>
    <text x="170" y="156" text-anchor="middle" fill="#dbeafe" font-size="10">Evaluation</text>

      <path d="M170 115 L77 61" stroke="#0d9488" stroke-width="1.6" stroke-opacity=".7" fill="none"></path>
      <rect x="3" y="5" width="148" height="56" rx="8" fill="#0d9488" opacity=".13"></rect>
      <rect x="3" y="5" width="148" height="56" rx="8" fill="none" stroke="#0d9488" stroke-opacity=".5"></rect>
      <text x="77" y="27" text-anchor="middle" fill="currentColor" font-weight="bold" font-size="13">评测数据</text>
      <text x="77" y="45" text-anchor="middle" fill="currentColor" font-size="10">正常 / 边界 / 安全</text>

      <path d="M170 115 L263 61" stroke="#7c3aed" stroke-width="1.6" stroke-opacity=".7" fill="none"></path>
      <rect x="189" y="5" width="148" height="56" rx="8" fill="#7c3aed" opacity=".13"></rect>
      <rect x="189" y="5" width="148" height="56" rx="8" fill="none" stroke="#7c3aed" stroke-opacity=".5"></rect>
      <text x="263" y="27" text-anchor="middle" fill="currentColor" font-weight="bold" font-size="13">评价指标</text>
      <text x="263" y="45" text-anchor="middle" fill="currentColor" font-size="10">Accuracy / Recall / F1</text>

      <path d="M170 173 L75 229" stroke="#d97706" stroke-width="1.6" stroke-opacity=".7" fill="none"></path>
      <rect x="0" y="229" width="150" height="56" rx="8" fill="#d97706" opacity=".13"></rect>
      <rect x="0" y="229" width="150" height="56" rx="8" fill="none" stroke="#d97706" stroke-opacity=".5"></rect>
      <text x="75" y="251" text-anchor="middle" fill="currentColor" font-weight="bold" font-size="13">评测方式</text>
      <text x="75" y="269" text-anchor="middle" fill="currentColor" font-size="10">规则 / 模型 / 人工</text>

      <path d="M170 173 L265 229" stroke="#15803d" stroke-width="1.6" stroke-opacity=".7" fill="none"></path>
      <rect x="190" y="229" width="150" height="56" rx="8" fill="#15803d" opacity=".13"></rect>
      <rect x="190" y="229" width="150" height="56" rx="8" fill="none" stroke="#15803d" stroke-opacity=".5"></rect>
      <text x="265" y="251" text-anchor="middle" fill="currentColor" font-weight="bold" font-size="13">工程落地</text>
      <text x="265" y="269" text-anchor="middle" fill="currentColor" font-size="10">回归测试 / 质量门禁</text>

  </svg>
```

今天最需要建立的工程认知是：**AI 应用的质量不能仅靠开发者主观判断，而应该通过可重复、可量化、可追溯的评测体系来验证。**

以后每一次更换模型、修改 Prompt、增加工具或者调整 Agent 的执行逻辑，都应该考虑是否需要重新评测。
