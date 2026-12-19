---
lesson: 16
week: 3
day: 2
title: "工作流与 Agent 的本质区别"
duration: "70分钟"
license: CC-BY-NC-SA-4.0
---
# 第 16 课：工作流与 Agent 的本质区别
```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">W3 · Day2｜Agent 核心原理｜预计学习时间：70分钟</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>16 / 84</strong></p></div>
```
上一课，我们认识了 Agent 的核心组成：目标、观察、决策、行动、状态和终止条件。

今天要解决一个在企业 AI 系统架构设计中非常重要的问题：

**既然传统工作流也能调用大模型、使用工具、处理条件分支，为什么还需要 Agent？**

如果不能理解两者的本质区别，就很容易在实际开发中过度设计，把原本简单、可靠的业务系统变成昂贵且难以维护的 AI 系统。

## 一、学习目标

- 理解 Workflow 与 Agent 在执行路径、决策权和控制机制上的区别。
- 掌握固定工作流、AI 工作流、自主 Agent 和混合架构的适用场景。
- 使用 Python 实现同一企业需求的 Workflow 版本与 Agent 模拟版本，并比较运行结果。

| 学习环节 | 时间 |
|---|---|
| 核心理论 | 25分钟 |
| 企业架构案例 | 15分钟 |
| 编程实践 | 20分钟 |
| 作业与自测 | 10分钟 |

## 二、从传统软件工作流说起

### 2.1 什么是 Workflow？

Workflow，即工作流，是将一个业务任务拆分为多个步骤，并按照预先定义的规则组织执行的机制。

假设我们要开发一个企业报销审批系统。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 345" width="100%">
    <defs><marker id="w16" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker></defs>

      <rect x="85" y="5" width="170" height="34" rx="7" fill="#2563eb"></rect>
      <text x="170" y="26" text-anchor="middle" fill="white" font-size="12">员工提交报销申请</text>
      <path d="M170 39 V54" stroke="#94a3b8" marker-end="url(#w16)"></path>

      <rect x="85" y="55" width="170" height="34" rx="7" fill="#2563eb"></rect>
      <text x="170" y="76" text-anchor="middle" fill="white" font-size="12">检查发票与申请材料</text>
      <path d="M170 89 V104" stroke="#94a3b8" marker-end="url(#w16)"></path>

    <path d="M170 105 L250 140 L170 175 L90 140Z" fill="#d97706" fill-opacity=".13" stroke="#d97706"></path>
    <text x="170" y="136" text-anchor="middle" font-size="12" fill="currentColor">金额是否超过</text>
    <text x="170" y="152" text-anchor="middle" font-size="12" fill="currentColor">5000 元？</text>
    <path d="M90 140 H73 V196 M250 140 H267 V196" stroke="#94a3b8" fill="none" marker-end="url(#w16)"></path>
    <text x="57" y="163" fill="currentColor" font-size="11">否</text>
    <text x="278" y="163" fill="currentColor" font-size="11">是</text>
    <rect x="6" y="197" width="134" height="35" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
    <rect x="200" y="197" width="134" height="35" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
    <text x="73" y="219" text-anchor="middle" fill="currentColor" font-size="12">部门经理审批</text>
    <text x="267" y="219" text-anchor="middle" fill="currentColor" font-size="12">高级主管审批</text>
    <path d="M73 232 V249 H267 V232 M170 249 V264" stroke="#94a3b8" fill="none" marker-end="url(#w16)"></path>
    <rect x="85" y="265" width="170" height="32" rx="6" fill="#0d9488"></rect>
    <text x="170" y="285" text-anchor="middle" fill="white" font-size="12">财务复核</text>
    <path d="M170 297 V310" stroke="#94a3b8" marker-end="url(#w16)"></path>
    <rect x="85" y="311" width="170" height="30" rx="6" fill="#64748b"></rect>
    <text x="170" y="330" text-anchor="middle" fill="white" font-size="12">结束并记录结果</text>
  </svg><div class="d-caption">传统报销工作流：审批通过的主路径示意。实际系统还需处理拒绝、退回及异常分支。</div></div>
```

这个系统虽然存在条件判断，不同金额也会走不同路径，但所有可能的执行路径，主要由开发人员事先定义。

程序只是按照规则选择其中一条路径。

因此，工作流并不意味着只能顺序执行。它同样可以支持条件分支、循环、并行任务、异常重试、人工审批和动态参数。

### 2.2 加入大模型之后，还是工作流吗？

答案是：可以仍然是工作流。

例如，我们对报销系统进行 AI 改造，让大模型帮助识别发票内容、判断报销类别和生成审批摘要。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 220" width="100%">

      <rect x="12" y="4" width="215" height="32" rx="6" fill="#64748b"></rect>
      <text x="119" y="24" text-anchor="middle" fill="white" font-size="12">上传发票</text>
      <text x="239" y="24" fill="currentColor" font-size="11">普通程序</text>
      <path d="M119 36 V48" stroke="#94a3b8" stroke-width="1.5"></path>

      <rect x="12" y="48" width="215" height="32" rx="6" fill="#7c3aed"></rect>
      <text x="119" y="68" text-anchor="middle" fill="white" font-size="12">提取发票信息</text>
      <text x="239" y="68" fill="currentColor" font-size="11">LLM</text>
      <path d="M119 80 V92" stroke="#94a3b8" stroke-width="1.5"></path>

      <rect x="12" y="92" width="215" height="32" rx="6" fill="#7c3aed"></rect>
      <text x="119" y="112" text-anchor="middle" fill="white" font-size="12">判断报销类别</text>
      <text x="239" y="112" fill="currentColor" font-size="11">LLM</text>
      <path d="M119 124 V136" stroke="#94a3b8" stroke-width="1.5"></path>

      <rect x="12" y="136" width="215" height="32" rx="6" fill="#2563eb"></rect>
      <text x="119" y="156" text-anchor="middle" fill="white" font-size="12">执行金额与权限校验</text>
      <text x="239" y="156" fill="currentColor" font-size="11">业务规则</text>
      <path d="M119 168 V180" stroke="#94a3b8" stroke-width="1.5"></path>

      <rect x="12" y="180" width="215" height="32" rx="6" fill="#0d9488"></rect>
      <text x="119" y="200" text-anchor="middle" fill="white" font-size="12">进入人工审批</text>
      <text x="239" y="200" fill="currentColor" font-size="11">审批系统</text>

  </svg><div class="d-caption">AI Workflow：紫色节点使用大模型，但整体执行顺序仍由程序控制。</div></div>
```

大模型在这里负责处理传统程序不擅长的非结构化信息，而工作流仍然负责组织任务。

**是否使用 LLM，并不是判断一个系统属于 Workflow 还是 Agent 的标准。**

## 三、Workflow 与 Agent 的核心区别

### 3.1 谁拥有下一步行动的决策权？

这是本节课最重要的知识点。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <strong>Workflow</strong>
        <svg viewBox="0 0 160 250" width="100%">
          <rect x="8" y="5" width="144" height="42" rx="7" fill="#2563eb"></rect>
          <text x="80" y="22" text-anchor="middle" fill="white" font-size="12">开发人员</text>
          <text x="80" y="36" text-anchor="middle" fill="white" font-size="10">预定义流程</text>
          <path d="M80 47 V65" stroke="#94a3b8"></path>

            <rect x="24" y="65" width="112" height="32" rx="6" fill="#2563eb" fill-opacity=".1" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="80" y="85" text-anchor="middle" fill="currentColor" font-size="12">步骤 A</text>
            <path d="M80 97 V111" stroke="#94a3b8"></path>

            <rect x="24" y="111" width="112" height="32" rx="6" fill="#2563eb" fill-opacity=".1" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="80" y="131" text-anchor="middle" fill="currentColor" font-size="12">步骤 B</text>
            <path d="M80 143 V157" stroke="#94a3b8"></path>

            <rect x="24" y="157" width="112" height="32" rx="6" fill="#2563eb" fill-opacity=".1" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="80" y="177" text-anchor="middle" fill="currentColor" font-size="12">步骤 C</text>
            <path d="M80 189 V203" stroke="#94a3b8"></path>

            <rect x="24" y="203" width="112" height="32" rx="6" fill="#2563eb" fill-opacity=".1" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="80" y="223" text-anchor="middle" fill="currentColor" font-size="12">结束</text>

        </svg>
        <div class="d-caption">程序决定下一步执行什么。</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <strong>Agent</strong>
        <svg viewBox="0 0 160 250" width="100%">
          <rect x="8" y="5" width="144" height="42" rx="7" fill="#64748b"></rect>
          <text x="80" y="22" text-anchor="middle" fill="white" font-size="12">用户目标</text>
          <text x="80" y="36" text-anchor="middle" fill="white" font-size="10">权限与约束</text>
          <path d="M80 47 V65" stroke="#94a3b8"></path>
          <rect x="15" y="65" width="130" height="36" rx="6" fill="#7c3aed"></rect>
          <text x="80" y="87" text-anchor="middle" fill="white" font-size="12">模型动态决策</text>
          <path d="M80 101 V117 H27 V130 M80 117 V130 M80 117 H133 V130" stroke="#94a3b8" fill="none"></path>

            <rect x="4" y="130" width="46" height="32" rx="5" fill="#0d9488" fill-opacity=".13" stroke="#0d9488"></rect>
            <text x="27" y="150" text-anchor="middle" fill="currentColor" font-size="10">工具A</text>
            <path d="M27 162 V178 H80" stroke="#94a3b8" fill="none"></path>

            <rect x="57" y="130" width="46" height="32" rx="5" fill="#0d9488" fill-opacity=".13" stroke="#0d9488"></rect>
            <text x="80" y="150" text-anchor="middle" fill="currentColor" font-size="10">工具B</text>
            <path d="M80 162 V178 H80" stroke="#94a3b8" fill="none"></path>

            <rect x="110" y="130" width="46" height="32" rx="5" fill="#0d9488" fill-opacity=".13" stroke="#0d9488"></rect>
            <text x="133" y="150" text-anchor="middle" fill="currentColor" font-size="10">工具C</text>
            <path d="M133 162 V178 H80" stroke="#94a3b8" fill="none"></path>

          <rect x="25" y="178" width="110" height="32" rx="6" fill="#64748b" fill-opacity=".13"></rect>
          <text x="80" y="198" text-anchor="middle" fill="currentColor" font-size="12">观察反馈</text>
          <path d="M135 194 H155 V83 H145" stroke="#7c3aed" stroke-width="1.5" fill="none"></path>
          <path d="M80 210 V224" stroke="#94a3b8"></path>
          <text x="80" y="240" text-anchor="middle" fill="currentColor" font-size="11">满足终止条件后结束</text>
        </svg>
        <div class="d-caption">模型参与决定下一步执行什么。</div>
      </div>
    </div></div><hr class="d-divider"/><div class="d-caption">两者均由宿主程序执行工具并实施安全控制。区别主要在于执行路径的决策权如何分配。</div></div>
```

从代码角度看，传统工作流通常是这样的：

```python
result_a = step_a()

if result_a["success"]:
    result_b = step_b(result_a)
else:
    result_b = handle_error(result_a)

return step_c(result_b)
```

而典型 LLM Agent 更接近：

```python
while not should_stop(state):
    action = model.decide(
        goal,
        state,
        available_tools
    )

    validate(action)

    result = execute(action)

    update_state(state, result)
```

在第一段代码中，开发人员明确编写了下一步的选择规则。

在第二段代码中，开发人员定义的是工具、运行机制、权限和终止条件，模型则在允许的范围内参与选择行动。

### 3.2 四种系统的自主程度

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>L0 · 传统工作流</strong></p></div><div class="d-caption">程序控制流程，不依赖模型。</div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:999px;"><div class="d-box d-bar" style="background:#64748b;width:15%;height:9px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>L1 · AI 工作流</strong></p></div><div class="d-caption">模型处理局部任务，程序控制执行路径。</div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:999px;"><div class="d-box d-bar" style="background:#2563eb;width:40%;height:9px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>L2 · 受控 Agent</strong></p></div><div class="d-caption">模型动态选择工具，程序严格限制权限和预算。</div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:999px;"><div class="d-box d-bar" style="background:#0d9488;width:70%;height:9px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>L3 · 高自主性 Agent</strong></p></div><div class="d-caption">模型可在更大的任务范围内规划、调整和执行。</div><div class="d-box d-bar" style="background:var(--d-track);height:9px;border-radius:999px;"><div class="d-box d-bar" style="background:#7c3aed;width:95%;height:9px;border-radius:999px;"></div></div></div><div class="d-caption">本课程自定义的教学分级，用于说明自主程度，不是行业标准或量化测评结果。</div></div>
```

需要特别注意：自主程度越高，不代表系统越先进，也不代表商业价值越大。

在金融、财务、生产运维等场景中，受控 Agent 或混合工作流往往比高自主性 Agent 更适合落地。

### 3.3 全面对比

| 对比维度 | Workflow | LLM Agent |
|---|---|---|
| 执行路径 | 主要预定义 | 可在运行时动态决定 |
| 决策主体 | 程序规则 | 模型与程序共同决策 |
| LLM 是否必需 | 否 | 本课程讨论的类型需要 |
| 工具调用 | 预定义或规则选择 | 模型可参与选择 |
| 结果可预测性 | 通常较高 | 相对较低 |
| 测试难度 | 相对较低 | 相对较高 |
| 调用成本 | 通常较容易控制 | 可能随执行轮数增加 |
| 未知任务适应性 | 取决于预定义规则 | 通常更灵活 |
| 权限控制 | 必须 | 必须 |
| 适用场景 | 标准化业务 | 开放式调查与复杂任务 |

两者并不是互相排斥的技术。一个 Agent 可以调用工作流，一个工作流也可以包含 Agent 节点。

## 四、企业案例：客户退款调查系统

假设一家电商公司每天收到大量客户退款申请。

客户可能提出各种问题：商品未收到、重复扣款、物流损坏、商品与描述不符、优惠券没有生效等。

我们需要设计一个 AI 系统帮助客服调查问题。

### 4.1 方案 A：固定工作流

无论客户投诉什么问题，系统都依次执行以下操作：

```svg
<svg viewBox="0 0 340 245" width="100%">

      <rect x="65" y="4" width="210" height="29" rx="5" fill="#2563eb" fill-opacity="0.12" stroke="#2563eb" stroke-opacity=".6"></rect>
      <text x="170" y="23" text-anchor="middle" font-size="12" fill="currentColor">读取客户投诉</text>
      <path d="M170 33 V44" stroke="#94a3b8"></path>

      <rect x="65" y="44" width="210" height="29" rx="5" fill="#2563eb" fill-opacity="0.12" stroke="#2563eb" stroke-opacity=".6"></rect>
      <text x="170" y="63" text-anchor="middle" font-size="12" fill="currentColor">查询订单信息</text>
      <path d="M170 73 V84" stroke="#94a3b8"></path>

      <rect x="65" y="84" width="210" height="29" rx="5" fill="#2563eb" fill-opacity="0.12" stroke="#2563eb" stroke-opacity=".6"></rect>
      <text x="170" y="103" text-anchor="middle" font-size="12" fill="currentColor">查询支付记录</text>
      <path d="M170 113 V124" stroke="#94a3b8"></path>

      <rect x="65" y="124" width="210" height="29" rx="5" fill="#2563eb" fill-opacity="0.12" stroke="#2563eb" stroke-opacity=".6"></rect>
      <text x="170" y="143" text-anchor="middle" font-size="12" fill="currentColor">查询物流信息</text>
      <path d="M170 153 V164" stroke="#94a3b8"></path>

      <rect x="65" y="164" width="210" height="29" rx="5" fill="#2563eb" fill-opacity="0.12" stroke="#2563eb" stroke-opacity=".6"></rect>
      <text x="170" y="183" text-anchor="middle" font-size="12" fill="currentColor">查询售后记录</text>
      <path d="M170 193 V204" stroke="#94a3b8"></path>

      <rect x="65" y="204" width="210" height="29" rx="5" fill="#0d9488" fill-opacity="1" stroke="#0d9488" stroke-opacity=".6"></rect>
      <text x="170" y="223" text-anchor="middle" font-size="12" fill="white">生成调查报告</text>

  </svg>
```

这种方式的优点是执行路径清晰、容易测试，而且能够收集比较完整的资料。

缺点是可能执行大量不必要的查询。

例如客户只是投诉重复扣款，那么物流记录可能没有任何调查价值。

当然，我们也可以给工作流增加分类器和条件分支，减少无效查询。这是一个合理的优化方案，并不一定需要 Agent。

### 4.2 方案 B：动态调查 Agent

Agent 接收投诉后，根据投诉内容和已有证据决定下一步应该查询什么。

Workflow 与 Agent 执行路径对比实验
教学模拟：固定流程与预设动态策略，不调用真实模型或企业系统。

运行两个方案

这个实验说明了动态行动选择的价值，但不能据此认定 Agent 一定更便宜。因为真实 Agent 通常还需要额外调用模型进行决策。

## 五、为什么企业更适合混合架构？

如果由 Agent 完全控制退款业务，可能会出现严重的问题。

例如模型认为客户应该退款，于是直接调用退款接口。但实际上，公司可能有退款额度、身份验证、财务审批和反欺诈等要求。

这些规则不能仅依靠 Prompt 来保证。

因此，更合理的架构是：

**Workflow 管控业务流程，Agent 处理不确定性，确定性程序执行权限和业务规则。**

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 395" width="100%">
    <rect x="4" y="4" width="332" height="387" rx="12" fill="#2563eb" fill-opacity=".025" stroke="#2563eb" stroke-dasharray="5 4"></rect>
    <text x="17" y="24" fill="#2563eb" font-size="12" font-weight="bold">企业业务 Workflow</text>
    <rect x="85" y="35" width="170" height="30" rx="5" fill="#64748b"></rect>
    <text x="170" y="54" text-anchor="middle" fill="white" font-size="12">接收退款申请</text>
    <path d="M170 65 V78" stroke="#94a3b8"></path>
    <rect x="85" y="78" width="170" height="30" rx="5" fill="#2563eb"></rect>
    <text x="170" y="97" text-anchor="middle" fill="white" font-size="12">身份及权限校验</text>
    <path d="M170 108 V121" stroke="#94a3b8"></path>
    <rect x="17" y="121" width="306" height="126" rx="9" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
    <text x="170" y="141" text-anchor="middle" fill="#7c3aed" font-size="13" font-weight="bold">只读调查 Agent</text>
    <rect x="100" y="151" width="140" height="30" rx="5" fill="#7c3aed"></rect>
    <text x="170" y="170" text-anchor="middle" fill="white" font-size="12">动态选择调查工具</text>
    <path d="M170 181 V193 H65 V202 M170 193 V202 M170 193 H275 V202" stroke="#94a3b8" fill="none"></path>

      <rect x="22" y="202" width="86" height="30" rx="5" fill="#0d9488" fill-opacity=".13" stroke="#0d9488"></rect>
      <text x="65" y="221" text-anchor="middle" fill="currentColor" font-size="11">订单 API</text>

      <rect x="127" y="202" width="86" height="30" rx="5" fill="#0d9488" fill-opacity=".13" stroke="#0d9488"></rect>
      <text x="170" y="221" text-anchor="middle" fill="currentColor" font-size="11">支付 API</text>

      <rect x="232" y="202" width="86" height="30" rx="5" fill="#0d9488" fill-opacity=".13" stroke="#0d9488"></rect>
      <text x="275" y="221" text-anchor="middle" fill="currentColor" font-size="11">物流 API</text>

    <path d="M170 247 V260" stroke="#94a3b8"></path>
    <rect x="85" y="260" width="170" height="30" rx="5" fill="#2563eb"></rect>
    <text x="170" y="279" text-anchor="middle" fill="white" font-size="12">确定性业务规则校验</text>
    <path d="M170 290 V303" stroke="#94a3b8"></path>
    <rect x="85" y="303" width="170" height="30" rx="5" fill="#d97706"></rect>
    <text x="170" y="322" text-anchor="middle" fill="white" font-size="12">人工审批</text>
    <path d="M170 333 V346" stroke="#94a3b8"></path>
    <rect x="85" y="346" width="170" height="30" rx="5" fill="#0d9488"></rect>
    <text x="170" y="365" text-anchor="middle" fill="white" font-size="12">业务系统执行退款</text>
  </svg><div class="d-caption">混合架构的审批通过路径。拒绝、证据不足、权限失败等情况应进入相应的终止或人工处理分支。</div></div>
```

在这个架构中，Agent 可以决定调查哪些信息，但不能决定是否绕过审批。

| 能力 | 责任组件 |
|---|---|
| 理解客户投诉 | LLM |
| 选择调查方向 | Agent |
| 查询订单和物流 | 受控工具层 |
| 判断退款额度 | 业务规则引擎 |
| 验证员工权限 | 权限系统 |
| 批准退款 | 授权审批人员 |
| 执行退款 | 业务服务 |
| 记录操作证据 | 审计系统 |

这种职责划分，是后续企业 Agent 架构设计的重要基础。

## 六、Agent 一定比 Workflow 更贵吗？

不一定。需要分别计算模型调用成本和工具执行成本。

假设：

- 固定工作流需要查询四个工具。
- Agent 只需要查询两个工具。
- Agent 额外进行三次模型决策。
- 两种方案共用一次最终报告生成，其成本暂不计入比较。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">企业 Agent 成本对比计算器</div><div class="d-caption">以下均为可调整的假设成本，不是任何真实模型或服务的报价。</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <span class="d-label">单次工具成本（元）</span>
      <input class="d-field d-input" type="number" data-sid="c1" value="0.02" placeholder=""/>
    </div><div class="d-grid-item">
      <span class="d-label">单次模型决策成本（元）</span>
      <input class="d-field d-input" type="number" data-sid="c2" value="0.03" placeholder=""/>
    </div></div><div class="d-row" style=""><span class="d-label">每月任务量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>10,000 次</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">10000</span></div><input type="range" class="d-slider-input" min="1000" max="100000" step="1000" value="10000" style="--fill:9.09%" data-sid="c3" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">Workflow 月成本</div>
      <div class="d-title" style="font-size:1.55em">¥800</div>
      <div class="d-caption">单任务 ¥0.080</div>
    </div><div class="d-grid-item">
      <div class="d-caption">Agent 月成本</div>
      <div class="d-title" style="font-size:1.55em">¥1,300</div>
      <div class="d-caption">单任务 ¥0.130</div>
    </div></div><div class="d-box" style=""><div class="d-caption">Workflow</div><div class="d-box d-bar" style="background:var(--d-track);height:15px;border-radius:4px;"><div class="d-box d-bar" style="background:#2563eb;width:61.53846153846154%;height:15px;border-radius:4px;"></div></div></div><div class="d-box" style=""><div class="d-caption">Agent</div><div class="d-box d-bar" style="background:var(--d-track);height:15px;border-radius:4px;"><div class="d-box d-bar" style="background:#0d9488;width:100%;height:15px;border-radius:4px;"></div></div></div><span style="font-size:.86em;">当前假设下，Agent 每月多支出 ¥500.00。</span></div>
```

这个模型没有考虑任务成功率、重试、延迟、人工审核成本等因素。

企业选型时，更值得关注的指标是：

$$
\text{每个成功任务成本}=
\frac{\text{全部任务执行成本}}{\text{成功完成任务数}}
$$

如果 Agent 的单次成本高一些，但能够显著提高复杂任务的成功率、减少人工处理时间，它仍然可能更有商业价值。

## 七、编程实践：实现两个版本的退款调查系统

```widget
<div class="d-row" style=""><div class="d-caption">Python 3.11+ · 无第三方依赖 · 无需 API Key</div></div>
```

本课重点是架构对比，因此暂时使用 Mock 决策模块，不引入真实模型 SDK。

### 7.1 创建项目

```bash
mkdir day16-workflow-agent
cd day16-workflow-agent
touch main.py
touch test_main.py
```

项目结构：

```text
day16-workflow-agent/
├── main.py
└── test_main.py
```

### 7.2 定义企业工具

将下面的代码写入 `main.py`。

```python
def query_order():
    return {
        "order_id": "ORD-1001",
        "amount": 199
    }

def query_payment():
    return {
        "successful_payments": 2
    }

def query_shipping():
    return {
        "status": "delayed"
    }

def query_after_sales():
    return {
        "refund_requested": True
    }

TOOLS = {
    "order": query_order,
    "payment": query_payment,
    "shipping": query_shipping,
    "after_sales": query_after_sales
}
```

这里的工具都是模拟数据，没有连接任何真实业务系统。

### 7.3 定义统一执行层

```python
def execute_tool(name, state):
    if name not in TOOLS:
        raise PermissionError(
            f"Tool not allowed: {name}"
        )

    if name in state["observations"]:
        raise ValueError(
            f"Repeated tool: {name}"
        )

    result = TOOLS[name]()

    state["observations"][name] = result
    state["trace"].append(name)
```

这个执行层由 Workflow 和 Agent 共用。

它具备两个基本约束：拒绝未注册的工具，拒绝重复执行已完成的工具。

注意，这里的工具白名单只是教学级安全机制，不等同于真实企业系统的身份认证和权限控制。

### 7.4 实现固定工作流

```python
def create_state(complaint):
    return {
        "complaint": complaint,
        "observations": {},
        "trace": [],
        "status": "running"
    }

def run_workflow(complaint):
    state = create_state(complaint)

    steps = [
        "order",
        "payment",
        "shipping",
        "after_sales"
    ]

    for name in steps:
        execute_tool(name, state)

    state["status"] = "completed"
    return state
```

不管客户投诉什么，系统都执行四次查询。

这是一个故意设计得比较简单的固定流程，用于建立对照组，而不是生产环境的最优工作流。

### 7.5 实现 Mock 决策模块

```python
def mock_decide(state):
    complaint = state["complaint"]
    observations = state["observations"]

    if "order" not in observations:
        return "order"

    if "重复扣款" in complaint:
        if "payment" not in observations:
            return "payment"

        payment = observations["payment"]

        if payment["successful_payments"] > 1:
            if "after_sales" not in observations:
                return "after_sales"

        return "finish"

    if "未收到" in complaint:
        if "shipping" not in observations:
            return "shipping"

        return "finish"

    if "描述不符" in complaint:
        if "after_sales" not in observations:
            return "after_sales"

        return "finish"

    return "needs_review"
```

这里最值得关注的是：

```python
payment = observations["payment"]
```

系统不仅根据用户投诉选择工具，还根据工具返回的结果决定是否需要进一步查询售后信息。

不过，这仍然是由开发人员编写的确定性决策策略。它模拟了 Agent 的决策接口，并不具备真实 LLM Agent 的开放式推理能力。

### 7.6 实现 Agent 控制器

```python
def run_agent(
    complaint,
    policy=mock_decide,
    max_steps=6
):
    state = create_state(complaint)

    for _ in range(max_steps):
        action = policy(state)

        if action == "finish":
            state["status"] = "completed"
            return state

        if action == "needs_review":
            state["status"] = "needs_review"
            return state

        try:
            execute_tool(action, state)

        except PermissionError:
            state["status"] = "blocked"
            return state

        except ValueError:
            state["status"] = "repeated_action"
            return state

    state["status"] = "step_limit"
    return state
```

与 Workflow 相比，Agent 控制器没有定义完整的执行顺序。

它只负责：

- 获取决策模块建议的行动。
- 执行安全校验。
- 调用工具并更新状态。
- 判断是否需要结束任务。

未来只要替换 `policy`，就可以接入真实大语言模型，而不需要重新编写整个工具执行层。

### 7.7 运行对比实验

继续在 `main.py` 中添加：

```python
if __name__ == "__main__":
    complaints = [
        "客户投诉重复扣款",
        "客户未收到商品",
        "商品描述不符",
        "其他未知问题"
    ]

    for complaint in complaints:
        workflow = run_workflow(complaint)
        agent = run_agent(complaint)

        print(f"\n投诉：{complaint}")

        print("Workflow:", workflow["trace"])
        print("Agent:", agent["trace"])
        print("Agent status:", agent["status"])
```

执行：

```bash
python3 main.py
```

预期结果如下：

| 投诉类型 | Workflow 调用数 | Agent 模拟调用数 | Agent 状态 |
|---|---|---|---|
| 重复扣款 | 4 | 3 | completed |
| 商品未收到 | 4 | 2 | completed |
| 商品描述不符 | 4 | 2 | completed |
| 未知问题 | 4 | 1 | needs_review |

这里的 `completed` 仅表示调查程序完成了预设步骤，并不代表退款申请已经批准或问题已经解决。

## 八、编写自动化测试

在 `test_main.py` 中写入：

```python
import unittest
from unittest.mock import patch

from main import (
    run_workflow,
    run_agent,
    TOOLS
)

class WorkflowAgentTests(unittest.TestCase):

    def test_workflow(self):
        result = run_workflow("重复扣款")
        self.assertEqual(len(result["trace"]), 4)

    def test_payment_agent(self):
        result = run_agent("重复扣款")
        self.assertEqual(
            result["trace"],
            ["order", "payment", "after_sales"]
        )

    def test_shipping_agent(self):
        result = run_agent("未收到商品")
        self.assertEqual(
            result["trace"],
            ["order", "shipping"]
        )

    def test_unknown_complaint(self):
        result = run_agent("未知问题")
        self.assertEqual(
            result["status"],
            "needs_review"
        )

    def test_permission(self):
        result = run_agent(
            "重复扣款",
            policy=lambda state: "refund"
        )
        self.assertEqual(
            result["status"],
            "blocked"
        )

    def test_step_limit(self):
        result = run_agent(
            "重复扣款",
            max_steps=1
        )
        self.assertEqual(
            result["status"],
            "step_limit"
        )

    def test_feedback_changes_path(self):
        with patch.dict(
            TOOLS,
            {
                "payment": lambda: {
                    "successful_payments": 1
                }
            }
        ):
            result = run_agent("重复扣款")

        self.assertEqual(
            result["trace"],
            ["order", "payment"]
        )

if __name__ == "__main__":
    unittest.main()
```

执行测试：

```bash
python3 -m unittest -v
```

预计七项测试通过。

其中最后一项测试尤其重要。它改变了支付工具返回的数据，从而验证后续执行路径是否随观察结果发生变化。

本次未实际运行这组源码，因此不能将预期结果视为真实测试报告。

## 九、什么时候不应该使用 Agent？

```svg
<svg viewBox="0 0 340 320" width="100%">
    <rect x="95" y="4" width="150" height="30" rx="6" fill="#64748b"></rect>
    <text x="170" y="23" text-anchor="middle" fill="white" font-size="12">分析业务需求</text>
    <path d="M170 34 V49" stroke="#94a3b8"></path>
    <path d="M170 49 L260 82 L170 115 L80 82Z" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></path>
    <text x="170" y="78" text-anchor="middle" fill="currentColor" font-size="11">业务路径能否</text>
    <text x="170" y="93" text-anchor="middle" fill="currentColor" font-size="11">提前定义？</text>
    <path d="M80 82 H63 V135 M260 82 H275 V135" stroke="#94a3b8" fill="none"></path>
    <text x="48" y="75" fill="currentColor" font-size="11">能</text>
    <text x="278" y="75" fill="currentColor" font-size="11">难以</text>
    <rect x="3" y="135" width="120" height="38" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
    <text x="63" y="151" text-anchor="middle" fill="currentColor" font-size="11">优先使用</text>
    <text x="63" y="165" text-anchor="middle" fill="currentColor" font-size="11">Workflow</text>
    <path d="M275 135 L338 165 L275 195 L212 165Z" fill="#7c3aed" fill-opacity=".12" stroke="#7c3aed"></path>
    <text x="275" y="162" text-anchor="middle" fill="currentColor" font-size="10">是否需要</text>
    <text x="275" y="175" text-anchor="middle" fill="currentColor" font-size="10">动态工具调用？</text>
    <path d="M212 165 H171 V220 M275 195 V220" stroke="#94a3b8" fill="none"></path>
    <text x="182" y="158" fill="currentColor" font-size="10">否</text>
    <text x="287" y="211" fill="currentColor" font-size="10">是</text>
    <rect x="117" y="220" width="108" height="38" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
    <text x="171" y="236" text-anchor="middle" fill="currentColor" font-size="11">简单 LLM</text>
    <text x="171" y="250" text-anchor="middle" fill="currentColor" font-size="11">或 RAG 应用</text>
    <rect x="233" y="220" width="104" height="38" rx="6" fill="#0d9488"></rect>
    <text x="285" y="243" text-anchor="middle" fill="white" font-size="12">受控 Agent</text>
    <path d="M285 258 V274" stroke="#94a3b8"></path>
    <rect x="180" y="274" width="157" height="39" rx="6" fill="#d97706" fill-opacity=".12" stroke="#d97706"></rect>
    <text x="258" y="290" text-anchor="middle" fill="currentColor" font-size="11">高风险业务优先采用</text>
    <text x="258" y="304" text-anchor="middle" fill="currentColor" font-size="11">混合架构与人工审批</text>
  </svg>
```

企业 AI 应用选型的初步判断方法。

| 企业业务 | 建议优先采用 |
|---|---|
| 工资计算 | 普通程序 |
| 定时生成日报 | Workflow |
| 发票识别与分类 | AI Workflow |
| 固定规则的审批 | Workflow |
| 员工知识库问答 | RAG |
| 跨系统故障调查 | 受控 Agent |
| 开放式市场研究 | Agent |
| 客户退款调查与审批 | 混合架构 |
| 生产环境变更 | 受控工作流与人工审批 |

这里有一个非常实用的工程原则：如果通过确定性代码就能可靠地解决问题，不要为了使用 AI 而使用 AI。

## 十、本课知识总结

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Workflow、LLM 与 Agent 的职责分工</div><svg viewBox="0 0 340 230" width="100%">
    <rect x="5" y="5" width="330" height="220" rx="12" fill="#64748b" fill-opacity=".04" stroke="#64748b" stroke-opacity=".5"></rect>
    <text x="170" y="25" text-anchor="middle" fill="currentColor" font-size="13" font-weight="bold">企业 AI 系统</text>

      <rect x="17" y="39" width="92" height="37" rx="6" fill="#2563eb"></rect>
      <text x="63" y="62" text-anchor="middle" fill="white" font-size="13" font-weight="bold">Workflow</text>
      <rect x="118" y="39" width="205" height="37" rx="6" fill="#2563eb" fill-opacity=".09"></rect>
      <text x="220" y="62" text-anchor="middle" fill="currentColor" font-size="11">组织业务流程与确定性规则</text>

      <rect x="17" y="86" width="92" height="37" rx="6" fill="#7c3aed"></rect>
      <text x="63" y="109" text-anchor="middle" fill="white" font-size="13" font-weight="bold">LLM</text>
      <rect x="118" y="86" width="205" height="37" rx="6" fill="#7c3aed" fill-opacity=".09"></rect>
      <text x="220" y="109" text-anchor="middle" fill="currentColor" font-size="11">理解语言、提取信息、生成内容</text>

      <rect x="17" y="133" width="92" height="37" rx="6" fill="#0d9488"></rect>
      <text x="63" y="156" text-anchor="middle" fill="white" font-size="13" font-weight="bold">Agent</text>
      <rect x="118" y="133" width="205" height="37" rx="6" fill="#0d9488" fill-opacity=".09"></rect>
      <text x="220" y="156" text-anchor="middle" fill="currentColor" font-size="11">根据目标和反馈动态选择行动</text>

    <rect x="17" y="185" width="306" height="28" rx="6" fill="#d97706" fill-opacity=".13" stroke="#d97706" stroke-opacity=".5"></rect>
    <text x="170" y="203" text-anchor="middle" fill="currentColor" font-size="11">共同约束：权限 · 安全 · 审计 · 评测 · 成本</text>
  </svg></div>
```

真正成熟的企业 AI 系统，不是让 Agent 接管所有业务，而是合理分配确定性程序与概率性模型的职责。

## 十一、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第16课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/4 必做</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **运行两个版本的调查系统（必做）**
      <div class="d-caption">四种投诉场景均能运行，工具调用顺序与预期一致。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **执行自动化测试（必做）**
      <div class="d-caption">七项测试全部通过，保留实际测试输出。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **实现条件分支 Workflow（必做）**
      <div class="d-caption">增加投诉分类和条件分支，使工作流减少无关工具调用。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **完成架构对比分析（必做）**
      <div class="d-caption">比较固定 Workflow、条件 Workflow 和 Agent 模拟版本的优缺点。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **实现混合架构（选做）**
      <div class="d-caption">Workflow 调用调查 Agent，调查结束后进入人工审批状态。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **增加成本统计（选做）**
      <div class="d-caption">分别统计工具调用次数、决策次数和模拟成本。</div>
    </span></label><div class="d-caption">当前尚未收到本课作业，以上为自主验收清单。</div></div>
```

今天最重要的作业是第三项。

我希望你亲自实现一个带条件分支的 Workflow，然后思考：如果这个 Workflow 已经能够完成所有已知投诉场景，那么接入真实 Agent 的额外价值是什么？

这个问题将帮助你建立企业 AI 架构选型能力，而不仅仅是学习如何使用 Agent 框架。

## 十二、参考资料

| 参考资料 | 学习重点 |
|---|---|
| [Anthropic：Building Effective Agents](https://www.anthropic.com/research/building-effective-agents) | Workflow 与 Agent 的定义及常见架构模式 |
| [OpenAI：A Practical Guide to Building Agents](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-agents/) | Agent 适用场景与安全机制 |
| [ReAct 论文](https://arxiv.org/abs/2210.03629) | 推理、行动与环境反馈 |
| [Python 3.11 unittest.mock](https://docs.python.org/3.11/library/unittest.mock.html) | 模拟外部工具与测试反馈机制 |

本课主要依据相对稳定的软件架构原理。参考资料未在本次实时核验，没有使用可能频繁变化的第三方模型 SDK。

## 十四、课后自测

```widget
<div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第16课知识测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5</div></div>
```

提交并查看答案解析

---
