---
lesson: 15
week: 3
day: 1
title: "什么才是真正的 AI Agent？"
duration: "65分钟"
license: CC-BY-NC-SA-4.0
---
# 第 15 课：什么才是真正的 AI Agent？
```widget
<div class="d-row" style="align-items:center;"><span class="d-badge">W3 · Day1</span><div class="d-caption">预计学习时间：65分钟</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>15 / 84（17.9%）</strong></p></div>
```

从今天开始，我们正式进入 AI Agent 的核心知识体系。

前两周学习的大语言模型、Prompt、结构化输出、工具调用，其实都是构建 Agent 的基础组件。

但是，**一个接入了大语言模型、能够调用工具的程序，并不一定就是一个具有自主决策能力的 Agent。**

今天我们要从软件工程的角度，彻底理解 Agent 是什么、为什么需要 Agent，以及什么情况下根本不应该使用 Agent。

## 一、学习目标

- 能够解释 AI Agent 的定义、核心组成和运行机制。
- 能够区分大语言模型、聊天机器人、工具调用助理、固定工作流与自主 Agent。
- 能够使用 Python 实现一个最小的、具备状态感知和动态决策能力的 Agent 原型。

| 学习环节 | 建议时间 |
|---|---|
| 核心理论 | 25分钟 |
| 企业案例 | 10分钟 |
| 编程实践 | 20分钟 |
| 作业与自测 | 10分钟 |

## 二、什么是 AI Agent？

### 2.1 从一个真实需求开始

假设你是公司的技术负责人，现在需要处理一个生产环境故障。

你向 AI 提出以下需求：

> 帮我排查订单服务响应缓慢的原因，收集相关证据，生成故障分析报告。

不同类型的 AI 系统会如何处理这个需求？

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-code-bg);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon">💬</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>普通大模型</strong></p><span style="font-size:.86em;">根据已有知识告诉你应该检查 CPU、内存、数据库连接池和慢查询。</span><div class="d-caption">提供排查建议，但没有实际排查。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-code-bg);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon">🔧</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>工具调用助理</strong></p><span style="font-size:.86em;">调用监控 API，获取订单服务的 CPU 使用率。</span><div class="d-caption">执行具体操作，但不一定会主动继续排查。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-code-bg);width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon">🔀</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>固定工作流</strong></p><span style="font-size:.86em;">按照预先编写的流程，依次查询 CPU、内存、数据库和日志，再生成报告。</span><div class="d-caption">执行路径主要由开发人员预先定义。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-theme-dark d-dot d-center" style="background:#0d9488;width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon">🧠</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>自主 Agent</strong></p><span style="font-size:.86em;">先检查监控，根据异常指标决定下一步排查方向；发现数据库异常后继续查询慢 SQL，收集证据，最后生成报告。</span><div class="d-caption">根据目标、环境和执行结果动态决定后续行动。</div></div></div></div>
```

这四类系统之间的主要区别，不是使用的大模型有多强，而是**系统如何控制任务的执行过程**。

### 2.2 Agent 的定义

在人工智能领域，Agent 是一个能够感知环境，并通过行动影响环境，以实现特定目标的实体。

Agent 并不是大语言模型出现之后才有的概念。传统人工智能中的游戏机器人、自动驾驶决策系统、智能控制系统，都可以具有 Agent 的特征。

在本课程中，我们主要讨论 LLM-based Agent，即基于大语言模型的智能体。

可以将其理解为：

**一个以目标为驱动，利用模型进行决策，通过工具与环境交互，并根据反馈调整行动的计算机系统。**

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 350 320" width="100%">
    <defs>
      <marker id="arr15" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6" fill="#94a3b8"></path></marker>
    </defs>
    <rect x="104" y="4" width="142" height="35" rx="7" fill="#64748b"></rect>
    <text x="175" y="26" text-anchor="middle" fill="#fff" font-size="13">用户目标 Goal</text>
    <path d="M175 39 V61" stroke="#94a3b8" marker-end="url(#arr15)"></path>
    <rect x="8" y="63" width="334" height="195" rx="13" stroke="#2563eb" stroke-dasharray="5 4" fill="#2563eb" fill-opacity=".035"></rect>
    <text x="24" y="83" fill="#2563eb" font-size="12" font-weight="bold">Agent Runtime</text>

      <rect x="108" y="94" width="134" height="53" rx="8" fill="#2563eb"></rect>
      <text x="175" y="116" fill="#fff" font-size="13" text-anchor="middle" font-weight="bold">感知与观察</text>
      <text x="175" y="133" fill="#fff" opacity=".8" font-size="10" text-anchor="middle">Observation</text>

      <rect x="207" y="166" width="134" height="53" rx="8" fill="#7c3aed"></rect>
      <text x="274" y="188" fill="#fff" font-size="13" text-anchor="middle" font-weight="bold">决策与规划</text>
      <text x="274" y="205" fill="#fff" opacity=".8" font-size="10" text-anchor="middle">Decision</text>

      <rect x="9" y="166" width="134" height="53" rx="8" fill="#0d9488"></rect>
      <text x="76" y="188" fill="#fff" font-size="13" text-anchor="middle" font-weight="bold">工具执行</text>
      <text x="76" y="205" fill="#fff" opacity=".8" font-size="10" text-anchor="middle">Action</text>

    <path d="M242 120 H274 V164 M207 192 H145 M76 166 V120 H106" fill="none" stroke="#94a3b8" stroke-width="1.6" marker-end="url(#arr15)"></path>
    <rect x="107" y="228" width="136" height="22" rx="5" fill="#64748b" fill-opacity=".15"></rect>
    <text x="175" y="243" text-anchor="middle" fill="currentColor" font-size="11">状态 · 权限 · 终止条件</text>
    <path d="M76 219 V275 M274 275 V219" stroke="#94a3b8" stroke-width="1.4" marker-end="url(#arr15)"></path>
    <rect x="8" y="276" width="334" height="40" rx="8" fill="#64748b" fill-opacity=".13" stroke="#64748b" stroke-opacity=".4"></rect>
    <text x="175" y="293" text-anchor="middle" fill="currentColor" font-size="13" font-weight="bold">外部环境 Environment</text>
    <text x="175" y="307" text-anchor="middle" fill="currentColor" font-size="10">数据库 · API · 文件 · 企业业务系统</text>
  </svg><div class="d-caption">典型 Agent 概念架构：观察环境、选择行动、执行工具、获取反馈，再决定是否继续。</div></div>
```

需要注意的是，业界并没有完全统一的 Agent 定义。有些产品将单次工具调用也称为 Agent，有些则强调多步骤自主决策。本课程采用后一种工程视角，便于理解系统架构。

### 2.3 Agent 与大语言模型是什么关系？

这是本节课最重要的知识点之一。

LLM 是模型，Agent 是系统。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 290" width="100%">
    <rect x="4" y="4" width="332" height="282" rx="14" fill="#2563eb" fill-opacity=".035" stroke="#2563eb" stroke-opacity=".6"></rect>
    <text x="170" y="27" text-anchor="middle" fill="#2563eb" font-size="16" font-weight="bold">AI Agent 系统</text>
    <rect x="18" y="42" width="304" height="39" rx="6" fill="#64748b" fill-opacity=".15"></rect>
    <text x="170" y="66" text-anchor="middle" fill="currentColor" font-size="13">控制器 / Agent Harness</text>
    <rect x="18" y="94" width="144" height="77" rx="8" fill="#2563eb"></rect>
    <text x="90" y="121" text-anchor="middle" fill="#fff" font-size="17" font-weight="bold">LLM</text>
    <text x="90" y="142" text-anchor="middle" fill="#dbeafe" font-size="11">理解 · 推理 · 决策建议</text>
    <text x="90" y="156" text-anchor="middle" fill="#dbeafe" font-size="10">模型能力</text>
    <rect x="176" y="94" width="146" height="77" rx="8" fill="#7c3aed" fill-opacity=".12" stroke="#7c3aed" stroke-opacity=".5"></rect>
    <text x="249" y="125" text-anchor="middle" fill="currentColor" font-size="14" font-weight="bold">State / Memory</text>
    <text x="249" y="145" text-anchor="middle" fill="currentColor" font-size="11">状态与历史信息</text>

      <rect x="18" y="184" width="96" height="52" rx="7" fill="#0d9488" fill-opacity=".12" stroke="#0d9488" stroke-opacity=".4"></rect>
      <text x="66" y="205" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">工具系统</text>
      <text x="66" y="221" text-anchor="middle" fill="currentColor" font-size="10">Tools</text>

      <rect x="122" y="184" width="96" height="52" rx="7" fill="#0d9488" fill-opacity=".12" stroke="#0d9488" stroke-opacity=".4"></rect>
      <text x="170" y="205" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">权限控制</text>
      <text x="170" y="221" text-anchor="middle" fill="currentColor" font-size="10">Permissions</text>

      <rect x="226" y="184" width="96" height="52" rx="7" fill="#0d9488" fill-opacity=".12" stroke="#0d9488" stroke-opacity=".4"></rect>
      <text x="274" y="205" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">执行限制</text>
      <text x="274" y="221" text-anchor="middle" fill="currentColor" font-size="10">Limits</text>

    <rect x="18" y="248" width="304" height="26" rx="5" fill="#64748b" fill-opacity=".15"></rect>
    <text x="170" y="265" text-anchor="middle" fill="currentColor" font-size="11">日志 · 评测 · 安全 · 人工审批</text>
  </svg><div class="d-caption">LLM 只是 Agent 系统中的一个组件。图中展示的是典型企业级架构，并非所有组件都是最小 Agent 的必要条件。</div></div>
```

从传统软件开发的角度，可以这样类比：

| Agent 组件 | 传统软件工程类比 |
|---|---|
| LLM | 具有不确定性的决策引擎 |
| Agent Harness | 应用运行时与控制器 |
| Tools | Service、RPC、API |
| State | 任务运行状态 |
| Memory | 可供后续任务使用的历史信息 |
| Policy | 权限及业务规则 |
| Observation | 外部调用返回结果 |
| Evaluation | 自动化测试与质量评估 |
| Trace | 分布式调用链 |

LLM 可以生成行动建议，但真正执行工具、控制权限、维护状态和终止任务的，通常是宿主应用程序。

因此，**开发 Agent 不等于开发大模型，也不等于简单地调用模型 API。**

## 三、Agent 的核心组成

### 3.1 Goal：目标

目标描述的是系统最终应该达到的结果，而不一定指定每一步如何执行。

例如：

- 指令：查询订单服务的 CPU 使用率。
- 目标：排查订单服务响应缓慢的原因，并提供证据。

前者已经明确指定了行动，后者则给系统留下了选择行动路径的空间。

不过，企业 Agent 的目标必须具有明确边界和验收标准，否则系统可能不断执行无关操作，甚至无法判断任务是否完成。

### 3.2 Observation：观察

观察是 Agent 从环境中获取的信息。

假设 Agent 调用了监控系统，得到以下结果：

```json
{
  "service": "order-service",
  "cpu_percent": 25,
  "p95_latency_ms": 3200,
  "database_wait_ms": 2400
}
```

这些数据就是一次观察结果。

Agent 可以利用这些信息判断，下一步更值得检查数据库，而不是继续检查 CPU。

观察不一定来自工具，也可能来自用户反馈、传感器、文件或其他系统。

### 3.3 Decision：决策

决策负责根据目标和当前状态选择下一步行动。

在基于大语言模型的 Agent 中，LLM 经常参与这一步。但并不是所有决策都应该交给模型。

| 决策事项 | 更适合的实现 |
|---|---|
| 理解用户意图 | LLM |
| 判断应该调查哪个方向 | LLM 或规则 |
| 检查用户是否拥有权限 | 确定性程序 |
| 判断是否超过 Token 预算 | 确定性程序 |
| 判断是否允许付款 | 业务规则与人工审批 |
| 整理故障报告 | LLM |

企业级 Agent 应当充分利用传统软件的确定性，而不是把所有问题都变成 Prompt。

### 3.4 Action：行动

行动是 Agent 对环境执行的操作。

行动可以是只读操作，例如查询日志；也可以是改变环境的操作，例如创建工单。

不同的行动具有不同的风险等级。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>只读查询</strong></p><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;">较低风险</span></div><div class="d-caption">查询天气、知识库、监控数据</div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:22%;height:7px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>创建业务记录</strong></p><div style="flex:1;min-width:4px"></div><span style="color:#ca8a04;font-size:.86em;">需要权限校验</span></div><div class="d-caption">创建工单、保存报告</div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#ca8a04;width:48%;height:7px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>修改业务状态</strong></p><div style="flex:1;min-width:4px"></div><span style="color:#ea580c;font-size:.86em;">通常需要审批</span></div><div class="d-caption">修改订单、调整生产配置</div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#ea580c;width:75%;height:7px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><p class="d-p"><strong>高影响操作</strong></p><div style="flex:1;min-width:4px"></div><span style="color:#dc2626;font-size:.86em;">严格控制</span></div><div class="d-caption">付款、删除数据、生产环境变更</div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#dc2626;width:100%;height:7px;border-radius:999px;"></div></div></div><div class="d-caption">示意性风险分级，并非量化安全评分。实际风险还取决于数据敏感度和业务场景。</div></div>
```

Agent 的自主性越高，并不意味着它应该拥有越大的权限。

### 3.5 State：状态

状态用于记录任务当前执行到哪里。

例如：

```json
{
  "goal": "排查订单服务故障",
  "completed_actions": [
    "check_metrics"
  ],
  "observations": {
    "database_wait_ms": 2400
  },
  "steps": 1,
  "status": "running"
}
```

如果没有状态，系统可能无法知道自己已经执行过哪些操作，也无法判断哪些信息还没有获取。

状态和记忆不是完全相同的概念。状态主要描述当前任务的运行情况；持久化记忆可以跨任务、跨会话保存有价值的信息。第六周会详细讲解。

### 3.6 Termination：终止条件

一个 Agent 必须知道什么时候停止。

常见终止条件包括目标完成、达到最大执行步数、超过时间限制、超过成本预算、遇到无法恢复的错误，以及需要人工介入。

没有终止条件的 Agent，类似于没有退出条件的循环程序，可能持续消耗资源。

## 四、Agent 如何运行？

Agent 的典型运行机制可以抽象为一个反馈控制循环。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 370" width="100%">
    <defs>
      <marker id="loop15" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6" fill="#94a3b8"></path></marker>
    </defs>

      <rect x="60" y="3" width="190" height="34" rx="7" fill="#64748b"></rect>
      <text x="155" y="24" fill="#fff" text-anchor="middle" font-size="12" font-weight="bold">接收任务目标</text>
      <path d="M155 37 V50" stroke="#94a3b8" marker-end="url(#loop15)"></path>

      <rect x="60" y="51" width="190" height="34" rx="7" fill="#2563eb"></rect>
      <text x="155" y="72" fill="#fff" text-anchor="middle" font-size="12" font-weight="bold">读取当前状态</text>
      <path d="M155 85 V98" stroke="#94a3b8" marker-end="url(#loop15)"></path>

      <rect x="60" y="99" width="190" height="34" rx="7" fill="#7c3aed"></rect>
      <text x="155" y="120" fill="#fff" text-anchor="middle" font-size="12" font-weight="bold">决定下一步行动</text>
      <path d="M155 133 V146" stroke="#94a3b8" marker-end="url(#loop15)"></path>

      <rect x="60" y="147" width="190" height="34" rx="7" fill="#d97706"></rect>
      <text x="155" y="168" fill="#fff" text-anchor="middle" font-size="12" font-weight="bold">权限与参数校验</text>
      <path d="M155 181 V194" stroke="#94a3b8" marker-end="url(#loop15)"></path>

      <rect x="60" y="195" width="190" height="34" rx="7" fill="#0d9488"></rect>
      <text x="155" y="216" fill="#fff" text-anchor="middle" font-size="12" font-weight="bold">执行工具并获取结果</text>
      <path d="M155 229 V242" stroke="#94a3b8" marker-end="url(#loop15)"></path>

    <rect x="60" y="243" width="190" height="32" rx="7" fill="#64748b" fill-opacity=".15" stroke="#64748b" stroke-opacity=".5"></rect>
    <text x="155" y="263" fill="currentColor" text-anchor="middle" font-size="12">更新任务状态</text>
    <path d="M155 275 V286" stroke="#94a3b8" marker-end="url(#loop15)"></path>
    <path d="M155 287 L231 313 L155 339 L79 313 Z" fill="#d97706" fill-opacity=".12" stroke="#d97706"></path>
    <text x="155" y="317" fill="currentColor" text-anchor="middle" font-size="12">是否应该结束？</text>
    <path d="M231 313 H304 V68 H252" stroke="#94a3b8" stroke-width="1.5" fill="none" marker-end="url(#loop15)"></path>
    <text x="314" y="190" text-anchor="middle" fill="currentColor" font-size="11" transform="rotate(-90 314 190)">否：继续下一轮</text>
    <path d="M155 339 V347" stroke="#94a3b8"></path>
    <rect x="95" y="347" width="120" height="23" rx="5" fill="#15803d"></rect>
    <text x="155" y="362" text-anchor="middle" fill="#fff" font-size="11">是：返回最终结果</text>
  </svg><div class="d-caption">简化的 Agent 控制循环。实际系统还应在行动前检查预算、终止条件和审批状态。</div></div>
```

用伪代码表示：

```python
state = initialize(goal)

while not should_stop(state):

    action = decide(goal, state)

    validate_permissions(action)

    observation = execute(action)

    state = update(state, observation)

return finalize(state)
```

这段代码虽然很短，却体现了大量 Agent 框架背后的核心思想。

后续我们学习 LangGraph 等框架时，你会发现它们提供的许多能力，本质上都是围绕状态、节点、行动、反馈和执行控制展开的。

## 五、交互实验：观察 Agent 如何自主选择行动

下面模拟一个企业故障排查 Agent。

你可以改变故障场景，然后逐步运行 Agent，观察不同环境信息如何影响执行路径。

Agent 动态决策实验台
使用预设数据和确定性规则模拟决策，不连接真实生产系统或 LLM。
选择环境场景

任务目标
排查订单服务响应缓慢的原因

实验中最值得注意的是：用户的任务目标没有变化，但 Agent 根据不同的观察结果选择了不同的工具。

不过，动态分支本身也可以通过传统工作流实现。这个实验用于解释 Agent 的决策机制，而不是证明任何带有条件分支的程序都是自主 Agent。

## 六、企业案例：智能 IT 运维助理

假设公司希望将日常故障排查工作部分自动化。

### 6.1 系统架构

```svg
<svg viewBox="0 0 340 345" width="100%">
    <rect x="80" y="3" width="180" height="34" rx="7" fill="#64748b"></rect>
    <text x="170" y="24" fill="#fff" text-anchor="middle" font-size="13">员工 / 告警平台</text>
    <path d="M170 37 V55" stroke="currentColor" stroke-opacity=".4"></path>
    <rect x="55" y="55" width="230" height="55" rx="8" fill="#2563eb"></rect>
    <text x="170" y="77" fill="#fff" text-anchor="middle" font-size="14" font-weight="bold">IT 运维 Agent</text>
    <text x="170" y="95" fill="#dbeafe" text-anchor="middle" font-size="11">任务理解 · 决策 · 状态管理</text>
    <path d="M170 110 V127" stroke="currentColor" stroke-opacity=".4"></path>
    <rect x="55" y="127" width="230" height="36" rx="7" fill="#0d9488"></rect>
    <text x="170" y="149" fill="#fff" text-anchor="middle" font-size="12">权限网关 / 工具执行层</text>
    <path d="M170 163 V180 H55 V195 M170 180 V195 M170 180 H285 V195" fill="none" stroke="currentColor" stroke-opacity=".4"></path>

      <rect x="3" y="195" width="104" height="49" rx="7" fill="#64748b" fill-opacity=".12" stroke="#64748b" stroke-opacity=".4"></rect>
      <text x="55" y="215" fill="currentColor" text-anchor="middle" font-size="12" font-weight="bold">监控系统</text>
      <text x="55" y="231" fill="currentColor" text-anchor="middle" font-size="10">只读指标</text>

      <rect x="118" y="195" width="104" height="49" rx="7" fill="#64748b" fill-opacity=".12" stroke="#64748b" stroke-opacity=".4"></rect>
      <text x="170" y="215" fill="currentColor" text-anchor="middle" font-size="12" font-weight="bold">日志平台</text>
      <text x="170" y="231" fill="currentColor" text-anchor="middle" font-size="10">只读日志</text>

      <rect x="233" y="195" width="104" height="49" rx="7" fill="#64748b" fill-opacity=".12" stroke="#64748b" stroke-opacity=".4"></rect>
      <text x="285" y="215" fill="currentColor" text-anchor="middle" font-size="12" font-weight="bold">数据库</text>
      <text x="285" y="231" fill="currentColor" text-anchor="middle" font-size="10">只读诊断</text>

    <rect x="3" y="260" width="334" height="34" rx="6" fill="#d97706" fill-opacity=".12" stroke="#d97706" stroke-opacity=".5"></rect>
    <text x="170" y="281" text-anchor="middle" fill="currentColor" font-size="12">人工审批：重启服务 / 修改配置 / 修复操作</text>
    <rect x="3" y="308" width="334" height="33" rx="6" fill="#64748b" fill-opacity=".13"></rect>
    <text x="170" y="329" text-anchor="middle" fill="currentColor" font-size="12">全链路审计 · 执行日志 · 成本预算</text>
  </svg>
```

### 6.2 Agent 应该做什么？

| 操作 | 本期设计 |
|---|---|
| 查询监控指标 | 允许 |
| 查询相关错误日志 | 允许 |
| 分析数据库慢查询 | 允许，只读 |
| 生成故障分析报告 | 允许 |
| 建议修复方案 | 允许 |
| 自动重启生产服务 | 禁止 |
| 修改数据库数据 | 禁止 |
| 调整生产配置 | 禁止 |

为什么不直接让 Agent 自动修复故障？

因为故障诊断本身可能存在误判。自动修复还涉及生产环境权限、业务影响、回滚机制和责任归属。

在企业中，更合理的初始方案通常是先建立只读诊断能力，再根据评测结果逐步开放受控的执行权限。

## 七、什么时候应该使用 Agent？

并不是所有业务需求都适合 Agent。

| 业务需求 | 优先考虑 |
|---|---|
| 计算订单金额 | 普通程序 |
| 每天定时生成固定报表 | 定时任务 |
| 按固定规则完成报销审批 | 传统工作流 |
| 根据知识库回答员工问题 | RAG 问答系统 |
| 根据不同证据动态调查故障 | Agent |
| 在多个业务系统中完成复杂调查 | 受控 Agent |

可以通过下面的决策图进行初步判断。

```svg
<svg viewBox="0 0 340 285" width="100%">
    <rect x="100" y="4" width="140" height="30" rx="6" fill="#64748b"></rect>
    <text x="170" y="23" text-anchor="middle" fill="#fff" font-size="12">一个业务需求</text>
    <path d="M170 34 V49" stroke="currentColor" stroke-opacity=".5"></path>
    <path d="M170 49 L255 81 L170 113 L85 81 Z" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></path>
    <text x="170" y="78" text-anchor="middle" fill="currentColor" font-size="11">执行规则是否</text>
    <text x="170" y="92" text-anchor="middle" fill="currentColor" font-size="11">可以明确预定义？</text>
    <path d="M85 81 H52 V131 M255 81 H285 V131" stroke="currentColor" stroke-opacity=".5" fill="none"></path>
    <text x="58" y="74" fill="currentColor" font-size="10">是</text>
    <text x="275" y="74" fill="currentColor" font-size="10">否</text>
    <rect x="2" y="131" width="102" height="42" rx="6" fill="#0d9488" fill-opacity=".13" stroke="#0d9488"></rect>
    <text x="53" y="148" text-anchor="middle" fill="currentColor" font-size="11">传统程序</text>
    <text x="53" y="162" text-anchor="middle" fill="currentColor" font-size="11">或工作流</text>
    <path d="M285 131 L338 161 L285 191 L232 161 Z" fill="#7c3aed" fill-opacity=".12" stroke="#7c3aed"></path>
    <text x="285" y="158" text-anchor="middle" fill="currentColor" font-size="10">是否需要</text>
    <text x="285" y="171" text-anchor="middle" fill="currentColor" font-size="10">动态行动？</text>
    <path d="M232 161 H170 V216 M285 191 V216" stroke="currentColor" stroke-opacity=".5" fill="none"></path>
    <text x="196" y="154" fill="currentColor" font-size="10">否</text>
    <text x="295" y="205" fill="currentColor" font-size="10">是</text>
    <rect x="116" y="216" width="108" height="43" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
    <text x="170" y="234" text-anchor="middle" fill="currentColor" font-size="11">LLM / RAG</text>
    <text x="170" y="248" text-anchor="middle" fill="currentColor" font-size="10">简单 AI 应用</text>
    <rect x="234" y="216" width="104" height="43" rx="6" fill="#0d9488"></rect>
    <text x="286" y="234" text-anchor="middle" fill="#fff" font-size="12" font-weight="bold">Agent</text>
    <text x="286" y="248" text-anchor="middle" fill="#fff" font-size="10">评估风险与收益</text>
  </svg>
```

选型启发式：优先选择能够满足业务需求的最简单架构。

Agent 的价值主要体现在任务执行路径难以提前完全确定的场景。它的代价则是更高的不确定性、调用成本、延迟和测试难度。

## 八、编程实践：实现一个最小 Agent

本课暂时不使用任何 Agent 框架，也不需要真实大模型。

我们将使用规则模拟决策模块，重点理解 Agent 的系统结构。它是一个教学用的规则型智能体原型，而不是具备通用语言理解能力的 LLM Agent。

```widget
<div class="d-row" style="flex-wrap:wrap;"><div class="d-caption">Python 3.11+ · 标准库 · 无需 API Key</div></div>
```

### 8.1 创建项目

```bash
mkdir day15-agent
cd day15-agent
touch agent.py
```

项目不需要安装第三方依赖。

### 8.2 定义模拟环境

将以下代码写入 `agent.py`：

```python
ENVIRONMENTS = {
    "database": {
        "cpu": 25,
        "db_wait": 2400
    },
    "cpu": {
        "cpu": 96,
        "db_wait": 80
    },
    "normal": {
        "cpu": 22,
        "db_wait": 35
    }
}

def check_metrics(env):
    return dict(env)

def check_database(env):
    return {
        "finding": "数据库存在慢查询"
    }

def check_processes(env):
    return {
        "finding": "应用进程CPU占用过高"
    }

def check_logs(env):
    return {
        "finding": "暂未发现明显异常"
    }
```

这里使用字典模拟外部环境。

真实企业系统中，这些函数可以被替换成监控 API、日志平台 API 和数据库诊断接口。

### 8.3 注册工具

```python
TOOLS = {
    "check_metrics": check_metrics,
    "check_database": check_database,
    "check_processes": check_processes,
    "check_logs": check_logs
}
```

通过字典维护工具注册表，可以避免随着工具数量增加，不断编写大量 `if` 分支。

这也对应上一课留下的架构思考题。

### 8.4 实现决策模块

```python
def decide(state):
    observations = state["observations"]

    if "check_metrics" not in observations:
        return "check_metrics"

    if len(observations) >= 2:
        return "finish"

    metrics = observations["check_metrics"]

    if metrics["db_wait"] > 1000:
        return "check_database"

    if metrics["cpu"] > 85:
        return "check_processes"

    return "check_logs"
```

这个函数是当前 Agent 的决策模块。

第一次运行时，它会选择查询监控指标。第二次运行时，它会根据已经获取的监控数据选择不同的诊断工具。

这里的阈值是教学假设，并非适用于所有生产系统的故障判定标准。

未来我们可以将 `decide()` 替换为真实 LLM 适配器，但执行层仍然需要保留权限控制。

### 8.5 实现 Agent 控制器

```python
def run_agent(env, policy=decide, max_steps=5):
    state = {
        "goal": "排查订单服务故障",
        "observations": {},
        "trace": [],
        "status": "running"
    }

    for step in range(max_steps):
        action = policy(state)

        if action == "finish":
            state["status"] = "completed"
            return state

        if action not in TOOLS:
            state["status"] = "blocked"
            return state

        if action in state["observations"]:
            state["status"] = "repeated_action"
            return state

        try:
            observation = TOOLS[action](env)
        except Exception:
            state["status"] = "tool_error"
            return state

        state["observations"][action] = observation

        state["trace"].append({
            "step": step + 1,
            "action": action,
            "observation": observation
        })

    state["status"] = "step_limit"
    return state
```

这就是今天最重要的一段代码。

它实现了 Agent 的几个关键机制：

- 使用 `policy(state)` 根据当前状态选择行动。
- 使用 `TOOLS` 注册表限制工具执行范围。
- 使用 `observations` 保存执行反馈。
- 使用 `trace` 记录执行过程。
- 使用 `max_steps` 和状态检查限制循环。

注意，当前实现只支持字符串形式的工具名称，没有复杂参数校验，也没有用户级权限认证。这些将在后续课程逐步补充。

### 8.6 添加程序入口

```python
import json

if __name__ == "__main__":
    for name, env in ENVIRONMENTS.items():
        print(f"\n场景：{name}")

        result = run_agent(env)

        print(json.dumps(
            result,
            ensure_ascii=False,
            indent=2
        ))
```

执行：

```bash
python3 agent.py
```

数据库异常场景的预期结果：

```json
{
  "goal": "排查订单服务故障",
  "observations": {
    "check_metrics": {
      "cpu": 25,
      "db_wait": 2400
    },
    "check_database": {
      "finding": "数据库存在慢查询"
    }
  },
  "trace": [
    {
      "step": 1,
      "action": "check_metrics",
      "observation": {
        "cpu": 25,
        "db_wait": 2400
      }
    },
    {
      "step": 2,
      "action": "check_database",
      "observation": {
        "finding": "数据库存在慢查询"
      }
    }
  ],
  "status": "completed"
}
```

这里的 `completed` 表示教学程序完成了预设的调查流程，不代表已经证明真实故障根因。

## 九、自动化测试

创建 `test_agent.py`：

```python
import unittest

from agent import ENVIRONMENTS, run_agent

class AgentTests(unittest.TestCase):

    def test_database(self):
        result = run_agent(
            ENVIRONMENTS["database"]
        )
        self.assertEqual(
            result["status"], "completed"
        )
        self.assertIn(
            "check_database",
            result["observations"]
        )

    def test_cpu(self):
        result = run_agent(
            ENVIRONMENTS["cpu"]
        )
        self.assertIn(
            "check_processes",
            result["observations"]
        )

    def test_normal(self):
        result = run_agent(
            ENVIRONMENTS["normal"]
        )
        self.assertIn(
            "check_logs",
            result["observations"]
        )

    def test_permission(self):
        result = run_agent(
            ENVIRONMENTS["normal"],
            policy=lambda state: "restart_service"
        )
        self.assertEqual(
            result["status"], "blocked"
        )

    def test_step_limit(self):
        result = run_agent(
            ENVIRONMENTS["database"],
            max_steps=1
        )
        self.assertEqual(
            result["status"], "step_limit"
        )

    def test_repeated_action(self):
        result = run_agent(
            ENVIRONMENTS["normal"],
            policy=lambda state: "check_metrics"
        )
        self.assertEqual(
            result["status"], "repeated_action"
        )

if __name__ == "__main__":
    unittest.main()
```

运行测试：

```bash
python3 -m unittest -v test_agent.py
```

| 测试项 | 预期结果 |
|---|---|
| 数据库异常 | 选择数据库诊断工具 |
| CPU 异常 | 选择进程诊断工具 |
| 正常指标 | 选择日志查询工具 |
| 未授权工具 | 拒绝执行 |
| 最大步数限制 | 停止执行 |
| 重复行动 | 停止执行 |

本次没有实际执行上述六项测试，因此这里展示的是预期结果，不是实测通过报告。

## 十、距离企业级 Agent 还有多远？

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">任务目标</span></div><div class="d-caption">原型已包含</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">状态感知</span></div><div class="d-caption">原型已包含</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">动态行动选择</span></div><div class="d-caption">原型已包含</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">工具注册表</span></div><div class="d-caption">原型已包含</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">执行步数限制</span></div><div class="d-caption">原型已包含</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">基础执行记录</span></div><div class="d-caption">原型已包含</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">◌</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">真实 LLM 决策</span></div><div class="d-caption">后续学习</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">◌</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">持久化状态与记忆</span></div><div class="d-caption">后续学习</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">◌</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">用户身份认证与 RBAC</span></div><div class="d-caption">后续学习</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">◌</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">人工审批与恢复执行</span></div><div class="d-caption">后续学习</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">◌</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">生产级评测与监控</span></div><div class="d-caption">后续学习</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">◌</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">成本预算与部署</span></div><div class="d-caption">后续学习</div></div></div>
```

不必急着一次性实现所有功能。后续十周的课程，就是将这个最小原型逐步演进成可供企业使用的 Agent 系统。

## 十一、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第15课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/4 必做</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **运行 Agent 原型（必做）**
      <div class="d-caption">三个模拟场景分别选择不同的诊断工具，并保存运行输出。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **完成自动化测试（必做）**
      <div class="d-caption">六项 unittest 测试全部通过，并提交实际测试结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **扩展新的故障场景（必做）**
      <div class="d-caption">新增内存异常场景及 check_memory 工具，不破坏原有测试。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **绘制自己的 Agent 架构图（必做）**
      <div class="d-caption">至少包含目标、决策、工具、状态、观察和终止条件。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **实现人工审批机制（选做）**
      <div class="d-caption">遇到 restart_service 时进入待审批状态，不实际执行重启。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **设计模型适配接口（选做）**
      <div class="d-caption">允许替换规则决策模块，但不改变工具执行和权限控制层。</div>
    </span></label><div class="d-caption">这是自我验收清单，尚未收到或批改你的本课作业。</div></div>
```

另外，请思考一个架构问题：如果某个任务的执行路径已经完全确定，使用 Agent 替代传统工作流，究竟会带来什么额外收益？又会增加哪些风险？

## 十二、参考资料

| 资料 | 推荐阅读内容 |
|---|---|
| [Anthropic — Building Effective Agents](https://www.anthropic.com/research/building-effective-agents) | 工作流与 Agent 的区别 |
| [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629) | 推理、行动与环境反馈 |
| [OpenAI — A Practical Guide to Building Agents](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-agents/) | Agent 组件、编排与安全边界 |
| [Python 3.11 unittest](https://docs.python.org/3.11/library/unittest.html) | 自动化单元测试 |

其中 Anthropic 的文章发表于2024年12月19日，ReAct 论文最初发布于2022年。本课主要讲解相对稳定的架构原理，没有引入易变化的模型 SDK。上述资料为参考阅读入口，本次未实时核验网页内容。

## 十四、课后自测

```widget
<div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第15课知识测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5</div></div>
```

提交并查看答案解析

---
