---
lesson: 18
week: 3
day: 4
title: "状态机：让 Agent 的执行过程可控"
duration: "65分钟"
license: CC-BY-NC-SA-4.0
---
# 第 18 课：状态机：让 Agent 的执行过程可控
```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>18 / 84</strong></p></div>
```
上一课，我们实现了一个简单的 Agent Loop，让 Agent 能够根据工具返回的结果不断调整下一步行动。

但如果我们要将这个 Agent 部署到企业环境中，就会遇到一些新的问题：

- Agent 执行到一半，需要等待人工审批，怎么办？
- Agent 已经执行完成，为什么还能收到继续执行的指令？
- 用户取消了任务，但后台工具仍在执行，怎么办？
- 服务重启之后，如何知道哪些任务尚未完成？
- 两个 Worker 同时处理同一个任务，如何避免重复执行？

这些问题仅仅依靠一个 `while` 循环是无法完整解决的。

今天我们学习一个传统软件工程中非常成熟，同时也是 Agent Runtime 重要组成部分的设计思想：**有限状态机（Finite State Machine，FSM）。**

---

## 一、学习目标

完成本课后，你应该能够：

1. 理解状态、事件、状态转换、守卫条件和副作用之间的关系。
2. 理解 Agent Loop 与状态机如何配合，以及状态机如何约束 Agent 的自主行为。
3. 使用 Python 和 SQLite 实现一个支持暂停、审批、恢复、取消、状态持久化及非法转换拦截的任务状态机。

| 学习环节 | 建议时间 |
|---|---|
| 基础概念与原理 | 20分钟 |
| Agent 架构与企业案例 | 15分钟 |
| 编程实践 | 20分钟 |
| 作业与自测 | 10分钟 |

## 二、什么是状态机？

### 2.1 从一个熟悉的业务系统开始

作为软件开发者，你应该接触过电商订单系统。

一个订单从创建到完成，通常会经历多个状态。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 245" width="100%">
    <defs><marker id="order18" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker></defs>

      <rect x="5" y="10" width="90" height="48" rx="8" fill="#64748b" fill-opacity=".12" stroke="#64748b"></rect>
      <text x="50" y="39" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">待支付</text>

      <rect x="125" y="10" width="90" height="48" rx="8" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
      <text x="170" y="39" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">已支付</text>

      <rect x="245" y="10" width="90" height="48" rx="8" fill="#7c3aed" fill-opacity=".12" stroke="#7c3aed"></rect>
      <text x="290" y="39" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">已发货</text>

      <rect x="245" y="130" width="90" height="48" rx="8" fill="#0d9488" fill-opacity=".12" stroke="#0d9488"></rect>
      <text x="290" y="159" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">已完成</text>

      <rect x="5" y="130" width="90" height="48" rx="8" fill="#64748b" fill-opacity=".12" stroke="#64748b"></rect>
      <text x="50" y="159" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">已取消</text>

    <path d="M95 34 H122 M215 34 H242 M290 58 V127 M50 58 V127" stroke="#94a3b8" stroke-width="1.5" fill="none" marker-end="url(#order18)"></path>
    <text x="110" y="25" font-size="10" text-anchor="middle" fill="currentColor">支付</text>
    <text x="230" y="25" font-size="10" text-anchor="middle" fill="currentColor">发货</text>
    <text x="283" y="95" font-size="11" text-anchor="end" fill="currentColor">确认收货</text>
    <text x="60" y="95" font-size="11" fill="currentColor">取消</text>
    <path d="M245 154 H99" stroke="#dc2626" stroke-dasharray="5 4"></path>
    <circle cx="170" cy="154" r="10" fill="#dc2626"></circle>
    <path d="M165 149 L175 159 M175 149 L165 159" stroke="white" stroke-width="2"></path>
    <text x="170" y="193" text-anchor="middle" fill="#dc2626" font-size="12">禁止已完成订单直接变成已取消</text>
    <text x="170" y="222" text-anchor="middle" font-size="11" fill="currentColor">退款等其他业务流程需要独立定义</text>
  </svg><div class="d-caption">简化的订单状态机：不是任意两个状态之间都允许转换。</div></div>
```

我们不会允许一个尚未支付的订单直接变成已发货，也不会允许一个已经完成的订单随意回到待支付状态。

因为这些操作违反了业务规则。

Agent 任务同样如此。我们不能因为大模型输出了一条“继续执行”的指令，就允许一个已经取消的任务重新运行。

### 2.2 状态机的五个核心概念

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span style="font-weight:600;">01</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>State · 状态</strong><br/>系统当前所处的阶段。</p><div class="d-caption">例如：RUNNING（运行中）</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span style="font-weight:600;">02</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Event · 事件</strong><br/>触发状态变化的输入。</p><div class="d-caption">例如：APPROVE（批准）</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span style="font-weight:600;">03</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Transition · 转换</strong><br/>规定某个状态收到某个事件后，可以进入哪个状态。</p><div class="d-caption">例如：等待审批 → 运行中</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span style="font-weight:600;">04</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Guard · 守卫条件</strong><br/>决定某个转换是否满足额外的业务约束。</p><div class="d-caption">例如：审批人必须拥有审批权限</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span style="font-weight:600;">05</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Action · 动作或副作用</strong><br/>状态转换过程中需要执行的其他操作。</p><div class="d-caption">例如：记录审计日志、投递任务消息</div></div></div></div>
```

一个基本的有限状态机可以用下面的函数表示：

$$
\delta(S,E)=S'
$$

其中，S 是当前状态，E 是输入事件，S' 是转换后的状态。

例如：

```python
transition(
    state="WAITING_APPROVAL",
    event="APPROVE"
)

# RUNNING
```

如果转换还需要检查用户权限、任务预算等额外信息，那么它实际上是在基本有限状态机上增加了扩展状态和守卫条件。这类设计通常称为扩展有限状态机（EFSM）。

今天我们实现的就是这种更贴近业务系统的状态机。

## 三、为什么不能只使用 status 字段？

很多开发者第一次设计 Agent 系统时，会直接在数据库中增加一个字段：

```python
task.status = "running"
```

需要暂停时：

```python
task.status = "paused"
```

执行完成时：

```python
task.status = "completed"
```

这样做的问题不在于使用了 `status` 字段，而在于缺少统一的状态转换规则。

假设系统存在三个模块：

```svg
<svg viewBox="0 0 340 240" width="100%">

      <rect x="5" y="8" width="100" height="40" rx="7" fill="#64748b" fill-opacity=".12" stroke="#64748b"></rect>
      <text x="55" y="33" text-anchor="middle" font-size="12" fill="currentColor">API 服务</text>

      <rect x="120" y="8" width="100" height="40" rx="7" fill="#64748b" fill-opacity=".12" stroke="#64748b"></rect>
      <text x="170" y="33" text-anchor="middle" font-size="12" fill="currentColor">Worker</text>

      <rect x="235" y="8" width="100" height="40" rx="7" fill="#64748b" fill-opacity=".12" stroke="#64748b"></rect>
      <text x="285" y="33" text-anchor="middle" font-size="12" fill="currentColor">审批服务</text>

    <path d="M55 48 V80 L170 110 M170 48 V110 M285 48 V80 L170 110" stroke="#dc2626" stroke-width="1.5" fill="none"></path>
    <rect x="80" y="110" width="180" height="60" rx="9" fill="#dc2626" fill-opacity=".1" stroke="#dc2626"></rect>
    <text x="170" y="133" text-anchor="middle" font-size="14" font-weight="bold" fill="currentColor">task.status</text>
    <text x="170" y="153" text-anchor="middle" font-size="12" fill="currentColor">各模块直接修改</text>
    <text x="170" y="195" text-anchor="middle" fill="#dc2626" font-size="12">非法转换 · 并发覆盖 · 状态不一致</text>
    <text x="170" y="219" text-anchor="middle" fill="currentColor" font-size="11">没有统一的业务约束入口</text>
  </svg>
```

例如，用户已经取消任务，但 Worker 在稍后完成工具调用，并将任务状态修改为 `completed`。

最终数据库中的状态取决于哪个模块最后写入，而不是业务规则。

正确的设计应该是：

```svg
<svg viewBox="0 0 340 265" width="100%">
    <defs><marker id="fsm18" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker></defs>

      <rect x="5" y="5" width="100" height="35" rx="7" fill="#64748b" fill-opacity=".12" stroke="#64748b"></rect>
      <text x="55" y="27" text-anchor="middle" font-size="12" fill="currentColor">API 服务</text>

      <rect x="120" y="5" width="100" height="35" rx="7" fill="#64748b" fill-opacity=".12" stroke="#64748b"></rect>
      <text x="170" y="27" text-anchor="middle" font-size="12" fill="currentColor">Worker</text>

      <rect x="235" y="5" width="100" height="35" rx="7" fill="#64748b" fill-opacity=".12" stroke="#64748b"></rect>
      <text x="285" y="27" text-anchor="middle" font-size="12" fill="currentColor">审批服务</text>

    <path d="M55 40 V60 H170 V76 M170 40 V76 M285 40 V60 H170" stroke="#94a3b8" fill="none" marker-end="url(#fsm18)"></path>
    <rect x="20" y="78" width="300" height="112" rx="9" fill="#2563eb" fill-opacity=".07" stroke="#2563eb"></rect>
    <text x="170" y="99" text-anchor="middle" font-size="14" font-weight="bold" fill="#2563eb">状态机服务</text>

      <rect x="30" y="110" width="135" height="29" rx="5" fill="#2563eb" fill-opacity=".13"></rect>
      <text x="97.5" y="129" text-anchor="middle" font-size="11" fill="currentColor">检查当前状态</text>

      <rect x="175" y="110" width="135" height="29" rx="5" fill="#2563eb" fill-opacity=".13"></rect>
      <text x="242.5" y="129" text-anchor="middle" font-size="11" fill="currentColor">验证事件与权限</text>

      <rect x="30" y="146" width="135" height="29" rx="5" fill="#2563eb" fill-opacity=".13"></rect>
      <text x="97.5" y="165" text-anchor="middle" font-size="11" fill="currentColor">执行合法转换</text>

      <rect x="175" y="146" width="135" height="29" rx="5" fill="#2563eb" fill-opacity=".13"></rect>
      <text x="242.5" y="165" text-anchor="middle" font-size="11" fill="currentColor">记录状态历史</text>

    <path d="M170 190 V211" stroke="#94a3b8" marker-end="url(#fsm18)"></path>
    <rect x="80" y="213" width="180" height="42" rx="7" fill="#0d9488"></rect>
    <text x="170" y="239" text-anchor="middle" font-size="13" fill="white">数据库 · 原子状态更新</text>
  </svg>
```

所有模块不再直接决定新的状态，而是提交事件，由统一的状态机检查并执行转换。

**状态字段描述当前是什么，状态机定义接下来允许做什么。**

## 四、Agent 的生命周期设计

### 4.1 定义七种任务状态

本课程采用以下七种状态作为教学设计。这不是行业唯一标准，不同 Agent 系统可以根据业务需要扩展。

| 状态 | 含义 | 是否终态 |
|---|---|---|
| `PENDING` | 等待启动 | 否 |
| `RUNNING` | 正在运行 | 否 |
| `WAITING_APPROVAL` | 等待人工审批 | 否 |
| `PAUSED` | 已暂停 | 否 |
| `COMPLETED` | 执行完成 | 是 |
| `FAILED` | 执行失败 | 是 |
| `CANCELLED` | 已取消 | 是 |

终态意味着当前任务的生命周期已经结束。如果需要重新执行，可以创建新的任务实例，而不是随意修改原任务状态。

### 4.2 完整状态转换图

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 365" width="100%">
    <defs><marker id="life18" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker></defs>

      <rect x="110" y="5" width="120" height="48" rx="7" fill="#64748b" fill-opacity=".13" stroke="#64748b"></rect>
      <text x="170" y="24" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">PENDING</text>
      <text x="170" y="41" font-size="11" text-anchor="middle" fill="currentColor">待启动</text>

      <rect x="110" y="85" width="120" height="48" rx="7" fill="#2563eb" fill-opacity=".13" stroke="#2563eb"></rect>
      <text x="170" y="104" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">RUNNING</text>
      <text x="170" y="121" font-size="11" text-anchor="middle" fill="currentColor">运行中</text>

      <rect x="3" y="175" width="140" height="48" rx="7" fill="#d97706" fill-opacity=".13" stroke="#d97706"></rect>
      <text x="73" y="194" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">WAITING_APPROVAL</text>
      <text x="73" y="211" font-size="11" text-anchor="middle" fill="currentColor">等待审批</text>

      <rect x="215" y="175" width="120" height="48" rx="7" fill="#7c3aed" fill-opacity=".13" stroke="#7c3aed"></rect>
      <text x="275" y="194" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">PAUSED</text>
      <text x="275" y="211" font-size="11" text-anchor="middle" fill="currentColor">已暂停</text>

      <rect x="3" y="305" width="106" height="48" rx="7" fill="#0d9488" fill-opacity=".13" stroke="#0d9488"></rect>
      <text x="56" y="324" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">COMPLETED</text>
      <text x="56" y="341" font-size="11" text-anchor="middle" fill="currentColor">已完成</text>

      <rect x="117" y="305" width="106" height="48" rx="7" fill="#dc2626" fill-opacity=".13" stroke="#dc2626"></rect>
      <text x="170" y="324" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">FAILED</text>
      <text x="170" y="341" font-size="11" text-anchor="middle" fill="currentColor">已失败</text>

      <rect x="231" y="305" width="106" height="48" rx="7" fill="#64748b" fill-opacity=".13" stroke="#64748b"></rect>
      <text x="284" y="324" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">CANCELLED</text>
      <text x="284" y="341" font-size="11" text-anchor="middle" fill="currentColor">已取消</text>

    <path d="M170 53 V82 M125 133 L65 172 M92 175 L150 136 M215 133 L270 172 M294 175 L228 136 M170 133 V302 M110 109 H17 V278 H56 V302 M230 109 H327 V278 H284 V302" fill="none" stroke="#94a3b8" stroke-width="1.3" marker-end="url(#life18)"></path>
    <text x="180" y="71" font-size="10" fill="currentColor">START</text>
    <text x="64" y="144" font-size="10" fill="currentColor">REQUEST</text>
    <text x="112" y="164" font-size="10" fill="currentColor">APPROVE</text>
    <text x="261" y="144" font-size="10" fill="currentColor">PAUSE</text>
    <text x="280" y="165" font-size="10" fill="currentColor">RESUME</text>
    <text x="24" y="265" font-size="10" fill="currentColor">COMPLETE</text>
    <text x="180" y="265" font-size="10" fill="currentColor">FAIL</text>
    <text x="273" y="265" font-size="10" fill="currentColor">CANCEL</text>
  </svg><div class="d-caption">主要转换示意。为保持图示清晰，部分取消、失败和拒绝审批分支未绘制，完整规则以下表为准。</div></div>
```

### 4.3 状态转换表

| 当前状态 | 事件 | 下一状态 |
|---|---|---|
| PENDING | START | RUNNING |
| PENDING | CANCEL | CANCELLED |
| RUNNING | REQUEST_APPROVAL | WAITING_APPROVAL |
| RUNNING | PAUSE | PAUSED |
| RUNNING | COMPLETE | COMPLETED |
| RUNNING | FAIL | FAILED |
| RUNNING | CANCEL | CANCELLED |
| WAITING_APPROVAL | APPROVE | RUNNING |
| WAITING_APPROVAL | REJECT | FAILED |
| WAITING_APPROVAL | CANCEL | CANCELLED |
| PAUSED | RESUME | RUNNING |
| PAUSED | CANCEL | CANCELLED |
| 任意终态 | 任意事件 | 拒绝转换 |

这里将审批拒绝映射为 `FAILED` 是本课的简化设计。真实企业系统也可以增加独立的 `REJECTED` 状态，以区分技术失败和业务拒绝。

## 五、动手体验：Agent 状态机模拟器

下面是一个交互式状态机。你可以尝试启动任务、申请审批、拒绝审批、暂停任务以及执行非法状态转换。

```widget
<div class="d-row" style=""><div class="d-title" style="font-size:1.14em">Agent 生命周期实验台</div><div style="flex:1;min-width:4px"></div><button class="d-btn d-btn-ghost" type="button"  data-bsid="b1"><span class="d-icon">🔄</span> 重置</button></div>
```

```widget
<div class="d-box d-center" style="background:var(--d-panel2);border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 4);"><div class="d-caption">当前任务状态</div><div class="d-title" style="font-size:1.55em"></div><div class="d-caption">状态版本：</div></div>
```

事件提交者身份

- 普通执行者

- 审批人员

提交事件

```widget
<div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"></div>
```

所有按钮均可点击，以便观察非法转换如何被拒绝。身份切换仅用于教学模拟。

---

**当前允许的事件**

---

```widget
<div class="d-row" style=""><div class="d-title" style="font-size:1.14em">执行日志</div><div style="flex:1;min-width:4px"></div><div class="d-caption"> 条</div></div>
```

建议完成以下实验：

| 实验 | 操作顺序 | 预期结果 |
|---|---|---|
| 正常任务 | 启动 → 完成 | COMPLETED |
| 人工审批 | 启动 → 申请审批 → 切换审批人 → 批准 | RUNNING |
| 越权审批 | 启动 → 申请审批 → 普通执行者批准 | 拒绝 |
| 非法恢复 | 启动 → 取消 → 恢复 | 拒绝 |
| 暂停恢复 | 启动 → 暂停 → 恢复 | RUNNING |

通过这些实验，你会发现：**事件合法不代表转换一定合法，转换合法也不代表提交者拥有执行权限。**

## 六、Agent Loop 与状态机如何配合？

这是本课最重要的架构知识。

Agent Loop 解决的是任务如何持续推进，状态机解决的是任务在什么情况下允许推进。

```svg
<svg viewBox="0 0 340 385" width="100%">
    <defs><marker id="arch18" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker></defs>
    <rect x="85" y="5" width="170" height="34" rx="6" fill="#64748b"></rect>
    <text x="170" y="26" font-size="12" fill="white" text-anchor="middle">用户任务 / 外部事件</text>
    <path d="M170 39 V56" stroke="#94a3b8" marker-end="url(#arch18)"></path>
    <rect x="15" y="58" width="310" height="80" rx="8" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
    <text x="170" y="79" text-anchor="middle" fill="#2563eb" font-size="14" font-weight="bold">任务状态机</text>

      <rect x="25" y="91" width="94" height="29" rx="5" fill="#2563eb" fill-opacity=".16"></rect>
      <text x="72" y="110" text-anchor="middle" font-size="11" fill="currentColor">状态检查</text>

      <rect x="123" y="91" width="94" height="29" rx="5" fill="#2563eb" fill-opacity=".16"></rect>
      <text x="170" y="110" text-anchor="middle" font-size="11" fill="currentColor">事件校验</text>

      <rect x="221" y="91" width="94" height="29" rx="5" fill="#2563eb" fill-opacity=".16"></rect>
      <text x="268" y="110" text-anchor="middle" font-size="11" fill="currentColor">权限检查</text>

    <path d="M170 138 V159" stroke="#94a3b8" marker-end="url(#arch18)"></path>
    <text x="181" y="152" font-size="10" fill="currentColor">允许运行</text>
    <rect x="15" y="160" width="310" height="130" rx="8" fill="#7c3aed" fill-opacity=".06" stroke="#7c3aed"></rect>
    <text x="170" y="181" text-anchor="middle" fill="#7c3aed" font-size="14" font-weight="bold">Agent Loop</text>

      <rect x="28" y="195" width="128" height="30" rx="5" fill="#7c3aed"></rect>
      <text x="92" y="214" text-anchor="middle" font-size="12" fill="white">Observe</text>

      <rect x="183" y="195" width="128" height="30" rx="5" fill="#7c3aed"></rect>
      <text x="247" y="214" text-anchor="middle" font-size="12" fill="white">Decide</text>

      <rect x="28" y="237" width="128" height="30" rx="5" fill="#7c3aed"></rect>
      <text x="92" y="256" text-anchor="middle" font-size="12" fill="white">Act</text>

      <rect x="183" y="237" width="128" height="30" rx="5" fill="#7c3aed"></rect>
      <text x="247" y="256" text-anchor="middle" font-size="12" fill="white">Update</text>

    <path d="M156 210 H180 M247 225 V235 M183 252 H159 M92 237 V228" stroke="#94a3b8" fill="none" marker-end="url(#arch18)"></path>
    <path d="M325 225 H335 V98 H327" stroke="#d97706" stroke-width="1.5" fill="none" marker-end="url(#arch18)"></path>
    <path d="M170 290 V313" stroke="#94a3b8" marker-end="url(#arch18)"></path>
    <rect x="15" y="315" width="310" height="58" rx="8" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
    <text x="170" y="337" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">持久化存储</text>
    <text x="170" y="356" text-anchor="middle" font-size="11" fill="currentColor">任务状态 · Checkpoint · Trace</text>
  </svg>
```

假设 Agent 正在处理任务，每次进入下一轮循环之前，都应该检查任务状态。

```python
while True:
    state = load_task_state(task_id)

    if state != "RUNNING":
        break

    action = model.decide(context)

    validate_action(action)

    execute_action(action)
```

上述代码只是原理示意，并不是完整的并发安全实现。

因为在检查状态之后、执行工具之前，任务仍然可能被其他线程取消。这就是典型的 TOCTOU（检查时与使用时之间的竞争条件）。

生产环境需要进一步引入任务租约、版本校验、取消信号、工具幂等性等机制。

| 组件 | 核心职责 |
|---|---|
| LLM | 提出下一步行动 |
| Agent Loop | 组织决策与工具调用 |
| 状态机 | 约束任务生命周期 |
| Scheduler | 决定何时调度任务 |
| Worker | 实际执行任务 |
| Checkpoint | 保存可恢复的执行进度 |

这几个组件共同构成 Agent Runtime 的重要基础。

## 七、企业案例：财务报表审批 Agent

### 7.1 业务需求

假设公司希望开发一个财务助理 Agent，自动生成月度财务报表，并在财务主管审批后发送给相关负责人。

Agent 可以读取经过授权的财务数据、汇总指标、生成报表草稿和发起审批。

但它不能自行批准报表，不能修改财务原始数据，也不能绕过审批向外部发送文件。

### 7.2 执行流程

- **创建财务报表任务** PENDING · 任务已创建

- **读取授权范围内的财务数据** RUNNING · Agent 调用只读工具

- **汇总数据并生成报表草稿** RUNNING · 保存草稿与版本

- **发起人工审批** WAITING_APPROVAL · 暂停 Agent Loop

- **财务主管检查并批准** 验证身份、审批权限和草稿版本

- **恢复执行并发送已批准的报表** RUNNING · 发送工具需再次校验审批记录

- **记录发送结果** COMPLETED · 保存审计记录

### 7.3 为什么审批不能只依靠 Prompt？

你可能会给大模型写一条系统提示词：

```text
在没有获得财务主管批准之前，
绝对不能发送财务报表。
```

这条指令有价值，但不能作为唯一的安全控制。

模型可能误解用户输入，也可能受到 Prompt Injection 攻击。

因此，真正的发送工具必须由宿主程序强制检查：

```python
if not approval_record.is_valid:
    raise PermissionError("审批未通过")

if approval_record.document_hash != document_hash:
    raise PermissionError("报表内容已发生变化")
```

审批必须与具体的报表版本绑定。否则，Agent 可以先提交一份正常报表获得审批，然后修改内容，再发送另一份未经审批的报表。

这就是企业 Agent 中非常重要的原则：**安全边界应由确定性代码强制实施，而不是依赖模型自觉遵守。**

---

## 八、编程实践：实现可持久化的 Agent 状态机

今天使用 Python 3.11+ 和 SQLite 标准库，不引入第三方框架，不需要 API Key，也不需要下载模型。

本课实现的是任务生命周期管理模块，而不是完整的财务 Agent。

### 8.1 项目结构

```text
day18-agent-state-machine/
├── state_machine.py
├── demo.py
├── test_state_machine.py
└── tasks.db
```

创建项目：

```bash
mkdir day18-agent-state-machine
cd day18-agent-state-machine

python3 -m venv .venv
source .venv/bin/activate

touch state_machine.py
touch demo.py
touch test_state_machine.py
```

`tasks.db` 会在程序运行时自动创建。

### 8.2 定义状态与事件

在 `state_machine.py` 中写入：

```python
from enum import Enum
from contextlib import contextmanager
import sqlite3

class State(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    WAITING_APPROVAL = "WAITING_APPROVAL"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"

class Event(str, Enum):
    START = "START"
    REQUEST_APPROVAL = "REQUEST_APPROVAL"
    APPROVE = "APPROVE"
    REJECT = "REJECT"
    PAUSE = "PAUSE"
    RESUME = "RESUME"
    COMPLETE = "COMPLETE"
    FAIL = "FAIL"
    CANCEL = "CANCEL"
```

使用枚举而不是任意字符串，可以减少拼写错误，并使状态定义更加明确。

### 8.3 定义状态转换规则

继续添加：

```python
TRANSITIONS = {
    (State.PENDING, Event.START):
        State.RUNNING,

    (State.PENDING, Event.CANCEL):
        State.CANCELLED,

    (State.RUNNING, Event.REQUEST_APPROVAL):
        State.WAITING_APPROVAL,

    (State.RUNNING, Event.PAUSE):
        State.PAUSED,

    (State.RUNNING, Event.COMPLETE):
        State.COMPLETED,

    (State.RUNNING, Event.FAIL):
        State.FAILED,

    (State.RUNNING, Event.CANCEL):
        State.CANCELLED,

    (State.WAITING_APPROVAL, Event.APPROVE):
        State.RUNNING,

    (State.WAITING_APPROVAL, Event.REJECT):
        State.FAILED,

    (State.WAITING_APPROVAL, Event.CANCEL):
        State.CANCELLED,

    (State.PAUSED, Event.RESUME):
        State.RUNNING,

    (State.PAUSED, Event.CANCEL):
        State.CANCELLED,
}

class InvalidTransition(Exception):
    pass

class VersionConflict(Exception):
    pass

def next_state(
    current: State,
    event: Event,
    role: str
) -> State:

    target = TRANSITIONS.get((current, event))

    if target is None:
        raise InvalidTransition(
            f"{current.value} + {event.value}"
        )

    if event in (Event.APPROVE, Event.REJECT):
        if role != "approver":
            raise PermissionError(
                "Approval permission required"
            )

    return target
```

这里的 `next_state()` 是一个相对独立的规则函数。

它不需要访问数据库，不需要调用大模型，也不会发送消息，因此非常容易进行单元测试。

注意：`role` 是教学用的模拟身份。生产环境必须从可信的身份认证系统中获得用户角色，不能直接相信客户端传入的角色字段。

### 8.4 实现 SQLite 持久化

继续在 `state_machine.py` 中添加：

```python
class TaskStore:

    def __init__(self, db_path="tasks.db"):
        self.db_path = db_path

        with self.connection() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    state TEXT NOT NULL,
                    version INTEGER NOT NULL DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id TEXT NOT NULL,
                    old_state TEXT NOT NULL,
                    event TEXT NOT NULL,
                    new_state TEXT NOT NULL,
                    actor_role TEXT NOT NULL,
                    version INTEGER NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                );
            """)

    @contextmanager
    def connection(self):
        conn = sqlite3.connect(
            self.db_path,
            timeout=5
        )
        conn.row_factory = sqlite3.Row

        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def create(self, task_id):
        with self.connection() as conn:
            conn.execute(
                """
                INSERT INTO tasks(id, state, version)
                VALUES (?, ?, 0)
                """,
                (task_id, State.PENDING.value)
            )

    def get(self, task_id):
        with self.connection() as conn:
            row = conn.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (task_id,)
            ).fetchone()

            if row is None:
                raise KeyError(task_id)

            return dict(row)

    def history(self, task_id):
        with self.connection() as conn:
            rows = conn.execute(
                """
                SELECT * FROM history
                WHERE task_id = ?
                ORDER BY id
                """,
                (task_id,)
            ).fetchall()

            return [dict(row) for row in rows]
```

现在任务状态不再只保存在 Python 内存中，而是持久化到了 SQLite 数据库。

即使程序退出，任务状态仍然存在。

### 8.5 实现原子状态转换

在 `TaskStore` 类中继续添加下面的方法，注意保持四个空格的类内缩进。

```text
    def dispatch(
        self,
        task_id,
        event: Event,
        role="worker",
        expected_version=None
    ):
        with self.connection() as conn:

            conn.execute("BEGIN IMMEDIATE")

            row = conn.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (task_id,)
            ).fetchone()

            if row is None:
                raise KeyError(task_id)

            current = State(row["state"])
            version = row["version"]

            if (
                expected_version is not None
                and version != expected_version
            ):
                raise VersionConflict(
                    "Task version has changed"
                )

            target = next_state(
                current,
                event,
                role
            )

            result = conn.execute(
                """
                UPDATE tasks
                SET state = ?, version = version + 1
                WHERE id = ? AND version = ?
                """,
                (
                    target.value,
                    task_id,
                    version
                )
            )

            if result.rowcount != 1:
                raise VersionConflict(task_id)

            conn.execute(
                """
                INSERT INTO history (
                    task_id,
                    old_state,
                    event,
                    new_state,
                    actor_role,
                    version
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    task_id,
                    current.value,
                    event.value,
                    target.value,
                    role,
                    version + 1
                )
            )

            return {
                "id": task_id,
                "state": target.value,
                "version": version + 1
            }
```

这段代码有三个非常重要的工程设计。

```widget
<div class="d-box" style=""><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🔒</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>数据库事务</strong></p><p class="d-p"><code class="il-code">BEGIN IMMEDIATE</code> 提前开启 SQLite 写事务，使其他写入者不能同时修改任务状态。状态更新和历史记录写入位于同一个事务中。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">↔️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>版本控制</strong></p><p class="d-p">每次成功转换，<code class="il-code">version</code> 增加 1。调用者可以提交自己之前读取的版本，避免基于过期状态执行操作。</p></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🕰️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>状态历史</strong></p><p class="d-p">每次成功转换都会记录旧状态、事件、新状态、角色、版本和时间，为后续故障调查和审计提供基础。</p></div></div></div>
```

如果状态更新成功，但历史记录插入失败，事务会回滚，从而避免两者出现不一致。

不过，目前历史表只记录成功转换，不记录被拒绝的事件。完整的安全审计还需要单独记录拒绝原因和真实操作者身份。

## 九、深入理解并发与版本冲突

假设任务当前状态为 `RUNNING`，版本号为 1。

Worker A 和 Worker B 同时读取到了这个状态。

```svg
<svg viewBox="0 0 340 320" width="100%">
    <defs><marker id="cas18" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker></defs>

      <rect x="6" y="5" width="98" height="30" rx="6" fill="#64748b" fill-opacity=".14" stroke="#64748b"></rect>
      <text x="55" y="24" text-anchor="middle" font-size="12" fill="currentColor">Worker A</text>
      <path d="M55 35 V310" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="121" y="5" width="98" height="30" rx="6" fill="#64748b" fill-opacity=".14" stroke="#64748b"></rect>
      <text x="170" y="24" text-anchor="middle" font-size="12" fill="currentColor">数据库</text>
      <path d="M170 35 V310" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="236" y="5" width="98" height="30" rx="6" fill="#64748b" fill-opacity=".14" stroke="#64748b"></rect>
      <text x="285" y="24" text-anchor="middle" font-size="12" fill="currentColor">Worker B</text>
      <path d="M285 35 V310" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <text x="112.5" y="57" font-size="10" text-anchor="middle" fill="#64748b">RUNNING · v1</text>
      <path d="M170 65 H55" stroke="#64748b" stroke-width="1.4" marker-end="url(#cas18)"></path>

      <text x="227.5" y="92" font-size="10" text-anchor="middle" fill="#64748b">RUNNING · v1</text>
      <path d="M170 100 H285" stroke="#64748b" stroke-width="1.4" marker-end="url(#cas18)"></path>

      <text x="112.5" y="137" font-size="10" text-anchor="middle" fill="#2563eb">CANCEL · v1</text>
      <path d="M55 145 H170" stroke="#2563eb" stroke-width="1.4" marker-end="url(#cas18)"></path>

      <text x="112.5" y="172" font-size="10" text-anchor="middle" fill="#0d9488">成功 · v2</text>
      <path d="M170 180 H55" stroke="#0d9488" stroke-width="1.4" marker-end="url(#cas18)"></path>

      <text x="227.5" y="217" font-size="10" text-anchor="middle" fill="#2563eb">COMPLETE · v1</text>
      <path d="M285 225 H170" stroke="#2563eb" stroke-width="1.4" marker-end="url(#cas18)"></path>

      <text x="227.5" y="252" font-size="10" text-anchor="middle" fill="#dc2626">版本冲突</text>
      <path d="M170 260 H285" stroke="#dc2626" stroke-width="1.4" marker-end="url(#cas18)"></path>

    <rect x="90" y="286" width="160" height="27" rx="5" fill="#0d9488" fill-opacity=".12"></rect>
    <text x="170" y="304" font-size="11" text-anchor="middle" fill="currentColor">最终状态 CANCELLED · v2</text>
  </svg>
```

Worker A 先取消任务，数据库状态变成 `CANCELLED`，版本变成 2。

Worker B 仍然试图使用版本 1 完成任务，系统发现版本不匹配，因此拒绝修改。

这就是乐观并发控制的一种应用方式。

本课同时使用 SQLite 写事务和版本检查：前者保护事务内的读写操作，后者用于识别调用者基于过期版本发起的操作。

但要特别注意，版本控制只能阻止过期的状态更新，不能自动撤销已经执行的外部工具操作。例如，已经发送的邮件不会因为数据库更新失败而自动收回。

后续课程会进一步学习幂等机制、任务恢复和补偿策略。

## 十、运行完整案例

在 `demo.py` 中写入：

```python
from uuid import uuid4
from state_machine import TaskStore, Event

store = TaskStore()
task_id = str(uuid4())

store.create(task_id)

print("创建任务:", store.get(task_id))

print(store.dispatch(
    task_id,
    Event.START
))

print(store.dispatch(
    task_id,
    Event.REQUEST_APPROVAL
))

try:
    store.dispatch(
        task_id,
        Event.APPROVE,
        role="worker"
    )
except PermissionError as error:
    print("审批被拒绝:", error)

# 模拟程序重新启动
store = TaskStore()

print("恢复状态:", store.get(task_id))

print(store.dispatch(
    task_id,
    Event.APPROVE,
    role="approver"
))

print(store.dispatch(
    task_id,
    Event.COMPLETE
))

print("\n状态历史:")

for item in store.history(task_id):
    print(
        item["old_state"],
        item["event"],
        item["new_state"]
    )
```

运行：

```bash
python demo.py
```

预期核心输出：

```text
创建任务: PENDING, version=0

RUNNING, version=1

WAITING_APPROVAL, version=2

审批被拒绝: Approval permission required

恢复状态: WAITING_APPROVAL, version=2

RUNNING, version=3

COMPLETED, version=4

状态历史:
PENDING START RUNNING
RUNNING REQUEST_APPROVAL WAITING_APPROVAL
WAITING_APPROVAL APPROVE RUNNING
RUNNING COMPLETE COMPLETED
```

实际输出会包含任务 UUID 和 Python 字典格式，上面省略了部分字段。

这里重新创建 `TaskStore` 对象，是为了演示状态可以从数据库重新读取，并不代表已经实现完整的进程崩溃恢复。

## 十一、编写自动化测试

在 `test_state_machine.py` 中写入：

```python
import unittest
import tempfile
from pathlib import Path

from state_machine import (
    TaskStore,
    Event,
    InvalidTransition,
    VersionConflict
)

class StateMachineTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()

        self.db = str(
            Path(self.temp.name) / "test.db"
        )

        self.store = TaskStore(self.db)
        self.store.create("task-1")

    def tearDown(self):
        self.temp.cleanup()

    def test_normal_completion(self):
        self.store.dispatch(
            "task-1", Event.START
        )

        result = self.store.dispatch(
            "task-1", Event.COMPLETE
        )

        self.assertEqual(
            result["state"], "COMPLETED"
        )

    def test_invalid_transition(self):
        with self.assertRaises(InvalidTransition):
            self.store.dispatch(
                "task-1", Event.COMPLETE
            )

    def test_approval_permission(self):
        self.store.dispatch(
            "task-1", Event.START
        )

        self.store.dispatch(
            "task-1", Event.REQUEST_APPROVAL
        )

        with self.assertRaises(PermissionError):
            self.store.dispatch(
                "task-1",
                Event.APPROVE,
                role="worker"
            )

        self.assertEqual(
            self.store.get("task-1")["state"],
            "WAITING_APPROVAL"
        )

    def test_approval_success(self):
        self.store.dispatch(
            "task-1", Event.START
        )

        self.store.dispatch(
            "task-1", Event.REQUEST_APPROVAL
        )

        result = self.store.dispatch(
            "task-1",
            Event.APPROVE,
            role="approver"
        )

        self.assertEqual(
            result["state"], "RUNNING"
        )

    def test_cancelled_is_terminal(self):
        self.store.dispatch(
            "task-1", Event.CANCEL
        )

        with self.assertRaises(InvalidTransition):
            self.store.dispatch(
                "task-1", Event.START
            )

    def test_pause_resume(self):
        self.store.dispatch(
            "task-1", Event.START
        )

        self.store.dispatch(
            "task-1", Event.PAUSE
        )

        result = self.store.dispatch(
            "task-1", Event.RESUME
        )

        self.assertEqual(
            result["state"], "RUNNING"
        )

    def test_persistence(self):
        self.store.dispatch(
            "task-1", Event.START
        )

        reopened = TaskStore(self.db)

        self.assertEqual(
            reopened.get("task-1")["state"],
            "RUNNING"
        )

    def test_version_conflict(self):
        self.store.dispatch(
            "task-1", Event.START
        )

        old = self.store.get("task-1")

        self.store.dispatch(
            "task-1",
            Event.CANCEL,
            expected_version=old["version"]
        )

        with self.assertRaises(VersionConflict):
            self.store.dispatch(
                "task-1",
                Event.COMPLETE,
                expected_version=old["version"]
            )

    def test_history(self):
        self.store.dispatch(
            "task-1", Event.START
        )

        self.store.dispatch(
            "task-1", Event.COMPLETE
        )

        history = self.store.history("task-1")

        self.assertEqual(len(history), 2)

        self.assertEqual(
            history[-1]["new_state"],
            "COMPLETED"
        )

if __name__ == "__main__":
    unittest.main()
```

运行测试：

```bash
python -m unittest -v
```

预期结果：

| 测试 | 预期 |
|---|---|
| 正常完成 | PASS |
| 非法状态转换 | PASS |
| 越权审批 | PASS |
| 合法审批 | PASS |
| 终态保护 | PASS |
| 暂停与恢复 | PASS |
| 数据持久化 | PASS |
| 版本冲突 | PASS |
| 状态历史 | PASS |

本次未实际执行上述九项测试，因此这里是预期验收结果，不是实测报告。

## 十二、状态持久化不等于任务可恢复

这是初学 Agent 开发时很容易混淆的一个概念。

假设我们保存了以下数据：

```json
{
  "task_id": "task-001",
  "state": "RUNNING",
  "version": 3
}
```

当服务器重启时，我们确实知道任务处于运行中。

但是，我们不知道任务已经执行到哪一步，也不知道调用过哪些工具、哪些工具产生了外部副作用，以及下一步应该做什么。

因此，完整的恢复机制还需要 Checkpoint（检查点）。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>状态持久化</strong>
      <svg viewBox="0 0 150 125" width="100%">
        <rect x="10" y="10" width="130" height="100" rx="7" fill="#2563eb" fill-opacity=".09" stroke="#2563eb"></rect>

          <rect x="20" y="20" width="110" height="23" rx="4" fill="#2563eb" fill-opacity=".15"></rect>
          <text x="75" y="35" text-anchor="middle" font-size="11" fill="currentColor">Task ID</text>

          <rect x="20" y="49" width="110" height="23" rx="4" fill="#2563eb" fill-opacity=".15"></rect>
          <text x="75" y="64" text-anchor="middle" font-size="11" fill="currentColor">State</text>

          <rect x="20" y="78" width="110" height="23" rx="4" fill="#2563eb" fill-opacity=".15"></rect>
          <text x="75" y="93" text-anchor="middle" font-size="11" fill="currentColor">Version</text>

      </svg>
      <div class="d-caption">回答：任务目前处于什么状态？</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>Checkpoint</strong>
      <svg viewBox="0 0 150 125" width="100%">
        <rect x="10" y="5" width="130" height="115" rx="7" fill="#0d9488" fill-opacity=".09" stroke="#0d9488"></rect>

          <rect x="20" y="12" width="110" height="17" rx="3" fill="#0d9488" fill-opacity=".15"></rect>
          <text x="75" y="24" text-anchor="middle" font-size="10" fill="currentColor">执行步骤</text>

          <rect x="20" y="33" width="110" height="17" rx="3" fill="#0d9488" fill-opacity=".15"></rect>
          <text x="75" y="45" text-anchor="middle" font-size="10" fill="currentColor">消息上下文</text>

          <rect x="20" y="54" width="110" height="17" rx="3" fill="#0d9488" fill-opacity=".15"></rect>
          <text x="75" y="66" text-anchor="middle" font-size="10" fill="currentColor">工具调用记录</text>

          <rect x="20" y="75" width="110" height="17" rx="3" fill="#0d9488" fill-opacity=".15"></rect>
          <text x="75" y="87" text-anchor="middle" font-size="10" fill="currentColor">中间结果</text>

          <rect x="20" y="96" width="110" height="17" rx="3" fill="#0d9488" fill-opacity=".15"></rect>
          <text x="75" y="108" text-anchor="middle" font-size="10" fill="currentColor">待执行操作</text>

      </svg>
      <div class="d-caption">回答：任务应该从哪里继续执行？</div>
    </div>
  </div></div>
```

生产级 Checkpoint 还可能需要保存工具调用唯一标识、审批记录、剩余预算、模型配置、执行计划和任务租约。

即使保存了这些数据，也需要配合幂等机制和外部操作结果核对，才能安全地恢复任务。

本课暂时只实现状态持久化。完整 Checkpoint 将在后续状态持久化专题中学习。

## 十三、生产级状态机还需要考虑什么？

| 能力 | 本课实现情况 |
|---|---|
| 有限状态定义 | 已覆盖 |
| 合法转换规则 | 已覆盖 |
| 守卫条件 | 基础实现 |
| SQLite 持久化 | 已覆盖 |
| 事务与版本检查 | 已覆盖 |
| 成功转换历史 | 已覆盖 |
| 真实用户认证 | 未实现 |
| 完整审批记录 | 未实现 |
| Worker 租约 | 未实现 |
| 工具调用取消 | 未实现 |
| 事件幂等 | 未实现 |
| Checkpoint 恢复 | 未实现 |
| 外部操作补偿 | 未实现 |

特别需要注意的是，企业系统中通常不能把收到取消请求和任务真正停止混为一谈。

更完善的设计可以增加一个 `CANCELLING` 状态：

```svg
<svg viewBox="0 0 340 115" width="100%">

      <rect x="3" y="12" width="100" height="55" rx="7" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
      <text x="53" y="34" text-anchor="middle" font-size="10" font-weight="bold" fill="currentColor">RUNNING</text>
      <text x="53" y="52" text-anchor="middle" font-size="11" fill="currentColor">执行中</text>

      <rect x="120" y="12" width="100" height="55" rx="7" fill="#d97706" fill-opacity=".12" stroke="#d97706"></rect>
      <text x="170" y="34" text-anchor="middle" font-size="10" font-weight="bold" fill="currentColor">CANCELLING</text>
      <text x="170" y="52" text-anchor="middle" font-size="11" fill="currentColor">正在取消</text>

      <rect x="237" y="12" width="100" height="55" rx="7" fill="#64748b" fill-opacity=".12" stroke="#64748b"></rect>
      <text x="287" y="34" text-anchor="middle" font-size="10" font-weight="bold" fill="currentColor">CANCELLED</text>
      <text x="287" y="52" text-anchor="middle" font-size="11" fill="currentColor">已取消</text>

    <path d="M103 39 H117 M220 39 H234" stroke="#94a3b8" stroke-width="1.5"></path>
    <path d="M112 35 L117 39 L112 43 M229 35 L234 39 L229 43" stroke="#94a3b8" fill="none"></path>
    <text x="170" y="92" text-anchor="middle" font-size="11" fill="currentColor">发出取消信号 → 等待执行者确认停止</text>
  </svg>
```

这样，系统就不会在工具仍然执行的情况下，过早向用户宣称任务已经停止。

---

## 十四、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第18课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/4 必做</div></div><div class="d-box d-bar" style="background:var(--d-track);height:8px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:8px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **运行状态机案例（必做）**
      <div class="d-caption">能够完成启动、等待审批、批准和完成的全过程，最终版本为4。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **运行九项单元测试（必做）**
      <div class="d-caption">全部通过，保留真实测试输出。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **增加 CANCELLING 状态（必做）**
      <div class="d-caption">运行中的任务收到取消事件后先进入 CANCELLING，收到 CANCEL_ACK 后才进入 CANCELLED。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **绘制 Agent 状态机流程图（必做）**
      <div class="d-caption">包含正常完成、暂停恢复、人工审批、失败、取消及终态保护。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **增加事件幂等机制（选做）**
      <div class="d-caption">使用 event_id 作为唯一标识，重复提交同一事件不会重复更新状态。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **增加审批超时机制（选做）**
      <div class="d-caption">等待审批超过设定期限后，通过合法事件进入独立的超时状态或失败状态。</div>
    </span></label></div>
```

第三项必做作业尤其重要。你需要思考取消请求发出后，Worker 如何知道自己需要停止，以及 Worker 无法响应时，任务应该如何处理。

不要只增加一个枚举值就认为功能已经完成。还需要修改转换表，并增加相应的测试用例。

## 十五、本课知识总结

```svg
<svg viewBox="0 0 340 310" width="100%">
    <rect x="85" y="5" width="170" height="42" rx="8" fill="#7c3aed"></rect>
    <text x="170" y="23" font-size="14" font-weight="bold" fill="white" text-anchor="middle">Agent 状态机</text>
    <text x="170" y="39" font-size="10" fill="white" text-anchor="middle">生命周期控制</text>
    <path d="M170 47 V65 H82 V78 M170 65 H258 V78" fill="none" stroke="#94a3b8"></path>
    <rect x="8" y="78" width="148" height="32" rx="6" fill="#2563eb"></rect>
    <rect x="184" y="78" width="148" height="32" rx="6" fill="#0d9488"></rect>
    <text x="82" y="98" text-anchor="middle" font-size="12" fill="white">核心模型</text>
    <text x="258" y="98" text-anchor="middle" font-size="12" fill="white">工程保障</text>

      <rect x="8" y="122" width="148" height="25" rx="5" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="82" y="138" font-size="11" text-anchor="middle" fill="currentColor">State 状态</text>

      <rect x="8" y="153" width="148" height="25" rx="5" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="82" y="169" font-size="11" text-anchor="middle" fill="currentColor">Event 事件</text>

      <rect x="8" y="184" width="148" height="25" rx="5" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="82" y="200" font-size="11" text-anchor="middle" fill="currentColor">Transition 转换</text>

      <rect x="8" y="215" width="148" height="25" rx="5" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="82" y="231" font-size="11" text-anchor="middle" fill="currentColor">Guard 守卫条件</text>

      <rect x="8" y="246" width="148" height="25" rx="5" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="82" y="262" font-size="11" text-anchor="middle" fill="currentColor">Action 副作用</text>

      <rect x="184" y="122" width="148" height="25" rx="5" fill="#0d9488" fill-opacity=".1"></rect>
      <text x="258" y="138" font-size="11" text-anchor="middle" fill="currentColor">统一转换入口</text>

      <rect x="184" y="153" width="148" height="25" rx="5" fill="#0d9488" fill-opacity=".1"></rect>
      <text x="258" y="169" font-size="11" text-anchor="middle" fill="currentColor">权限校验</text>

      <rect x="184" y="184" width="148" height="25" rx="5" fill="#0d9488" fill-opacity=".1"></rect>
      <text x="258" y="200" font-size="11" text-anchor="middle" fill="currentColor">事务与版本控制</text>

      <rect x="184" y="215" width="148" height="25" rx="5" fill="#0d9488" fill-opacity=".1"></rect>
      <text x="258" y="231" font-size="11" text-anchor="middle" fill="currentColor">持久化与恢复</text>

      <rect x="184" y="246" width="148" height="25" rx="5" fill="#0d9488" fill-opacity=".1"></rect>
      <text x="258" y="262" font-size="11" text-anchor="middle" fill="currentColor">历史与审计</text>

    <rect x="8" y="285" width="324" height="22" rx="5" fill="#d97706" fill-opacity=".13"></rect>
    <text x="170" y="300" font-size="11" text-anchor="middle" fill="currentColor">模型可以提出行动，但不能绕过状态机</text>
  </svg>
```

请记住这三个区别：

- Agent Loop 负责推进任务，状态机负责约束任务。
- 状态持久化保存任务阶段，Checkpoint 保存可恢复的执行进度。
- 模型的自主决策属于概率性能力，状态转换规则属于确定性工程控制。

开发企业级 Agent，并不是要让模型拥有无限的自主权，而是让它在明确的业务规则、安全边界和生命周期约束内发挥自主决策能力。

## 十六、参考学习资料

| 资料 | 推荐阅读内容 |
|---|---|
| [W3C SCXML 标准](https://www.w3.org/TR/scxml/) | 状态机、事件、转换与执行语义 |
| [Python 3.11 Enum](https://docs.python.org/3.11/library/enum.html) | 枚举类型 |
| [Python 3.11 SQLite](https://docs.python.org/3.11/library/sqlite3.html) | 数据库连接与事务 |
| [SQLite Transaction](https://www.sqlite.org/lang_transaction.html) | BEGIN IMMEDIATE 与事务机制 |
| [SQLite Isolation](https://www.sqlite.org/isolation.html) | 数据库隔离与并发行为 |

本课使用稳定的 Python 标准库及 SQLite 基础功能，不依赖经常变化的模型 SDK。以上参考链接本次未进行实时网页核验。

## 十八、课后自测

```widget
<div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第18课知识测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5</div></div>
```

提交并查看答案解析

---
