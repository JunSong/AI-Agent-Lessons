---
lesson: 81
week: 12
day: 4
title: "端到端 Capstone 企业 Agent 开发"
duration: "75分钟"
license: CC-BY-NC-SA-4.0
---
# 第 81 课：端到端 Capstone 企业 Agent 开发
W12 Day4 · AI Agent 从零到企业实战 · 2026年12月16日

上一课，我们实现了 OpsAgent 的企业知识库与业务系统集成模块。今天，我们将数据访问、模型适配、任务编排、输出校验、人工审核等能力串联起来，构建一个端到端的企业运维 Agent 教学原型。

```widget
<div class="d-row" style="align-items:center;"><p class="d-p"><strong>课程推送进度</strong></p><div style="flex:1;min-width:4px"></div><div class="d-title" style="font-size:1.28em">81 / 84</div></div>
```

## 一、学习目标

预计学习时间：75分钟。

| 学习目标 | 时间 |
|---|---|
| 掌握端到端企业 Agent 的架构与模块协作原理 | 25分钟 |
| 理解任务状态机、模型适配、输出校验和人工审核如何协同 | 25分钟 |
| 实现可运行的 OpsAgent 原型并进行测试 | 25分钟 |

经过前面80节课的学习，我们已经接触了构建企业 Agent 所需要的大部分核心知识。今天的重点不再是学习某个独立技术，而是理解如何将这些技术组织成一个完整系统。

## 二、从组件开发走向系统开发

### 2.1 什么是 Capstone 项目？

Capstone Project，通常称为综合实践项目或毕业项目。

它的目的不是简单重复之前的练习，而是通过一个真实业务场景，检验学习者是否具备独立设计、开发、测试和交付完整系统的能力。

我们的毕业项目是 **OpsAgent——企业智能运维故障分析助手**。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 300" width="100%">

      <rect x="5" y="5" width="100" height="58" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
      <text x="55" y="29" text-anchor="middle" font-size="12" font-weight="bold" fill="#7c3aed">LLM</text>
      <text x="55" y="47" text-anchor="middle" font-size="11" fill="currentColor">语言理解</text>

      <rect x="120" y="5" width="100" height="58" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="170" y="29" text-anchor="middle" font-size="12" font-weight="bold" fill="#2563eb">RAG</text>
      <text x="170" y="47" text-anchor="middle" font-size="11" fill="currentColor">知识检索</text>

      <rect x="235" y="5" width="100" height="58" rx="6" fill="#0891b2" fill-opacity=".08" stroke="#0891b2"></rect>
      <text x="285" y="29" text-anchor="middle" font-size="12" font-weight="bold" fill="#0891b2">Tools</text>
      <text x="285" y="47" text-anchor="middle" font-size="11" fill="currentColor">业务工具</text>

      <rect x="5" y="77" width="100" height="58" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
      <text x="55" y="101" text-anchor="middle" font-size="12" font-weight="bold" fill="#7c3aed">Memory</text>
      <text x="55" y="119" text-anchor="middle" font-size="11" fill="currentColor">任务记忆</text>

      <rect x="120" y="77" width="100" height="58" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="170" y="101" text-anchor="middle" font-size="12" font-weight="bold" fill="#2563eb">Workflow</text>
      <text x="170" y="119" text-anchor="middle" font-size="11" fill="currentColor">任务编排</text>

      <rect x="235" y="77" width="100" height="58" rx="6" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
      <text x="285" y="101" text-anchor="middle" font-size="12" font-weight="bold" fill="#d97706">Security</text>
      <text x="285" y="119" text-anchor="middle" font-size="11" fill="currentColor">权限控制</text>

      <rect x="5" y="149" width="100" height="58" rx="6" fill="#059669" fill-opacity=".08" stroke="#059669"></rect>
      <text x="55" y="173" text-anchor="middle" font-size="12" font-weight="bold" fill="#059669">Evaluation</text>
      <text x="55" y="191" text-anchor="middle" font-size="11" fill="currentColor">系统评测</text>

      <rect x="120" y="149" width="100" height="58" rx="6" fill="#0891b2" fill-opacity=".08" stroke="#0891b2"></rect>
      <text x="170" y="173" text-anchor="middle" font-size="12" font-weight="bold" fill="#0891b2">Trace</text>
      <text x="170" y="191" text-anchor="middle" font-size="11" fill="currentColor">可观测性</text>

      <rect x="235" y="149" width="100" height="58" rx="6" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
      <text x="285" y="173" text-anchor="middle" font-size="12" font-weight="bold" fill="#d97706">HITL</text>
      <text x="285" y="191" text-anchor="middle" font-size="11" fill="currentColor">人工审核</text>

    <path d="M55 207 V222 H285 V207 M170 207 V240" stroke="#94a3b8" fill="none"></path>
    <rect x="35" y="240" width="270" height="52" rx="7" stroke="#059669" fill="#059669" fill-opacity=".09"></rect>
    <text x="170" y="261" font-size="17" font-weight="bold" fill="#059669" text-anchor="middle">OpsAgent</text>
    <text x="170" y="279" font-size="11" fill="currentColor" text-anchor="middle">企业智能运维故障分析系统</text>
  </svg><div class="d-caption">图1：将独立知识点整合为企业 Agent 系统。部分组件将在后续生产化过程中完善。</div></div>
```

对于有软件开发经验的你而言，这个阶段尤其重要。学习 Agent 并不是学习如何调用某个框架，而是学习如何设计一个包含概率性模型组件、同时具备确定性工程约束的软件系统。

### 2.2 传统软件与 Agent 软件的区别

传统业务程序通常由开发者预先编写明确的业务逻辑。而 Agent 系统可以将部分理解、分析和决策工作交给大模型，但仍然需要传统程序负责控制执行边界。

| 对比维度 | 传统软件 | Agent 软件 |
|---|---|---|
| 业务逻辑 | 预定义规则 | 规则与模型推理结合 |
| 输入 | 多为结构化数据 | 支持自然语言 |
| 执行路径 | 通常预先定义 | 可以动态选择 |
| 输出 | 通常结构明确 | 可能存在不确定性 |
| 测试 | 确定性断言 | 确定性测试与模型评测 |
| 安全 | 权限与业务规则 | 额外考虑模型越权、幻觉和注入 |
| 可观测性 | 日志、调用链 | 额外记录模型和工具行为 |

企业 Agent 的设计原则不是让大模型接管所有逻辑，而是：

**将适合推理的任务交给模型，将必须正确的规则交给程序。**

## 三、OpsAgent 完整业务流程

假设企业订单系统发生数据库连接超时，运维工程师提交故障分析请求。

```text
服务：db
故障：连接超时
任务：分析可能原因并给出排查建议
```

系统需要完成身份校验、数据收集、报告生成、证据验证和人工审核。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 540" width="100%">

      <rect x="50" y="5" width="240" height="45" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="170" y="23" text-anchor="middle" font-size="12" font-weight="bold" fill="#64748b">运维工程师提交任务</text>
      <text x="170" y="39" text-anchor="middle" font-size="10" fill="currentColor">自然语言 + 服务标识</text>

      <rect x="50" y="65" width="240" height="45" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="170" y="83" text-anchor="middle" font-size="12" font-weight="bold" fill="#d97706">身份认证与授权</text>
      <text x="170" y="99" text-anchor="middle" font-size="10" fill="currentColor">Tenant / RBAC</text>

      <rect x="50" y="125" width="240" height="45" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="170" y="143" text-anchor="middle" font-size="12" font-weight="bold" fill="#2563eb">创建任务与 Trace ID</text>
      <text x="170" y="159" text-anchor="middle" font-size="10" fill="currentColor">初始化任务状态</text>

      <rect x="50" y="185" width="240" height="45" rx="6" stroke="#0891b2" fill="#0891b2" fill-opacity=".08"></rect>
      <text x="170" y="203" text-anchor="middle" font-size="12" font-weight="bold" fill="#0891b2">收集业务证据</text>
      <text x="170" y="219" text-anchor="middle" font-size="10" fill="currentColor">知识库 / 工单 / 监控</text>

      <rect x="50" y="245" width="240" height="45" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
      <text x="170" y="263" text-anchor="middle" font-size="12" font-weight="bold" fill="#7c3aed">模型生成分析报告</text>
      <text x="170" y="279" text-anchor="middle" font-size="10" fill="currentColor">Model Adapter</text>

      <rect x="50" y="305" width="240" height="45" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="170" y="323" text-anchor="middle" font-size="12" font-weight="bold" fill="#2563eb">结构与证据校验</text>
      <text x="170" y="339" text-anchor="middle" font-size="10" fill="currentColor">Output Validator</text>

      <rect x="50" y="385" width="240" height="45" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="170" y="403" text-anchor="middle" font-size="12" font-weight="bold" fill="#d97706">等待人工审核</text>
      <text x="170" y="419" text-anchor="middle" font-size="10" fill="currentColor">Human-in-the-loop</text>

      <rect x="50" y="465" width="240" height="45" rx="6" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
      <text x="170" y="483" text-anchor="middle" font-size="12" font-weight="bold" fill="#059669">报告审核完成</text>
      <text x="170" y="499" text-anchor="middle" font-size="10" fill="currentColor">不自动修改生产系统</text>

      <path d="M170 50 v15" stroke="#94a3b8"></path>

      <path d="M170 110 v15" stroke="#94a3b8"></path>

      <path d="M170 170 v15" stroke="#94a3b8"></path>

      <path d="M170 230 v15" stroke="#94a3b8"></path>

      <path d="M170 290 v15" stroke="#94a3b8"></path>

      <path d="M170 350 v35" stroke="#94a3b8"></path>

      <path d="M170 430 v35" stroke="#94a3b8"></path>

    <path d="M290 327 H325 V267 H290" stroke="#d97706" fill="none" stroke-dasharray="4 3"></path>
    <text x="314" y="301" font-size="9" text-anchor="middle" fill="#d97706">重试</text>
    <text x="170" y="532" text-anchor="middle" font-size="10" fill="currentColor">权限失败或重试耗尽时终止任务</text>
  </svg><div class="d-caption">图2：OpsAgent 端到端业务处理流程。</div></div>
```

需要注意的是，今天的教学原型采用固定工作流，模型只负责报告生成，并不拥有自由选择和执行任意工具的能力。

这是有意选择的架构。对于流程明确、权限敏感的企业运维场景，受控工作流往往比完全自主的 Agent 更容易测试和管理。

## 四、企业 Agent 的技术架构

### 4.1 目标架构

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 360 490" width="100%">
    <rect x="60" y="5" width="240" height="40" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="180" y="30" text-anchor="middle" font-size="12" fill="currentColor">Web / CLI / 企业业务入口</text>
    <path d="M180 45 V62" stroke="#94a3b8"></path>
    <rect x="25" y="62" width="310" height="48" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="180" y="81" text-anchor="middle" font-size="12" font-weight="bold" fill="#2563eb">Application Layer</text>
    <text x="180" y="98" text-anchor="middle" font-size="10" fill="currentColor">API / 身份认证 / 请求校验</text>
    <path d="M180 110 V127" stroke="#94a3b8"></path>
    <rect x="25" y="127" width="310" height="68" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
    <text x="180" y="149" text-anchor="middle" font-size="13" font-weight="bold" fill="#7c3aed">Agent Runtime</text>
    <text x="180" y="168" text-anchor="middle" font-size="11" fill="currentColor">任务编排 · 状态机 · 重试控制</text>
    <text x="180" y="183" text-anchor="middle" font-size="10" fill="currentColor">证据校验 · 人工审核</text>
    <path d="M180 195 V215 H57 V235 M180 215 H303 V235 M180 215 V235" stroke="#94a3b8" fill="none"></path>

      <rect x="3" y="235" width="108" height="58" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
      <text x="57" y="258" text-anchor="middle" font-size="10" font-weight="bold" fill="#7c3aed">Model Adapter</text>
      <text x="57" y="277" text-anchor="middle" font-size="11" fill="currentColor">模型接口</text>

      <rect x="126" y="235" width="108" height="58" rx="5" stroke="#0891b2" fill="#0891b2" fill-opacity=".08"></rect>
      <text x="180" y="258" text-anchor="middle" font-size="10" font-weight="bold" fill="#0891b2">Tool Gateway</text>
      <text x="180" y="277" text-anchor="middle" font-size="11" fill="currentColor">工具执行</text>

      <rect x="249" y="235" width="108" height="58" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="303" y="258" text-anchor="middle" font-size="10" font-weight="bold" fill="#2563eb">Task Store</text>
      <text x="303" y="277" text-anchor="middle" font-size="11" fill="currentColor">状态存储</text>

    <path d="M57 293 V320 M180 293 V320 M303 293 V320" stroke="#94a3b8"></path>

      <rect x="3" y="320" width="108" height="43" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="57" y="346" text-anchor="middle" font-size="10" fill="currentColor">LLM / Mock</text>

      <rect x="126" y="320" width="108" height="43" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="180" y="346" text-anchor="middle" font-size="10" fill="currentColor">KB / SQL / API</text>

      <rect x="249" y="320" width="108" height="43" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="303" y="346" text-anchor="middle" font-size="10" fill="currentColor">SQLite / DB</text>

    <rect x="25" y="390" width="310" height="38" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="180" y="414" text-anchor="middle" font-size="12" fill="#d97706">Security · 权限 / 隔离 / 安全策略</text>
    <rect x="25" y="438" width="310" height="38" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
    <text x="180" y="462" text-anchor="middle" font-size="12" fill="#059669">Observability · 日志 / Trace / 评测</text>
  </svg><div class="d-caption">图3：OpsAgent 生产化目标架构，并非本课所有组件均已实现。</div></div>
```

### 4.2 模块职责划分

| 模块 | 主要职责 |
|---|---|
| Application Layer | 接收请求、认证用户 |
| Agent Runtime | 控制任务执行顺序与生命周期 |
| Model Adapter | 屏蔽不同模型的接口差异 |
| Tool Gateway | 安全访问企业业务数据 |
| Task Store | 保存任务状态与执行结果 |
| Output Validator | 检查模型输出是否符合要求 |
| Human Review | 对分析结果进行人工审核 |
| Observability | 记录执行过程与异常 |

从传统软件工程的角度来看，这些模块分别涉及依赖注入、适配器模式、状态机、职责分离以及领域权限控制。

Agent 开发并没有使这些传统工程能力失去价值，反而更加依赖它们。

## 五、任务状态机

### 5.1 为什么不能只使用一个 while 循环？

初学者经常将 Agent 实现为一个不断调用模型和工具的循环。

这种方式可以用于简单实验，但是在企业系统中，你必须能够回答以下问题：任务执行到了哪一步？失败后能否重试？用户是否已经审核？重复审核会发生什么？程序重启后能否恢复？

状态机可以为这些问题提供明确的工程约束。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 365" width="100%">

      <rect x="70" y="5" width="200" height="48" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="170" y="25" text-anchor="middle" font-size="12" font-weight="bold" fill="#2563eb">COLLECTING</text>
      <text x="170" y="41" text-anchor="middle" font-size="11" fill="currentColor">收集证据</text>

      <rect x="70" y="75" width="200" height="48" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
      <text x="170" y="95" text-anchor="middle" font-size="12" font-weight="bold" fill="#7c3aed">DRAFTING</text>
      <text x="170" y="111" text-anchor="middle" font-size="11" fill="currentColor">生成与校验报告</text>

      <rect x="70" y="165" width="200" height="48" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="170" y="185" text-anchor="middle" font-size="12" font-weight="bold" fill="#d97706">PENDING_REVIEW</text>
      <text x="170" y="201" text-anchor="middle" font-size="11" fill="currentColor">等待人工审核</text>

    <path d="M170 53 V75 M170 123 V165" stroke="#94a3b8"></path>
    <path d="M270 99 H325 V60 H270 V75" stroke="#d97706" fill="none" stroke-dasharray="4 3"></path>
    <text x="300" y="50" text-anchor="middle" font-size="10" fill="#d97706">有限重试</text>
    <path d="M70 29 H35 V260 M70 99 H35" stroke="#dc2626" fill="none" stroke-dasharray="4 3"></path>
    <path d="M170 213 V237 H115 V260 M170 237 H265 V260" stroke="#94a3b8" fill="none"></path>

      <rect x="3" y="260" width="64" height="48" rx="5" stroke="#dc2626" fill="#dc2626" fill-opacity=".08"></rect>
      <text x="35" y="279" font-size="10" font-weight="bold" text-anchor="middle" fill="#dc2626">FAILED</text>
      <text x="35" y="296" font-size="11" text-anchor="middle" fill="currentColor">失败</text>

      <rect x="75" y="260" width="80" height="48" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
      <text x="115" y="279" font-size="10" font-weight="bold" text-anchor="middle" fill="#059669">APPROVED</text>
      <text x="115" y="296" font-size="11" text-anchor="middle" fill="currentColor">通过</text>

      <rect x="225" y="260" width="110" height="48" rx="5" stroke="#dc2626" fill="#dc2626" fill-opacity=".08"></rect>
      <text x="280" y="279" font-size="10" font-weight="bold" text-anchor="middle" fill="#dc2626">REJECTED</text>
      <text x="280" y="296" font-size="11" text-anchor="middle" fill="currentColor">驳回</text>

    <text x="170" y="332" font-size="11" text-anchor="middle" fill="currentColor">权限拒绝进入独立 DENIED 终态</text>
    <text x="170" y="350" font-size="11" text-anchor="middle" fill="currentColor">终态禁止重复审核</text>
  </svg><div class="d-caption">图4：本课任务状态转换模型。</div></div>
```

### 5.2 状态转换规则

| 当前状态 | 触发事件 | 下一状态 |
|---|---|---|
| collecting | 数据收集成功 | drafting |
| collecting | 权限不足 | denied |
| drafting | 输出校验成功 | pending_review |
| drafting | 输出不合法 | drafting，有限重试 |
| drafting | 重试耗尽 | failed |
| pending_review | 授权人员通过 | approved |
| pending_review | 授权人员驳回 | rejected |

状态机的价值不仅是记录任务当前状态，还在于限制哪些操作可以在什么阶段发生。

例如，一个尚未生成报告的任务不能直接进入审核通过状态。

## 六、交互实验：体验 Agent 执行过程

下面是一个教学模拟器。你可以改变权限、模型输出和监控系统状态，观察不同情况下 Agent 的执行结果。

OpsAgent 执行模拟器
服务访问权限

- 已授权

- 未授权

模型输出行为

- 正常输出

- 首次失败，重试成功

- 持续生成非法报告

监控数据源

- 正常

- 接口超时

---

```widget
<div class="d-row" style=""><button class="d-btn d-btn-block" type="button"  data-bsid="b1"></button><button class="d-btn d-btn-outline" type="button"  data-bsid="b2">重置</button></div>
```

通过这个实验，你应该能够理解：模型输出错误不一定意味着整个系统失控。只要模型外围存在独立的验证机制和明确的终止条件，系统就可以拒绝错误结果。

## 七、模型适配层：让模型成为可替换组件

### 7.1 为什么需要 Model Adapter？

如果业务代码直接依赖某家模型厂商的 SDK，那么切换模型时，可能需要修改大量业务逻辑。

更合理的设计是定义统一的模型接口。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 210" width="100%">
    <rect x="65" y="5" width="210" height="38" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="170" y="28" font-size="12" text-anchor="middle" fill="currentColor">Agent Runtime</text>
    <path d="M170 43 V63" stroke="#94a3b8"></path>
    <rect x="40" y="63" width="260" height="48" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
    <text x="170" y="82" font-size="12" font-weight="bold" text-anchor="middle" fill="#7c3aed">统一模型接口</text>
    <text x="170" y="99" font-size="10" text-anchor="middle" fill="currentColor">model(question, evidence)</text>
    <path d="M170 111 V132 H55 V150 M170 132 H285 V150 M170 132 V150" stroke="#94a3b8" fill="none"></path>

      <rect x="4" y="150" width="106" height="45" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
      <text x="57" y="177" text-anchor="middle" font-size="11" fill="currentColor">Mock Model</text>

      <rect x="117" y="150" width="106" height="45" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
      <text x="170" y="177" text-anchor="middle" font-size="11" fill="currentColor">云端模型</text>

      <rect x="230" y="150" width="106" height="45" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
      <text x="283" y="177" text-anchor="middle" font-size="11" fill="currentColor">本地模型</text>

  </svg><div class="d-caption">图5：通过统一接口降低模型与业务逻辑之间的耦合。</div></div>
```

本课使用一个 Python 函数作为最小模型接口：

```text
def model(question, evidence) -> str:
    ...
```

真实模型适配器可以在内部调用模型 API，而 Mock 实现可以直接返回预设 JSON。

这样做有三个主要价值：方便切换模型、降低测试成本，以及将模型行为与确定性的业务逻辑分开测试。

本课仅实现并测试 Mock 模型，不声称已经接入真实大模型。

## 八、结构化输出与证据校验

假设模型生成以下报告：

```json
{
  "claims": [
    {
      "kind": "fact",
      "text": "连接池使用率 100%",
      "ref": "M1"
    }
  ],
  "recommendation": "人工检查连接池及连接释放逻辑；根因未确认。"
}
```

这个结构包含事实声明、证据引用和排查建议。

但是，能够解析 JSON 并不意味着内容正确。

### 8.1 四个不同层次的校验

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><div class="d-title" style="font-size:1.14em">01</div></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>语法校验</strong></p><div class="d-caption">是否是合法 JSON？</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><div class="d-title" style="font-size:1.14em">02</div></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>结构校验</strong></p><div class="d-caption">字段、类型、长度是否符合约定？</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><div class="d-title" style="font-size:1.14em">03</div></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>证据校验</strong></p><div class="d-caption">事实声明是否得到对应证据支持？</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><div class="d-title" style="font-size:1.14em">04</div></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>业务安全校验</strong></p><div class="d-caption">是否越权、泄露信息或触发危险操作？</div></div></div></div>
```

今天的原型采用一种非常严格但简单的证据验证方法：要求事实声明与监控证据的原始文本完全一致。

这种方式能够阻止模型伪造监控数值，但无法充分支持合理的自然语言改写、复杂推理和跨证据分析。

生产系统需要更加完善的证据验证和语义评测。

## 九、代码实践：实现端到端 OpsAgent

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>本次核心代码已实际运行</strong></p><div class="d-caption">Python 3.13.5 · 6项单元测试全部通过</div></div></div>
```

### 9.1 实践环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 数据库 | SQLite |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 模型 | Mock Model |
| 数据访问 | 复用第80课 integration.py |
| 人工审核 | 模拟授权审核函数 |

工程目录：

```text
day81/
├── integration.py
├── agent.py
└── test_agent.py
```

本次实际读取并复用了上一课的 `integration.py`，没有重新设计数据访问层。

### 9.2 实现模型与输出校验器

创建 `agent.py`，首先写入以下代码。

```python
import json
import sqlite3
from uuid import uuid4

from integration import (
    Tools,
    Identity,
    seed,
    mock_metrics,
)

def mock_model(question, evidence):
    return json.dumps({
        "claims": [
            {
                "kind": "fact",
                "text": e["text"],
                "ref": e["id"],
            }
            for e in evidence
            if e["source"] == "mock_metrics"
        ],
        "recommendation": (
            "人工检查连接池及连接释放逻辑；"
            "根因未确认。"
        ),
    }, ensure_ascii=False)

def validate(raw, evidence):
    obj = json.loads(raw)

    if (
        not isinstance(obj, dict)
        or set(obj) != {
            "claims", "recommendation"
        }
    ):
        raise ValueError("invalid report")

    recommendation = obj["recommendation"]

    if (
        not isinstance(recommendation, str)
        or not 1 <= len(recommendation) <= 500
    ):
        raise ValueError("invalid recommendation")

    if (
        not isinstance(obj["claims"], list)
        or len(obj["claims"]) > 10
    ):
        raise ValueError("invalid claims")

    allowed = {
        e["id"]: e["text"]
        for e in evidence
        if e["source"] == "mock_metrics"
    }

    for c in obj["claims"]:
        if (
            not isinstance(c, dict)
            or set(c) != {
                "kind", "text", "ref"
            }
        ):
            raise ValueError("invalid claim")

        if (
            c["kind"] != "fact"
            or not isinstance(c["ref"], str)
            or c["ref"] not in allowed
            or c["text"] != allowed[c["ref"]]
        ):
            raise ValueError("unsupported fact")

    return obj
```

这里的 `validate()` 是一个确定性程序。

即使模型生成了看似合理的故障分析，只要事实与授权证据不一致，程序就会拒绝该报告。

### 9.3 实现 Agent Runtime

继续在 `agent.py` 中添加：

```python
def run(
    tools,
    service,
    keyword,
    question,
    model=mock_model,
):
    task = {
        "id": uuid4().hex,
        "state": "collecting",
        "trace": ["collecting"],
    }

    def transition(state):
        task["state"] = state
        task["trace"].append(state)

    try:
        data = tools.collect(service, keyword)

        task["errors"] = data["errors"]

        transition("drafting")

        for _ in range(2):
            try:
                raw = model(
                    question,
                    data["evidence"],
                )

                task["report"] = validate(
                    raw,
                    data["evidence"],
                )

                transition("pending_review")
                return task

            except (ValueError, TypeError):
                task["trace"].append(
                    "invalid_output"
                )

        transition("failed")

    except PermissionError:
        transition("denied")

    except (
        ValueError,
        TimeoutError,
        sqlite3.Error,
    ):
        transition("failed")

    return task
```

这段代码完成了五件事：创建任务、收集证据、调用模型、校验报告以及控制有限重试。

这里最多尝试两次模型调用。如果两次输出均不合法，任务进入失败状态。

需要注意，这只是输出错误的有限重试机制。它尚未实现网络超时预算、指数退避、取消任务以及针对模型 API 错误类型的细粒度处理。

### 9.4 实现人工审核

继续添加：

```python
def review(task, approve, *, authorized):
    if not authorized:
        raise PermissionError("review denied")

    if task["state"] != "pending_review":
        raise ValueError("invalid state")

    task["state"] = (
        "approved" if approve else "rejected"
    )

    task["trace"].append(task["state"])

    return task
```

这个函数模拟人工审核的核心约束：

审核者必须具备权限，任务必须处于待审核状态，已经审核的任务不能再次审核。

生产环境中的 `authorized` 必须由服务端可信身份认证与授权系统计算，不能直接信任客户端传入的布尔值。

### 9.5 添加程序入口

```python
if __name__ == "__main__":
    with sqlite3.connect(":memory:") as db:
        seed(db)

        tools = Tools(
            db,
            Identity(
                "a",
                frozenset({"db"}),
            ),
            mock_metrics,
        )

        task = run(
            tools,
            "db",
            "连接超时",
            "分析连接超时",
        )

        print(json.dumps(
            task,
            ensure_ascii=False,
            indent=2,
        ))
```

执行：

```bash
python3 agent.py
```

### 9.6 实际运行结果

```json
{
  "id": "a5de0c872d2848968f8083e7e68029e6",
  "state": "pending_review",
  "trace": [
    "collecting",
    "drafting",
    "pending_review"
  ],
  "errors": [],
  "report": {
    "claims": [
      {
        "kind": "fact",
        "text": "连接池使用率 100%",
        "ref": "M1"
      }
    ],
    "recommendation": "人工检查连接池及连接释放逻辑；根因未确认。"
  }
}
```

任务 ID 每次运行会发生变化。业务数据来自第80课的固定模拟数据，并非真实企业监控结果。

## 十、单元测试与端到端验证

本次编写并实际执行了6项测试。

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">实际测试结果</div><div class="d-title" style="font-size:1.55em">6 / 6 通过</div></div><span class="d-icon" style="color:#16a34a;">✅</span></div>
```

---

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

---

实际运行耗时：0.007秒。仅为本地 Mock 测试，不代表生产系统性能。

其中一个重要测试是验证模型伪造事实时，系统能否拒绝输出。

```python
def test_forged(self):
    task = self.run_task(
        model=lambda *_: """
        {
          "claims": [{
            "kind": "fact",
            "text": "伪造",
            "ref": "M1"
          }],
          "recommendation": "检查"
        }
        """
    )

    self.assertEqual(
        task["state"],
        "failed",
    )
```

模型虽然引用了真实存在的证据编号 `M1`，但引用内容并不正确，因此校验失败。

这也说明了一个重要问题：**存在引用，不代表引用能够支持结论。**

完整测试代码见上文。

## 十一、人工审核不等于自动执行

企业 Agent 中一个非常容易出现的设计错误，是将报告审核通过和生产操作授权混为一谈。

```svg
<svg viewBox="0 0 340 240" width="100%">
    <rect x="65" y="5" width="210" height="40" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
    <text x="170" y="29" text-anchor="middle" font-size="12" fill="currentColor">Agent 生成故障报告</text>
    <path d="M170 45 V65" stroke="#94a3b8"></path>
    <rect x="65" y="65" width="210" height="40" rx="6" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
    <text x="170" y="89" text-anchor="middle" font-size="12" fill="#059669">人工审核报告</text>
    <path d="M170 105 V130 H80 V150 M170 130 H260 V150" stroke="#94a3b8" fill="none"></path>
    <rect x="5" y="150" width="150" height="65" rx="6" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
    <text x="80" y="173" text-anchor="middle" font-size="12" font-weight="bold" fill="#059669">允许</text>
    <text x="80" y="192" text-anchor="middle" font-size="11" fill="currentColor">发布已审核报告</text>
    <rect x="185" y="150" width="150" height="65" rx="6" stroke="#dc2626" fill="#dc2626" fill-opacity=".08"></rect>
    <text x="260" y="173" text-anchor="middle" font-size="12" font-weight="bold" fill="#dc2626">不自动允许</text>
    <text x="260" y="192" text-anchor="middle" font-size="11" fill="currentColor">重启数据库等操作</text>
    <text x="170" y="234" font-size="10" text-anchor="middle" fill="currentColor">生产变更必须经过独立授权流程</text>
  </svg>
```

图6：报告审核与生产变更授权是两个不同的安全边界。

即使运维工程师认可 Agent 的分析报告，也不代表 Agent 可以直接重启数据库、修改连接池配置或删除历史数据。

如果未来需要增加自动修复能力，应该建立独立的变更审批、执行权限、幂等机制、操作审计与回滚流程。

## 十二、当前项目距离生产环境还有多远？

下面是本次原型的真实实现情况。

| 能力 | 当前状态 |
|---|---|
| 数据集成 | 已实现，模拟数据 |
| 租户与服务过滤 | 已实现基础版本 |
| 模型适配接口 | 已实现 |
| 真实大模型 API | 尚未接入 |
| 任务状态机 | 已实现基础版本 |
| JSON 输出校验 | 已实现 |
| 事实文本与证据匹配 | 已实现 |
| 有限重试 | 已实现 |
| 人工审核 | 已实现模拟版本 |
| 状态持久化 | 尚未实现 |
| FastAPI 服务 | 尚未实现 |
| 真实用户认证 | 尚未实现 |
| 分布式任务恢复 | 尚未实现 |
| 完整安全评测 | 下一课重点 |

这里需要区分三个工程成熟度阶段。

```widget
<div class="d-box" style=""><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.5em;color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>阶段一：可运行原型</strong></p><div class="d-caption">验证核心业务链路和确定性控制逻辑</div></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.5em;color:var(--d-t2);">○</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>阶段二：可交付 MVP</strong></p><div class="d-caption">真实模型、API、持久化、认证与基础评测</div></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.5em;color:var(--d-t2);">○</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>阶段三：生产级系统</strong></p><div class="d-caption">完整安全验收、监控、容量、灰度和回滚</div></div></div></div>
```

今天达到的是可运行教学原型，而不是已经能够上线的生产级企业 Agent。

尤其是当前任务状态保存在内存字典中，程序退出后无法恢复；模型建议文本也没有经过完整的业务语义安全校验。这些都是后续需要解决的问题。

## 十三、今日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;"><p class="d-p"><strong>作业清单</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#059669;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行端到端工程**
      <div class="d-caption">运行 agent.py 和全部6项测试，记录结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：实现首次失败后成功**
      <div class="d-caption">让 Mock 模型第一次返回非法JSON，第二次返回合法报告。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加任务持久化**
      <div class="d-caption">使用SQLite保存任务ID、状态、报告和Trace，重启后能够查询。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证审核边界**
      <div class="d-caption">测试未授权审核、重复审核和未完成任务审核。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：封装FastAPI**
      <div class="d-caption">提供任务创建、任务查询、人工审核三个接口。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：接入真实模型**
      <div class="d-caption">实现可替换模型适配器，API密钥通过环境变量读取，并保留Mock测试。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项 | 通过条件 |
|---|---|
| 基础功能 | 任务正常进入待审核状态 |
| 基础测试 | 6项测试全部通过 |
| 重试机制 | 首次失败、第二次成功，调用次数为2 |
| 持久化 | 重启后仍能查询任务 |
| 审核安全 | 未授权与非法状态审核被拒绝 |
| 模型替换（选做） | 切换模型不需要修改 Runtime |
| API 服务（选做） | 支持任务创建、查询与审核 |

尚未收到你的本课作业，因此不将本课标记为学习完成。

## 十四、课后自测

提交自测

## 十五、参考资料

本课使用 Python 标准库，没有引入版本变化频繁的第三方 Agent 框架或模型 SDK。以下为相关官方技术参考入口，本次未进行在线版本复核。

| 官方资料 | 学习内容 |
|---|---|
| [Python sqlite3](https://docs.python.org/3.11/library/sqlite3.html) | 数据库访问 |
| [Python unittest](https://docs.python.org/3.11/library/unittest.html) | 单元测试 |
| [Python json](https://docs.python.org/3.11/library/json.html) | JSON 序列化与解析 |
| [Python uuid](https://docs.python.org/3.11/library/uuid.html) | 唯一任务标识 |
