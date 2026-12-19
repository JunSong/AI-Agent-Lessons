---
lesson: 39
week: 6
day: 4
title: "会话状态：Agent 如何知道自己执行到了哪一步？"
duration: "70分钟"
license: CC-BY-NC-SA-4.0
---
# 第 39 课：会话状态：Agent 如何知道自己执行到了哪一步？
```widget
<div class="d-row" style=""><span style="font-size:.86em;">课程推送进度</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>39 / 84</strong></p></div>
```

46.43% · 课程推送进度不代表实际学习完成度

上一课，我们学习了上下文压缩，解决了 Agent 长时间执行任务时上下文不断膨胀的问题。

今天，我们来解决另一个更加重要的工程问题：假设 Agent 正在执行一项包含20个步骤的任务，执行到第12步时，服务器突然重启了。重新启动之后，Agent 怎么知道前11步已经完成？怎么判断第12步是否需要重新执行？如何避免重复操作？

对于企业级 Agent，这些问题不能单纯依赖大语言模型解决，而需要一套可靠的状态管理机制。

## 01. 学习目标

- 理解 Session、Thread、Run、Turn、Task State、Checkpoint 的含义、关系及设计目的。
- 掌握会话状态与聊天历史、长期记忆、业务状态之间的区别，以及状态持久化、任务恢复和幂等性的基本原理。
- 使用 Python 和 SQLite 实现一个支持状态持久化、断点恢复、事务保护的最小任务执行器。

| 学习环节 | 时间 |
|---|---|
| 基础概念 | 15分钟 |
| 状态管理底层原理 | 15分钟 |
| 企业案例与架构 | 10分钟 |
| 编程实践 | 25分钟 |
| 自测与复盘 | 5分钟 |

---

## 02. 为什么 Agent 需要会话状态？

### 2.1 从传统软件开发说起

作为一名软件开发者，你应该接触过订单状态机。

一个订单从创建到完成，可能经历以下状态：

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 270" width="100%">

      <rect x="96" y="8" width="148" height="40" rx="7" fill="#3b82f615" stroke="#3b82f6"></rect>
      <text x="170" y="33" font-size="13" text-anchor="middle" fill="currentColor">待支付</text>

        <path d="M170 48 v26 m-5 -6 l5 6 l5 -6" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>

      <rect x="96" y="76" width="148" height="40" rx="7" fill="#3b82f615" stroke="#3b82f6"></rect>
      <text x="170" y="101" font-size="13" text-anchor="middle" fill="currentColor">已支付</text>

        <path d="M170 116 v26 m-5 -6 l5 6 l5 -6" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>

      <rect x="96" y="144" width="148" height="40" rx="7" fill="#3b82f615" stroke="#3b82f6"></rect>
      <text x="170" y="169" font-size="13" text-anchor="middle" fill="currentColor">配送中</text>

        <path d="M170 184 v26 m-5 -6 l5 6 l5 -6" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>

      <rect x="96" y="212" width="148" height="40" rx="7" fill="#16a34a18" stroke="#16a34a"></rect>
      <text x="170" y="237" font-size="13" text-anchor="middle" fill="currentColor">已完成</text>

    <text x="184" y="64" font-size="10" fill="currentColor">支付成功</text>
    <text x="184" y="132" font-size="10" fill="currentColor">开始配送</text>
    <text x="184" y="200" font-size="10" fill="currentColor">确认收货</text>
  </svg><div class="d-caption">传统订单系统通过明确的状态和状态转换规则维护业务连续性。</div></div>
```

服务器重启后，订单不会重新变成待支付，因为订单状态已经保存到了数据库。

Agent 也需要类似的机制。但 Agent 的复杂之处在于，它的执行路径不一定完全由开发人员提前定义。

例如，一个企业研发 Agent 可能需要：

1. 分析用户需求。
2. 阅读项目代码。
3. 制定修改方案。
4. 调用工具修改代码。
5. 执行测试。
6. 根据测试结果决定继续修复还是结束任务。

其中第5步和第6步可能反复执行多次。

这意味着 Agent 不仅需要保存当前状态，还需要记录执行过程、工具调用结果、任务目标以及尚未完成的工作。

### 2.2 无状态 Agent 与有状态 Agent

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>无状态 Agent</strong>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">用户请求 A</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">模型处理</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">返回结果</div>
      <hr class="d-divider"/>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">用户请求 B</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">重新处理</div>
      <div class="d-caption">服务端不维护前一次任务状态；客户端仍可重新提供历史。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>有状态 Agent</strong>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">用户请求 A</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">Agent Runtime</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↕️</span></div>
      <div class="d-box d-border d-center" style="background:#16a34a12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        <span class="d-icon" style="color:#16a34a;">🗄️</span>
        持久化状态
      </div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↕️</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">继续执行请求 B</div>
      <div class="d-caption">根据已保存的任务状态恢复工作。</div>
    </div>
  </div></div>
```

大语言模型的一次推理通常不会自动维护你的企业业务状态。即使模型服务商提供会话管理能力，你自己的业务系统仍然需要管理任务执行状态。

---

## 03. 六个必须理解的核心概念

### 3.1 Session：会话

Session 通常代表用户与 Agent 交互的一个逻辑会话。

例如，用户打开企业研发助手，开始讨论订单退款模块的开发任务，应用程序可以为这次交互创建一个 `session_id`。

Session 可以关联用户身份、会话配置、创建时间、最近活动时间和多个任务。

### 3.2 Thread：对话线程

Thread 通常用于组织一系列相关消息，使它们形成连续的讨论。

例如，一个用户可能同时拥有三个线程：退款功能开发、数据库性能优化、生产故障排查。

Session 与 Thread 的定义在不同框架中并不完全一致。有些系统直接将两者视为同一个概念。本课程将 Session 定义为交互容器，将 Thread 定义为具体的讨论线程。

### 3.3 Turn：交互轮次

Turn 表示一次逻辑交互轮次。

用户提出一个请求，Agent 可能在这次交互中进行多次模型推理、调用多个工具，最终给出回答。

因此，一次 Turn 不一定只包含一次模型 API 调用。

### 3.4 Run：执行实例

Run 表示一次具体的 Agent 执行过程。

例如，用户要求 Agent 执行退款功能开发任务。第一次执行因为服务器故障而中断，随后系统重新启动执行过程。

在本课程采用的设计中，这两次执行可以使用不同的 `run_id`，但仍然关联同一个 `task_id`。

### 3.5 Task State：任务状态

Task State 表示任务目前的实际执行情况。

```json
{
  "task_id": "refund-001",
  "status": "running",
  "current_step": 3,
  "completed_steps": [
    "analyze_requirements",
    "read_source",
    "design_solution"
  ],
  "pending_steps": [
    "modify_code",
    "run_tests"
  ],
  "version": 4
}
```

它是应用程序进行任务恢复、状态判断和执行控制的重要依据。

### 3.6 Checkpoint：检查点

Checkpoint 是任务执行过程中某个时刻的可恢复状态记录。

例如，Agent 完成代码分析后保存一次检查点，完成代码修改后再保存一次检查点。

服务器发生故障时，可以从最近一个有效检查点恢复，而不必重新执行整个任务。

### 3.7 六个概念之间的关系

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 350 360" width="100%">
    <rect x="100" y="8" width="150" height="40" rx="6" fill="#8b5cf618" stroke="#8b5cf6"></rect>
    <text x="175" y="25" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Session</text>
    <text x="175" y="39" font-size="10" text-anchor="middle" fill="currentColor">用户交互容器</text>
    <path d="M175 48 V61 H85 V74 M175 61 H265 V74" stroke="#94a3b8" fill="none"></path>

      <rect x="13" y="74" width="144" height="40" rx="6" fill="#3b82f615" stroke="#3b82f6"></rect>
      <text x="85" y="90" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">Thread 1</text>
      <text x="85" y="104" font-size="10" text-anchor="middle" fill="currentColor">退款功能</text>

      <rect x="193" y="74" width="144" height="40" rx="6" fill="#3b82f615" stroke="#3b82f6"></rect>
      <text x="265" y="90" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">Thread 2</text>
      <text x="265" y="104" font-size="10" text-anchor="middle" fill="currentColor">故障排查</text>

    <path d="M85 114 V138 M265 114 V138" stroke="#94a3b8"></path>

      <rect x="13" y="138" width="144" height="34" rx="6" stroke="#64748b" fill="#64748b10"></rect>
      <text x="85" y="159" font-size="12" text-anchor="middle" fill="currentColor">Turn 1</text>

      <rect x="193" y="138" width="144" height="34" rx="6" stroke="#64748b" fill="#64748b10"></rect>
      <text x="265" y="159" font-size="12" text-anchor="middle" fill="currentColor">Turn 2</text>

    <path d="M85 172 V190 H175 V204" stroke="#94a3b8" fill="none"></path>
    <rect x="100" y="204" width="150" height="36" rx="6" fill="#d9770615" stroke="#d97706"></rect>
    <text x="175" y="226" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Run</text>
    <path d="M175 240 V260 H85 V274 M175 260 H265 V274" stroke="#94a3b8" fill="none"></path>
    <rect x="13" y="274" width="144" height="45" rx="6" fill="#16a34a12" stroke="#16a34a"></rect>
    <text x="85" y="292" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">Task State</text>
    <text x="85" y="307" font-size="10" text-anchor="middle" fill="currentColor">当前任务状态</text>
    <rect x="193" y="274" width="144" height="45" rx="6" fill="#0891b212" stroke="#0891b2"></rect>
    <text x="265" y="292" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">Checkpoint</text>
    <text x="265" y="307" font-size="10" text-anchor="middle" fill="currentColor">可恢复状态记录</text>
    <path d="M157 296 H193" stroke="#94a3b8" stroke-dasharray="4 3"></path>
    <text x="175" y="345" text-anchor="middle" font-size="10" fill="currentColor">Task State 可跨多个 Run 持续存在</text>
  </svg><div class="d-caption">本课程采用的概念模型，并非所有 Agent 框架统一遵循的数据结构。</div></div>
```

| 概念 | 解决的问题 |
|---|---|
| Session | 用户处于哪个交互会话？ |
| Thread | 当前正在讨论哪个主题？ |
| Turn | 这是哪一次用户交互？ |
| Run | 这是哪一次具体执行？ |
| Task State | 任务已经执行到哪里？ |
| Checkpoint | 发生故障后从哪里恢复？ |

---

## 04. 会话状态与记忆有什么区别？

这是第六周最容易混淆的知识点。

| 类型 | 示例 | 主要用途 |
|---|---|---|
| 聊天历史 | 用户与 Agent 的对话记录 | 恢复讨论背景 |
| 短期记忆 | 最近几轮相关信息 | 支持当前推理 |
| 长期记忆 | 用户偏好、历史经验 | 跨会话复用 |
| 上下文摘要 | 较早历史的压缩内容 | 控制 Token 消耗 |
| 任务状态 | 当前步骤、执行结果 | 控制任务执行 |
| 业务状态 | 订单是否退款、工单是否关闭 | 表示真实业务事实 |
| 检查点 | 某次保存的可恢复状态 | 故障恢复 |

假设 Agent 在聊天记录中说：

> 我已经完成退款操作。

这句话不能证明退款真的成功了。

系统应该通过支付系统返回的交易结果确认业务状态，然后更新任务状态。

**模型输出是信息或行动建议，不是业务事实的权威来源。**

在企业系统中，数据库、业务 API 和经过验证的工具执行结果，才应该承担相应事实的确认责任。

---

## 05. Agent 状态机如何运行？

### 5.1 常见的任务生命周期

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 350 340" width="100%">

      <rect x="110" y="10" width="130" height="46" rx="7" fill="#64748b15" stroke="#64748b"></rect>
      <text x="175" y="28" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">CREATED</text>
      <text x="175" y="44" font-size="10" text-anchor="middle" fill="currentColor">已创建</text>

      <rect x="110" y="90" width="130" height="46" rx="7" fill="#2563eb15" stroke="#2563eb"></rect>
      <text x="175" y="108" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">RUNNING</text>
      <text x="175" y="124" font-size="10" text-anchor="middle" fill="currentColor">执行中</text>

      <rect x="5" y="180" width="130" height="46" rx="7" fill="#d9770615" stroke="#d97706"></rect>
      <text x="70" y="198" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">WAITING</text>
      <text x="70" y="214" font-size="10" text-anchor="middle" fill="currentColor">等待输入或审批</text>

      <rect x="215" y="180" width="130" height="46" rx="7" fill="#dc262615" stroke="#dc2626"></rect>
      <text x="280" y="198" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">FAILED</text>
      <text x="280" y="214" font-size="10" text-anchor="middle" fill="currentColor">执行失败</text>

      <rect x="110" y="278" width="130" height="46" rx="7" fill="#16a34a15" stroke="#16a34a"></rect>
      <text x="175" y="296" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">SUCCEEDED</text>
      <text x="175" y="312" font-size="10" text-anchor="middle" fill="currentColor">执行成功</text>

    <g stroke="#94a3b8" stroke-width="1.5" fill="none">
      <path d="M175 56 V90 m-4 -6 l4 6 l4 -6"></path>
      <path d="M130 136 L70 180 m2 -7 l-2 7 l8 -1"></path>
      <path d="M220 136 L280 180 m-8 -1 l8 1 l-2 -7"></path>
      <path d="M35 180 V112 H110 m-6 -4 l6 4 l-6 4"></path>
      <path d="M315 180 V112 H240 m6 -4 l-6 4 l6 4"></path>
      <path d="M175 136 V278 m-4 -6 l4 6 l4 -6"></path>
    </g>
    <text x="184" y="77" font-size="10" fill="currentColor">启动</text>
    <text x="20" y="104" font-size="10" fill="currentColor">恢复</text>
    <text x="292" y="104" font-size="10" fill="currentColor">重试</text>
    <text x="184" y="252" font-size="10" fill="currentColor">全部完成</text>
  </svg><div class="d-caption">简化状态机。生产系统通常还需要取消、超时、部分完成等状态。</div></div>
```

状态机的意义在于限制非法的状态转换。

例如，已经成功完成的任务，不应该因为某个重复请求而自动重新执行全部操作。

### 5.2 状态转换实验

交互实验：任务状态机
点击操作，观察合法状态转换与终止状态。

```widget
<div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 4);"><div class="d-caption">当前任务状态</div><div class="d-title" style="font-size:1.55em"></div></div>
```

---

状态转换历史

```widget
<div class="d-row" style="flex-wrap:wrap;gap:calc(var(--d-unit)*1);"></div>
```

重新实验

注意，实际的状态转换应该由应用程序校验，而不是允许模型随意修改数据库中的状态字段。

---

## 06. 底层原理：状态如何持久化？

### 6.1 内存状态与持久化状态

假设我们编写了以下代码：

```python
task_state = {
    "current_step": 3,
    "status": "running"
}
```

这个字典保存在进程内存中。

程序正常运行时，可以读取和修改它。但如果进程退出、容器重启或者服务器发生故障，字典就会消失。

因此，我们需要将任务状态保存到持久化存储。

| 存储方式 | 适用场景 | 局限性 |
|---|---|---|
| Python 字典 | 原型开发 | 进程退出后丢失 |
| JSON 文件 | 单机小型实验 | 并发更新和事务管理较弱 |
| SQLite | 本地 Agent、单机服务 | 高并发写入能力有限 |
| PostgreSQL | 多用户企业系统 | 需要数据库运维 |
| Redis | 缓存、锁、临时状态 | 持久性取决于配置与部署 |
| 事件日志 | 审计、状态重建 | 实现复杂度较高 |

今天我们使用 SQLite，因为它无需部署额外服务，又能帮助你理解数据库事务和任务状态恢复。

### 6.2 Snapshot 与 Event Sourcing

状态持久化有两种具有代表性的设计思路。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>状态快照 Snapshot</strong>

        <div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;font-weight:600;">状态 V1</span>
          <div class="d-caption">已创建</div>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div>

        <div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;font-weight:600;">状态 V2</span>
          <div class="d-caption">已完成步骤1</div>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div>

        <div class="d-box" style="background:#16a34a15;border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;font-weight:600;">状态 V3</span>
          <div class="d-caption">已完成步骤2</div>
        </div>

      <div class="d-caption">读取最新快照即可获得当前状态。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>事件溯源 Event Sourcing</strong>

        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">TaskCreated</span></div>

        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Step1Completed</span></div>

        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Step2Completed</span></div>

      <div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;">↓</span></div>
      <div class="d-box d-center" style="background:#3b82f615;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        <strong>重放事件</strong>
        <div class="d-caption">重建当前状态</div>
      </div>
      <div class="d-caption">事件序列作为状态的权威记录。</div>
    </div>
  </div></div>
```

Snapshot 实现简单，读取效率高。Event Sourcing 能够提供更完整的历史记录，但需要处理事件版本、重放逻辑和一致性问题。

企业系统也可以同时维护当前状态快照和审计事件日志。需要注意的是，保存审计日志并不自动意味着系统已经实现了完整的 Event Sourcing。

---

## 07. 最关键的难题：如何避免重复执行？

### 7.1 一个容易造成生产事故的场景

假设一个客服 Agent 获得授权后，需要为客户退款500元。

执行过程如下：

```svg
<svg viewBox="0 0 350 295" width="100%">

      <rect x="5" y="8" width="100" height="32" rx="5" stroke="#94a3b8" fill="#64748b12"></rect>
      <text x="55" y="28" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">Agent</text>
      <path d="M55 40 V282" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="125" y="8" width="100" height="32" rx="5" stroke="#94a3b8" fill="#64748b12"></rect>
      <text x="175" y="28" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">支付系统</text>
      <path d="M175 40 V282" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="245" y="8" width="100" height="32" rx="5" stroke="#94a3b8" fill="#64748b12"></rect>
      <text x="295" y="28" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">状态数据库</text>
      <path d="M295 40 V282" stroke="#94a3b8" stroke-dasharray="4 4"></path>

    <path d="M55 72 H175 l-6 -4 m6 4 l-6 4" stroke="#3b82f6" fill="none"></path>
    <text x="115" y="64" font-size="10" text-anchor="middle" fill="currentColor">请求退款500元</text>
    <path d="M175 110 H55 l6 -4 m-6 4 l6 4" stroke="#16a34a" fill="none"></path>
    <text x="115" y="102" font-size="10" text-anchor="middle" fill="currentColor">退款成功</text>
    <rect x="12" y="133" width="326" height="40" rx="5" fill="#dc262612" stroke="#dc2626"></rect>
    <text x="175" y="149" text-anchor="middle" font-size="11" fill="#dc2626" font-weight="bold">服务器崩溃</text>
    <text x="175" y="163" text-anchor="middle" font-size="10" fill="currentColor">退款成功，但任务状态尚未更新</text>
    <path d="M55 201 H295 l-6 -4 m6 4 l-6 4" stroke="#64748b" fill="none"></path>
    <text x="175" y="193" font-size="10" text-anchor="middle" fill="currentColor">重启后读取任务状态</text>
    <path d="M295 231 H55 l6 -4 m-6 4 l6 4" stroke="#64748b" fill="none"></path>
    <text x="175" y="223" font-size="10" text-anchor="middle" fill="currentColor">状态显示：尚未完成退款</text>
    <path d="M55 268 H175 l-6 -4 m6 4 l-6 4" stroke="#dc2626" stroke-width="2" fill="none"></path>
    <text x="115" y="260" font-size="10" text-anchor="middle" fill="#dc2626">可能重复退款</text>
  </svg>
```

这个问题的本质是：外部业务操作与本地状态更新不一定属于同一个原子事务。

如果只是把 Agent 的状态保存到数据库，仍然无法彻底解决这个问题。

### 7.2 幂等性 Idempotency

幂等性的核心思想是：对同一个逻辑业务操作进行重复请求，不应该重复产生业务副作用。

例如，为退款操作生成一个稳定的操作标识：

```text
refund:order-10086:request-001
```

第一次执行时，支付系统记录这个标识及退款结果。后续收到同一个标识时，返回已有结果，而不是再次退款。

这个标识通常被称为 Idempotency Key（幂等键）。

需要特别注意：

- 幂等键应该对应逻辑业务操作，而不是每次重试重新生成。
- 下游业务服务必须真正支持幂等机制。
- 本地数据库记录不能单独保证外部 API 的副作用不会重复发生。
- 对于结果不明确的高风险操作，应该先查询真实业务状态，必要时交由人工确认。

### 7.3 交互实验：模拟服务器崩溃

退款任务故障模拟器

- 模拟支付系统支持稳定幂等键

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">实际累计退款金额</div>
      <div class="d-title" style="font-size:1.55em">¥</div>
    </div><div class="d-grid-item">
      <div class="d-caption">业务操作目标</div>
      <div class="d-title" style="font-size:1.55em">¥500</div>
    </div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">○</span><span style=""></span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">○</span><span style=""></span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">○</span><span style=""></span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">○</span><span style=""></span></div>
```

重置实验
教学模拟，不涉及真实支付操作。

幂等性是企业 Agent 从聊天助手走向业务执行系统时必须掌握的工程能力。

---

## 08. 企业级 Agent 状态管理架构

```svg
<svg viewBox="0 0 350 435" width="100%">
    <rect x="85" y="8" width="180" height="34" rx="6" fill="#64748b12" stroke="#94a3b8"></rect>
    <text x="175" y="29" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">用户 / 企业业务系统</text>
    <path d="M175 42 V62" stroke="#94a3b8"></path>
    <rect x="85" y="62" width="180" height="38" rx="6" fill="#3b82f615" stroke="#3b82f6"></rect>
    <text x="175" y="85" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Session Manager</text>
    <path d="M175 100 V120" stroke="#94a3b8"></path>
    <rect x="55" y="120" width="240" height="42" rx="6" fill="#8b5cf615" stroke="#8b5cf6"></rect>
    <text x="175" y="138" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Agent Runtime</text>
    <text x="175" y="153" font-size="10" text-anchor="middle" fill="currentColor">执行循环与状态转换</text>
    <path d="M175 162 V182 H85 V200 M175 182 H265 V200" stroke="#94a3b8" fill="none"></path>
    <rect x="10" y="200" width="150" height="46" rx="6" fill="#16a34a12" stroke="#16a34a"></rect>
    <text x="85" y="219" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">State Manager</text>
    <text x="85" y="234" font-size="10" text-anchor="middle" fill="currentColor">任务状态与检查点</text>
    <rect x="190" y="200" width="150" height="46" rx="6" fill="#d9770615" stroke="#d97706"></rect>
    <text x="265" y="219" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Tool Executor</text>
    <text x="265" y="234" font-size="10" text-anchor="middle" fill="currentColor">权限检查与幂等控制</text>
    <path d="M85 246 V270 M265 246 V270" stroke="#94a3b8"></path>
    <rect x="10" y="270" width="150" height="70" rx="6" fill="#16a34a08" stroke="#16a34a"></rect>
    <text x="85" y="288" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">State Store</text>
    <text x="85" y="306" font-size="10" text-anchor="middle" fill="currentColor">任务快照 / 版本</text>
    <text x="85" y="322" font-size="10" text-anchor="middle" fill="currentColor">执行记录 / 检查点</text>
    <rect x="190" y="270" width="150" height="70" rx="6" fill="#d9770608" stroke="#d97706"></rect>
    <text x="265" y="288" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Business Services</text>
    <text x="265" y="306" font-size="10" text-anchor="middle" fill="currentColor">工单 / 订单 / 审批</text>
    <text x="265" y="322" font-size="10" text-anchor="middle" fill="currentColor">真实业务状态</text>
    <path d="M85 340 V360 H265 V340 M175 360 V380" stroke="#94a3b8" fill="none"></path>
    <rect x="65" y="380" width="220" height="42" rx="6" fill="#0891b212" stroke="#0891b2"></rect>
    <text x="175" y="398" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Trace &amp; Audit</text>
    <text x="175" y="413" font-size="10" text-anchor="middle" fill="currentColor">执行追踪、审计、故障排查</text>
  </svg>
```

这里需要建立一个架构认知：Session Manager、State Manager 和 Context Manager 是三个不同的职责模块。

| 模块 | 核心职责 |
|---|---|
| Session Manager | 管理交互会话及其归属 |
| State Manager | 管理任务执行状态及恢复 |
| Context Manager | 决定哪些信息进入模型 |
| Memory Manager | 管理跨时间的信息存储与检索 |
| Tool Executor | 执行经过授权的工具操作 |
| Agent Runtime | 协调上述模块完成任务 |

它们可以在早期项目中合并实现，但随着企业系统复杂度增加，通常需要逐步分离职责。

---

## 09. 企业案例：研发工单处理 Agent

假设我们要开发一个企业内部研发工单助手。

用户提出需求：

> 帮我分析工单 BUG-1024，整理问题原因和修复建议，并生成报告。

Agent 需要执行四个步骤。

- **读取工单** 获取工单标题、描述、日志及当前状态。

- **分析问题** 使用模型分析工单内容，生成原因假设。

- **生成修复建议** 整理可能的解决方案与风险。

- **保存分析报告** 持久化报告并更新任务执行状态。

这个 Agent 可以读取经过授权的工单、生成分析建议、保存内部分析报告。

它不能自行获得额外系统权限，也不能未经授权关闭工单、修改生产代码或部署服务。

如果模型无法确认问题原因，应该明确标记为假设，而不是把推测写成已经验证的结论。

---

## 10. 编程实践：实现可恢复的任务执行器

### 10.1 技术选型

| 项目 | 选择 |
|---|---|
| 编程语言 | Python 3.11+ |
| 状态存储 | SQLite |
| 第三方依赖 | 无 |
| 模型调用 | Mock |
| API Key | 不需要 |
| 实践目标 | 持久化、检查点、断点恢复 |

本课暂时使用确定性的 Mock 工具，不引入真实模型 SDK。重点是理解状态管理，而不是模型生成能力。

项目结构：

```text
day39/
├── agent.py
├── test_agent.py
└── agent.db
```

其中 `agent.db` 会在程序运行时自动创建。

### 10.2 数据库设计

```svg
<svg viewBox="0 0 350 300" width="100%">
    <rect x="10" y="10" width="158" height="200" rx="6" stroke="#3b82f6" fill="none"></rect>
    <rect x="10" y="10" width="158" height="34" rx="6" fill="#3b82f620"></rect>
    <text x="89" y="31" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">tasks</text>

      <text x="20" y="65" font-size="11" fill="currentColor">PK  task_id</text>
      <path d="M10 75 H168" stroke="#94a3b8" opacity=".25"></path>

      <text x="20" y="94" font-size="11" fill="currentColor">status</text>
      <path d="M10 104 H168" stroke="#94a3b8" opacity=".25"></path>

      <text x="20" y="123" font-size="11" fill="currentColor">next_step</text>
      <path d="M10 133 H168" stroke="#94a3b8" opacity=".25"></path>

      <text x="20" y="152" font-size="11" fill="currentColor">version</text>
      <path d="M10 162 H168" stroke="#94a3b8" opacity=".25"></path>

      <text x="20" y="181" font-size="11" fill="currentColor">updated_at</text>
      <path d="M10 191 H168" stroke="#94a3b8" opacity=".25"></path>

    <rect x="190" y="10" width="150" height="230" rx="6" stroke="#16a34a" fill="none"></rect>
    <rect x="190" y="10" width="150" height="34" rx="6" fill="#16a34a20"></rect>
    <text x="265" y="31" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">step_results</text>

      <text x="200" y="65" font-size="11" fill="currentColor">FK  task_id</text>
      <path d="M190 75 H340" stroke="#94a3b8" opacity=".25"></path>

      <text x="200" y="94" font-size="11" fill="currentColor">PK  step_index *</text>
      <path d="M190 104 H340" stroke="#94a3b8" opacity=".25"></path>

      <text x="200" y="123" font-size="11" fill="currentColor">step_name</text>
      <path d="M190 133 H340" stroke="#94a3b8" opacity=".25"></path>

      <text x="200" y="152" font-size="11" fill="currentColor">result_json</text>
      <path d="M190 162 H340" stroke="#94a3b8" opacity=".25"></path>

      <text x="200" y="181" font-size="11" fill="currentColor">created_at</text>
      <path d="M190 191 H340" stroke="#94a3b8" opacity=".25"></path>

    <path d="M168 61 H190" stroke="#94a3b8" stroke-width="1.5"></path>
    <text x="175" y="53" font-size="9" fill="currentColor">1</text>
    <text x="180" y="76" font-size="9" fill="currentColor">N</text>
    <text x="265" y="221" font-size="9" text-anchor="middle" fill="currentColor">* task_id + step_index 联合主键</text>
    <text x="175" y="270" font-size="11" text-anchor="middle" fill="currentColor">每个任务拥有多个步骤执行记录</text>
  </svg>
```

`tasks` 保存任务的最新状态，`step_results` 保存已提交的步骤结果。

两张表在同一个数据库事务中更新，可以避免步骤结果已经写入，但任务进度没有更新的本地数据不一致问题。

### 10.3 实现任务执行器

创建 `agent.py`。

```python
import argparse
import json
import sqlite3

from contextlib import contextmanager

STEPS = (
    "read_ticket",
    "analyze_ticket",
    "generate_suggestion",
    "save_report",
)

class TaskStore:

    def __init__(self, path="agent.db"):
        self.path = path

        with self.transaction() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    task_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    next_step INTEGER NOT NULL DEFAULT 0,
                    version INTEGER NOT NULL DEFAULT 0,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

            db.execute("""
                CREATE TABLE IF NOT EXISTS step_results (
                    task_id TEXT NOT NULL,
                    step_index INTEGER NOT NULL,
                    step_name TEXT NOT NULL,
                    result_json TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (task_id, step_index),
                    FOREIGN KEY (task_id)
                        REFERENCES tasks(task_id)
                )
            """)

    @contextmanager
    def transaction(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row

        try:
            db.execute("PRAGMA foreign_keys = ON")
            db.execute("BEGIN IMMEDIATE")

            yield db

            db.commit()

        except BaseException:
            db.rollback()
            raise

        finally:
            db.close()

    def create(self, task_id):
        with self.transaction() as db:
            db.execute("""
                INSERT INTO tasks (task_id, status)
                VALUES (?, 'CREATED')
                ON CONFLICT(task_id) DO NOTHING
            """, (task_id,))

    def get(self, task_id):
        with self.transaction() as db:
            row = db.execute("""
                SELECT * FROM tasks
                WHERE task_id = ?
            """, (task_id,)).fetchone()

            if row is None:
                raise KeyError(task_id)

            return dict(row)

    def results(self, task_id):
        with self.transaction() as db:
            rows = db.execute("""
                SELECT * FROM step_results
                WHERE task_id = ?
                ORDER BY step_index
            """, (task_id,)).fetchall()

            return [dict(row) for row in rows]

def mock_execute(step, previous_results):
    """纯计算 Mock，不调用外部系统。"""

    if step == "read_ticket":
        return {
            "ticket": "BUG-1024",
            "description": "订单查询接口响应缓慢"
        }

    if step == "analyze_ticket":
        return {
            "hypothesis": "可能存在数据库慢查询",
            "verified": False
        }

    if step == "generate_suggestion":
        return {
            "suggestion": "检查执行计划和索引",
            "requires_review": True
        }

    if step == "save_report":
        return {
            "report": previous_results,
            "saved": True
        }

    raise ValueError(f"Unknown step: {step}")

def execute_next(store, task_id, crash=False):
    with store.transaction() as db:

        task = db.execute("""
            SELECT * FROM tasks
            WHERE task_id = ?
        """, (task_id,)).fetchone()

        if task is None:
            raise KeyError(task_id)

        if task["status"] == "SUCCEEDED":
            return False

        index = task["next_step"]

        if not 0 <= index < len(STEPS):
            raise RuntimeError("Invalid task state")

        step = STEPS[index]

        previous = db.execute("""
            SELECT result_json FROM step_results
            WHERE task_id = ?
            ORDER BY step_index
        """, (task_id,)).fetchall()

        previous_results = [
            json.loads(row["result_json"])
            for row in previous
        ]

        result = mock_execute(step, previous_results)

        db.execute("""
            INSERT INTO step_results
                (task_id, step_index, step_name, result_json)
            VALUES (?, ?, ?, ?)
        """, (
            task_id,
            index,
            step,
            json.dumps(result, ensure_ascii=False)
        ))

        # 模拟写入结果后、提交事务前发生故障。
        if crash:
            raise RuntimeError("模拟执行中断")

        next_index = index + 1

        status = (
            "SUCCEEDED"
            if next_index == len(STEPS)
            else "RUNNING"
        )

        db.execute("""
            UPDATE tasks
            SET next_step = ?,
                status = ?,
                version = version + 1,
                updated_at = CURRENT_TIMESTAMP
            WHERE task_id = ?
        """, (next_index, status, task_id))

        return True

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("task_id")
    parser.add_argument("--db", default="agent.db")
    parser.add_argument("--max-steps", type=int, default=4)
    parser.add_argument("--crash", action="store_true")
    args = parser.parse_args()

    store = TaskStore(args.db)
    store.create(args.task_id)

    for _ in range(args.max_steps):
        if not execute_next(
            store, args.task_id, crash=args.crash
        ):
            break

        print(store.get(args.task_id))

    print("Final:", store.get(args.task_id))

if __name__ == "__main__":
    main()
```

### 10.4 启动项目

```bash
mkdir day39
cd day39

python3 -m venv .venv
source .venv/bin/activate
```

将代码保存为 `agent.py`，然后执行：

```bash
python agent.py task-001 --max-steps 2
```

预期任务执行两步后退出：

```text
status: RUNNING
next_step: 2
version: 2
```

现在再次启动程序：

```bash
python agent.py task-001
```

预期从第3步继续执行，而不是重新执行前两步。

```text
status: SUCCEEDED
next_step: 4
version: 4
```

第三次执行相同任务：

```bash
python agent.py task-001
```

预期不会新增步骤执行记录，任务版本仍然是4。

### 10.5 模拟故障与事务回滚

创建另一个任务：

```bash
python agent.py task-002 --max-steps 1
```

然后模拟事务执行过程中发生故障：

```bash
python agent.py task-002 --crash
```

预期程序抛出异常，并且本次尚未提交的步骤记录被回滚。

重新运行：

```bash
python agent.py task-002
```

任务应该从上一次成功提交的位置继续执行。

---

## 11. 交互实验：观察检查点与任务恢复

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">Agent 断点恢复模拟器</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/4</div></div><div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:8px;border-radius:999px;"></div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*2);"><span class="d-icon" style="color:var(--d-t2);">○</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">读取工单</p></div><div class="d-caption">待执行</div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*2);"><span class="d-icon" style="color:var(--d-t2);">○</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">分析问题</p></div><div class="d-caption">待执行</div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*2);"><span class="d-icon" style="color:var(--d-t2);">○</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">生成建议</p></div><div class="d-caption">待执行</div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*2);"><span class="d-icon" style="color:var(--d-t2);">○</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">保存报告</p></div><div class="d-caption">待执行</div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <div class="d-caption">内存执行进度</div>
        <div class="d-title" style="font-size:1.28em">0</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <div class="d-caption">数据库检查点</div>
        <div class="d-title" style="font-size:1.28em">0</div>
      </div>
    </div></div><span class="d-cond" data-cond="offline" data-on="0"><span class="d-cond-t" style="display:none"><button class="d-btn d-btn-block" type="button"  data-bsid="b1">重启并恢复任务</button><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
        <button class="d-btn d-btn-block" type="button"  data-bsid="b2">执行下一步</button>
      </div><div class="d-grid-item">
        <button class="d-btn d-btn-outline d-btn-block" type="button" disabled data-bsid="b3">提交检查点</button>
      </div></div><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b4">模拟服务器崩溃</button></span><span class="d-cond-f" style="display:inline"><span style="color:#16a34a;font-weight:600;">所有步骤已成功提交，任务完成。</span></span></span><div class="d-box d-border" style="background:var(--d-panel);border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="color:var(--d-t2);font-size:.86em;">1. 任务已创建，Checkpoint=0</span></div><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b5">重置实验</button></div>
```

建议你先执行并提交前两个步骤，然后执行第三步但不要提交检查点，直接模拟服务器崩溃。

你会发现，内存中的执行进度与数据库中的已提交进度并不一定相同。

这就是事务和检查点存在的意义。

---

## 12. 自动化测试

创建 `test_agent.py`。

```python
import tempfile
import unittest

from pathlib import Path

from agent import TaskStore, execute_next

class AgentStateTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = str(
            Path(self.temp.name) / "test.db"
        )

        self.store = TaskStore(self.path)
        self.store.create("task-001")

    def tearDown(self):
        self.temp.cleanup()

    def test_initial_state(self):
        state = self.store.get("task-001")

        self.assertEqual(state["status"], "CREATED")
        self.assertEqual(state["next_step"], 0)

    def test_checkpoint(self):
        execute_next(self.store, "task-001")

        state = self.store.get("task-001")

        self.assertEqual(state["next_step"], 1)
        self.assertEqual(state["version"], 1)

    def test_resume(self):
        execute_next(self.store, "task-001")

        restarted = TaskStore(self.path)

        execute_next(restarted, "task-001")

        self.assertEqual(
            restarted.get("task-001")["next_step"],
            2
        )

        self.assertEqual(
            len(restarted.results("task-001")),
            2
        )

    def test_transaction_rollback(self):
        execute_next(self.store, "task-001")

        with self.assertRaises(RuntimeError):
            execute_next(
                self.store,
                "task-001",
                crash=True
            )

        state = self.store.get("task-001")

        self.assertEqual(state["next_step"], 1)

        self.assertEqual(
            len(self.store.results("task-001")),
            1
        )

    def test_completed_task_not_repeated(self):
        for _ in range(4):
            execute_next(self.store, "task-001")

        self.assertFalse(
            execute_next(self.store, "task-001")
        )

        state = self.store.get("task-001")

        self.assertEqual(state["status"], "SUCCEEDED")
        self.assertEqual(state["version"], 4)

        self.assertEqual(
            len(self.store.results("task-001")),
            4
        )

    def test_duplicate_create(self):
        execute_next(self.store, "task-001")
        self.store.create("task-001")

        self.assertEqual(
            self.store.get("task-001")["next_step"],
            1
        )

if __name__ == "__main__":
    unittest.main()
```

执行：

```bash
python -m unittest -v test_agent.py
```

预期结果：

```text
Ran 6 tests

OK
```

| 测试项 | 验证目的 |
|---|---|
| 初始化 | 任务拥有正确的初始状态 |
| 检查点 | 步骤完成后正确保存进度 |
| 断点恢复 | 新进程可以继续执行 |
| 事务回滚 | 故障不会产生部分提交 |
| 终止状态保护 | 已完成任务不会重复执行 |
| 重复创建 | 不会覆盖已有任务状态 |

以上是预期测试结果，本次没有实际运行这些测试，不能视为真实通过报告。

---

## 13. 当前代码距离企业级系统还有多远？

今天的代码解决了本地数据库内的事务一致性问题，但不能直接用于生产环境。

### 13.1 不应该在长时间数据库事务中调用真实模型

我们的 Mock 函数执行非常快，因此可以放在 SQLite 事务内部。

但是，真实模型调用可能持续数秒甚至数分钟。如果直接将 Mock 替换为模型 API，就可能导致数据库写锁长期占用。

生产环境通常需要拆分执行过程。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><span style="font-weight:600;">事务一</span><div class="d-caption">领取任务、记录执行权、提交事务</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><span style="font-weight:600;">事务之外</span><div class="d-caption">调用模型或外部工具</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><span style="font-weight:600;">事务二</span><div class="d-caption">校验执行权、保存结果、推进状态</div></div></div>
```

这种拆分还需要处理任务租约、执行超时、过期 Worker 和重复执行等问题。

### 13.2 多 Worker 并发与乐观锁

假设两个 Worker 同时读取任务状态，发现任务当前版本是5。

Worker A 完成操作后，将版本更新为6。

Worker B 如果仍然按照版本5更新，就可能覆盖 Worker A 的结果。

一种常见的解决方法是使用版本号进行条件更新：

```sql
UPDATE tasks
SET status = 'RUNNING',
    version = version + 1
WHERE task_id = ?
  AND version = ?;
```

如果受影响行数为0，说明当前版本可能已经变化，需要重新读取状态并处理冲突。

这种方法称为乐观并发控制。

它可以防止某些数据库状态覆盖问题，但不能单独防止两个 Worker 已经分别调用了外部业务 API。

### 13.3 生产环境需要补齐的能力

| 能力 | 当前教学代码 |
|---|---|
| 状态持久化 | 已实现 |
| 本地事务一致性 | 已实现 |
| 步骤检查点 | 已实现 |
| 断点恢复 | 已实现 |
| 重复创建保护 | 已实现 |
| 外部业务幂等 | 未实现 |
| Worker 租约 | 未实现 |
| 乐观锁条件更新 | 未实现 |
| 审批与暂停状态 | 未实现 |
| 用户身份与租户隔离 | 未实现 |
| 独立审计日志 | 未实现 |
| 动态任务规划 | 未实现 |

当前代码还没有独立实现 Session、Thread、Turn 和 Run 数据表，它只是会话状态管理中的最小任务状态子系统。

这些能力会在后续课程逐步补齐。

---

## 14. 常见错误与工程风险

```widget
<div class="d-box" style=""><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#d97706;">⚠️</span><p class="d-p"><strong>把聊天历史当成任务状态</strong></p></div><span style="font-size:.86em;">模型可能错误地认为某个步骤已经完成。</span><div class="d-row" style="align-items:start;"><span class="d-icon" style="color:#16a34a;">🛡️</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">使用经过验证的工具结果更新任务状态。</span></div></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#d97706;">⚠️</span><p class="d-p"><strong>只在任务结束时保存状态</strong></p></div><span style="font-size:.86em;">长任务中断后需要重新执行全部步骤。</span><div class="d-row" style="align-items:start;"><span class="d-icon" style="color:#16a34a;">🛡️</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">在具有恢复价值的步骤边界保存检查点。</span></div></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#d97706;">⚠️</span><p class="d-p"><strong>认为数据库事务可以保护外部 API</strong></p></div><span style="font-size:.86em;">本地事务回滚并不会撤销已经发生的外部退款。</span><div class="d-row" style="align-items:start;"><span class="d-icon" style="color:#16a34a;">🛡️</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">使用下游幂等机制、结果查询和必要的人工确认。</span></div></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#d97706;">⚠️</span><p class="d-p"><strong>重试时生成新的幂等键</strong></p></div><span style="font-size:.86em;">下游服务可能将重试识别为新的业务操作。</span><div class="d-row" style="align-items:start;"><span class="d-icon" style="color:#16a34a;">🛡️</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">对同一逻辑操作复用稳定的幂等键。</span></div></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#d97706;">⚠️</span><p class="d-p"><strong>让模型任意修改任务状态</strong></p></div><span style="font-size:.86em;">模型可能跳过审批、伪造完成状态。</span><div class="d-row" style="align-items:start;"><span class="d-icon" style="color:#16a34a;">🛡️</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">由 Runtime 校验状态转换和执行权限。</span></div></div></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#d97706;">⚠️</span><p class="d-p"><strong>多个 Worker 无协调地执行任务</strong></p></div><span style="font-size:.86em;">可能出现状态覆盖或重复副作用。</span><div class="d-row" style="align-items:start;"><span class="d-icon" style="color:#16a34a;">🛡️</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;">结合任务领取、租约、版本控制及业务幂等。</span></div></div></div></div>
```

---

## 15. 每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第39课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行任务执行器**
      <div class="d-caption">验收标准：执行前两步后退出程序，再次启动，确认从第三步继续执行。提交运行日志。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行六项自动化测试**
      <div class="d-caption">验收标准：所有测试实际通过，提交 unittest 输出结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：扩展任务状态机**
      <div class="d-caption">验收标准：增加 WAITING、FAILED、CANCELLED 状态，拒绝非法状态转换，至少新增4项测试。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：设计外部操作幂等机制**
      <div class="d-caption">验收标准：说明 operation_id 如何生成、保存和复用，以及外部操作成功但本地提交失败时如何恢复。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：增加独立执行记录**
      <div class="d-caption">验收标准：新增 runs 表，允许一个任务关联多个执行实例，记录开始、结束时间和执行结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：实现乐观锁**
      <div class="d-caption">验收标准：使用 version 条件更新，模拟两个执行者读取同一版本，验证过期更新被拒绝。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="第39课作业记录
- [ ] 运行任务执行器
验收：执行前两步后退出程序，再次启动，确认从第三步继续执行。提交运行日志。
- [ ] 运行六项自动化测试
验收：所有测试实际通过，提交 unittest 输出结果。
- [ ] 扩展任务状态机
验收：增加 WAITING、FAILED、CANCELLED 状态，拒绝非法状态转换，至少新增4项测试。
- [ ] 设计外部操作幂等机制
验收：说明 operation_id 如何生成、保存和复用，以及外部操作成功但本地提交失败时如何恢复。
- [ ] 增加独立执行记录
验收：新增 runs 表，允许一个任务关联多个执行实例，记录开始、结束时间和执行结果。
- [ ] 实现乐观锁
验收：使用 version 条件更新，模拟两个执行者读取同一版本，验证过期更新被拒绝。">复制作业记录</button></div>
```

第四项作业非常重要。建议你结合传统订单系统的设计经验，认真思考本地数据库事务和外部业务操作之间的一致性边界。

---

## 16. 课后自测

提交自测

---

## 17. 本课知识结构图

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Agent Session &amp; State Management</strong></p><div class="d-caption">让任务具有连续性、可恢复性和可控性</div></div><svg viewBox="0 0 340 28" width="100%" height="28px">
    <path d="M170 0 V14 H85 V28 M170 14 H255 V28" stroke="currentColor" opacity=".4" fill="none"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **核心概念**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">Session / Thread</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">Turn / Run</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">Task State / Checkpoint</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **状态模型**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">状态机</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">合法状态转换</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">终止状态保护</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **持久化机制**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">状态快照</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">事件溯源</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">数据库事务</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **故障恢复**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">检查点</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">断点续跑</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">事务回滚</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **一致性保护**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">幂等键</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">乐观锁</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">Worker 执行协调</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **企业安全**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">权威业务状态</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">权限与审批</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">审计与追踪</span>
            </div>

        </div>
      </div></div></div>
```

本课最重要的三个认知：

**记忆负责提供信息，状态负责控制执行，业务系统负责确认真实结果。**

一个能够长期自主执行任务的 Agent，本质上不仅是一个大模型应用，还是一个需要处理状态、一致性、故障恢复和权限控制的软件系统。

---

## 18. 参考技术资料

| 资料 | 推荐学习内容 |
|---|---|
| [Python 3.11 sqlite3 官方文档](https://docs.python.org/3.11/library/sqlite3.html) | 数据库连接、事务、参数化 SQL |
| [SQLite Transactions](https://www.sqlite.org/lang_transaction.html) | 事务与 BEGIN IMMEDIATE |
| [SQLite Atomic Commit](https://www.sqlite.org/atomiccommit.html) | 原子提交机制 |
| [Martin Fowler：Event Sourcing](https://martinfowler.com/eaaDev/EventSourcing.html) | 事件溯源设计思想 |
| [AWS：Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) | API 重试与幂等性设计 |
| [LangGraph Persistence](https://docs.langchain.com/oss/python/langgraph/persistence) | Agent 检查点与持久化设计 |

本课采用稳定的 Python 标准库和数据库原理，没有依赖频繁变化的第三方模型 SDK。上述资料未进行本次实时网页核验；课程中的 Session、Thread、Run 分类及架构图属于教学设计，不是统一行业规范。

---

## 参考答案

| 题号 | 答案 | 核心知识点 |
|---|---|---|
| 1 | B | 权威业务状态 |
| 2 | C | 检查点与任务恢复 |
| 3 | D | 外部操作幂等性 |
| 4 | A | 数据库事务边界 |
| 5 | B | 乐观并发控制 |
