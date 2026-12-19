---
lesson: 40
week: 6
day: 5
title: "任务规划：Agent 如何将复杂目标拆解成可执行步骤？"
duration: "70分钟"
license: CC-BY-NC-SA-4.0
---
# 第 40 课：任务规划：Agent 如何将复杂目标拆解成可执行步骤？
```widget
<div class="d-row" style=""><span style="font-size:.86em;">课程推送进度</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>40 / 84</strong></p></div>
```

47.62% · 推送进度不代表实际学习完成度

上一课，我们实现了一个能够保存任务状态、断点恢复的任务执行器。但是，执行器中的 STEPS 是由开发人员提前定义的。

如果用户提出一个事先没有预设执行流程的复杂任务，Agent 应该如何处理？如何决定先做什么、后做什么？如果执行过程中发现原来的方案不可行，又该怎么办？

这些就是今天要学习的任务规划（Planning）。

## 01. 学习目标

- 理解任务规划产生的原因，掌握任务分解、依赖关系、执行计划与重新规划的底层原理。
- 理解 ReAct、Plan-and-Execute、动态规划执行模式的区别及适用场景。
- 使用 Python 实现一个具有任务依赖校验、工具白名单、执行预算和重新规划能力的最小 Agent 原型。

| 学习环节 | 时间 |
|---|---|
| 基础概念 | 10分钟 |
| 规划机制与算法 | 20分钟 |
| 企业架构与案例 | 10分钟 |
| 编程实践 | 25分钟 |
| 自测与复盘 | 5分钟 |

---

## 02. 为什么 Agent 需要任务规划？

### 2.1 从传统软件开发说起

假设你的领导交给你一个任务：

> 调查最近一周订单接口响应变慢的原因，给出优化方案和风险评估。

作为软件开发者，你通常不会立即修改代码，而是先将目标拆解为多个具体任务。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="background:#8b5cf615;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>最终目标</strong><br/>调查订单接口性能问题</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><span style="font-size:.86em;">收集监控指标</span></div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><span style="font-size:.86em;">读取应用日志</span></div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><span style="font-size:.86em;">检查数据库慢查询</span></div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><span style="font-size:.86em;">检查近期代码变更</span></div>
      </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#3b82f615;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">综合证据，定位可能原因</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#16a34a12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">生成优化方案与风险报告</p></div></div>
```

你实际上完成了四件事：理解目标、分解任务、确定依赖关系、制定执行顺序。

Agent 的任务规划也是如此。

### 2.2 传统工作流与动态任务规划

| 对比维度 | 传统工作流 | Agent 动态规划 |
|---|---|---|
| 执行步骤 | 开发者预先定义 | 根据目标动态产生 |
| 执行顺序 | 预设规则决定 | 根据依赖与环境决定 |
| 异常处理 | 预设异常分支 | 可结合新信息调整方案 |
| 可预测性 | 较高 | 相对较低 |
| 灵活性 | 受预设流程限制 | 较高 |
| 测试难度 | 相对较低 | 相对较高 |
| 适用场景 | 固定审批、订单流程 | 研究、诊断、复杂分析 |

动态规划并不意味着 Agent 可以不受约束地自由行动。企业系统仍然需要对可用工具、权限、预算、任务终止条件进行明确限制。

---

## 03. 任务规划的核心概念

```svg
<svg viewBox="0 0 350 325" width="100%">

      <rect x="40" y="8" width="270" height="46" rx="7" fill="#8b5cf612" stroke="#8b5cf6"></rect>
      <text x="175" y="26" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Goal · 目标</text>
      <text x="175" y="42" text-anchor="middle" font-size="10" fill="currentColor">最终需要实现什么</text>
      <path d="M175 54 v18 m-4 -6 l4 6 l4 -6" stroke="#94a3b8" fill="none"></path>

      <rect x="40" y="72" width="270" height="46" rx="7" fill="#2563eb12" stroke="#2563eb"></rect>
      <text x="175" y="90" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Plan · 计划</text>
      <text x="175" y="106" text-anchor="middle" font-size="10" fill="currentColor">实现目标的行动方案</text>
      <path d="M175 118 v18 m-4 -6 l4 6 l4 -6" stroke="#94a3b8" fill="none"></path>

      <rect x="40" y="136" width="270" height="46" rx="7" fill="#0891b212" stroke="#0891b2"></rect>
      <text x="175" y="154" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Task · 子任务</text>
      <text x="175" y="170" text-anchor="middle" font-size="10" fill="currentColor">具有明确输入输出的工作单元</text>
      <path d="M175 182 v18 m-4 -6 l4 6 l4 -6" stroke="#94a3b8" fill="none"></path>

      <rect x="40" y="200" width="270" height="46" rx="7" fill="#d9770612" stroke="#d97706"></rect>
      <text x="175" y="218" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Action · 行动</text>
      <text x="175" y="234" text-anchor="middle" font-size="10" fill="currentColor">一次具体的工具调用或计算</text>
      <path d="M175 246 v18 m-4 -6 l4 6 l4 -6" stroke="#94a3b8" fill="none"></path>

      <rect x="40" y="264" width="270" height="46" rx="7" fill="#16a34a12" stroke="#16a34a"></rect>
      <text x="175" y="282" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Observation · 观察</text>
      <text x="175" y="298" text-anchor="middle" font-size="10" fill="currentColor">执行结果及环境反馈</text>

  </svg>
```

### 3.1 Goal：目标

目标描述的是最终希望达到的结果，而不是具体的执行方式。

例如，“生成一份订单接口性能分析报告”是目标；“执行 SQL 查询”只是可能采用的一项行动。

一个好的目标还应该包含验收标准。例如报告必须包含监控数据、问题假设、支持证据和优化风险。

### 3.2 Plan：计划

计划是一组用于实现目标的行动安排。它不仅可以包含步骤，还可以包含依赖关系、执行条件、资源预算以及失败处理策略。

### 3.3 Task：子任务

子任务是一个相对独立的工作单元。

```json
{
  "id": "task-03",
  "name": "分析数据库慢查询",
  "tool": "read_slow_queries",
  "depends_on": ["task-01"],
  "status": "pending"
}
```

### 3.4 Action：行动

Action 是实际发生的一次操作，例如调用查询接口、读取文件或执行计算。

一个 Task 可能需要多个 Action。

### 3.5 Observation：观察结果

Observation 是 Agent 执行行动后获得的反馈。

例如，监控工具返回：

```json
{
  "p95_latency_ms": 2300,
  "previous_p95_latency_ms": 420,
  "database_cpu_percent": 87
}
```

这些数据可以支持后续判断，但不能直接证明数据库就是性能问题的根本原因。

### 3.6 Replanning：重新规划

当执行结果与原来的假设不一致，或者某项任务无法执行时，Agent 可以根据已经获得的信息调整剩余计划。

重新规划不是简单地把所有任务再执行一遍，而是尽可能保留仍然有效的已完成任务和证据。

---

## 04. 任务依赖关系与 DAG

复杂任务并不总是按照固定的线性顺序执行。

例如，生成性能报告需要同时获得监控数据和应用日志，但这两项数据的收集工作可以相互独立。

```svg
<svg viewBox="0 0 350 310" width="100%">
    <g stroke="#94a3b8" stroke-width="1.5" fill="none">
      <path d="M175 48 V64 H85 V85 M175 64 H265 V85"></path>
      <path d="M85 125 V145 H175 V165 M265 125 V145 H175"></path>
      <path d="M175 205 V240"></path>
    </g>

      <rect x="100" y="8" width="150" height="40" rx="6" fill="#8b5cf615" stroke="#8b5cf6"></rect>
      <text x="175" y="33" text-anchor="middle" font-size="12" fill="currentColor">A · 理解问题</text>

      <rect x="10" y="85" width="150" height="40" rx="6" fill="#2563eb15" stroke="#2563eb"></rect>
      <text x="85" y="110" text-anchor="middle" font-size="12" fill="currentColor">B · 获取监控</text>

      <rect x="190" y="85" width="150" height="40" rx="6" fill="#2563eb15" stroke="#2563eb"></rect>
      <text x="265" y="110" text-anchor="middle" font-size="12" fill="currentColor">C · 获取日志</text>

      <rect x="100" y="165" width="150" height="40" rx="6" fill="#d9770615" stroke="#d97706"></rect>
      <text x="175" y="190" text-anchor="middle" font-size="12" fill="currentColor">D · 综合分析</text>

      <rect x="100" y="240" width="150" height="40" rx="6" fill="#16a34a15" stroke="#16a34a"></rect>
      <text x="175" y="265" text-anchor="middle" font-size="12" fill="currentColor">E · 生成报告</text>

    <text x="175" y="77" text-anchor="middle" font-size="10" fill="currentColor">可并行</text>
    <text x="175" y="302" text-anchor="middle" font-size="10" fill="currentColor">有向无环图（DAG）</text>
  </svg>
```

DAG 的英文全称是 Directed Acyclic Graph，即有向无环图。

它有两个重要特点：边具有方向，且不存在循环依赖。

例如，如果 A 必须等待 B 完成，而 B 又必须等待 A 完成，那么两个任务都无法开始。

### 4.1 拓扑排序

拓扑排序用于确定满足依赖关系的执行顺序。

一种常见方法是 Kahn 算法：统计每个节点的入度，优先处理入度为零的节点，再移除它们的出边，重复这个过程。

如果最终仍然存在无法处理的节点，则说明图中存在环。

在邻接表实现下，算法时间复杂度为：

$$
O(V+E)
$$

其中 V 表示任务数量，E 表示依赖关系数量。

### 4.2 交互实验：任务依赖调度

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">任务调度模拟器</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/5</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">▶️</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>A · 理解问题</strong></p><div class="d-caption">无前置依赖</div></div><button class="d-btn d-btn-outline" type="button"  data-bsid="b1">执行</button></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">🔒</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>B · 获取监控</strong></p><div class="d-caption">依赖：A</div></div><button class="d-btn d-btn-outline" type="button" disabled data-bsid="b2">执行</button></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">🔒</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>C · 获取日志</strong></p><div class="d-caption">依赖：A</div></div><button class="d-btn d-btn-outline" type="button" disabled data-bsid="b3">执行</button></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">🔒</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>D · 综合分析</strong></p><div class="d-caption">依赖：B、C</div></div><button class="d-btn d-btn-outline" type="button" disabled data-bsid="b4">执行</button></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">🔒</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>E · 生成报告</strong></p><div class="d-caption">依赖：D</div></div><button class="d-btn d-btn-outline" type="button" disabled data-bsid="b5">执行</button></div><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b6">重新实验</button></div>
```

完成 A 后，你可以先执行 B，也可以先执行 C。但只有 B 和 C 都完成后，D 才能开始。

注意，DAG 描述的是任务依赖关系，并不意味着任务执行器天然支持并发。并发调度是另外一项工程能力，我们会在第七周学习。

---

## 05. 三种重要的 Agent 规划模式

### 5.1 ReAct：边观察边行动

ReAct 将推理与行动结合起来，使模型能够根据环境反馈决定下一步操作。

```svg
<svg viewBox="0 0 350 270" width="100%">

      <rect x="65" y="8" width="220" height="36" rx="6" fill="#8b5cf615" stroke="#8b5cf6"></rect>
      <text x="175" y="31" text-anchor="middle" font-size="12" fill="currentColor">接收任务目标</text>
      <path d="M175 44 v21 m-4 -6 l4 6 l4 -6" stroke="#94a3b8" fill="none"></path>

      <rect x="65" y="65" width="220" height="36" rx="6" fill="#2563eb15" stroke="#2563eb"></rect>
      <text x="175" y="88" text-anchor="middle" font-size="12" fill="currentColor">决定下一步行动</text>
      <path d="M175 101 v21 m-4 -6 l4 6 l4 -6" stroke="#94a3b8" fill="none"></path>

      <rect x="65" y="122" width="220" height="36" rx="6" fill="#d9770615" stroke="#d97706"></rect>
      <text x="175" y="145" text-anchor="middle" font-size="12" fill="currentColor">调用工具</text>
      <path d="M175 158 v21 m-4 -6 l4 6 l4 -6" stroke="#94a3b8" fill="none"></path>

      <rect x="65" y="179" width="220" height="36" rx="6" fill="#0891b215" stroke="#0891b2"></rect>
      <text x="175" y="202" text-anchor="middle" font-size="12" fill="currentColor">获取观察结果</text>

    <path d="M285 197 H326 V83 H285 l6 -4 m-6 4 l6 4" stroke="#2563eb" fill="none" stroke-width="1.5"></path>
    <text x="322" y="145" font-size="10" text-anchor="middle" transform="rotate(-90 322 145)" fill="currentColor">继续迭代</text>
    <path d="M175 215 V232" stroke="#94a3b8"></path>
    <rect x="65" y="232" width="220" height="32" rx="6" fill="#16a34a12" stroke="#16a34a"></rect>
    <text x="175" y="252" text-anchor="middle" font-size="12" fill="currentColor">满足终止条件，输出结果</text>
  </svg>
```

它的优势是灵活，能够根据工具结果及时调整行动；缺点是缺乏显式的全局计划时，可能出现重复探索、目标偏移和成本不可控的问题。

ReAct 并不要求生产系统记录或展示模型的私有推理过程。工程上可以记录结构化行动决策、工具调用、观察结果与状态变化。

### 5.2 Plan-and-Execute：先规划，再执行

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#8b5cf615;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">用户目标</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Planner</strong></p><div class="d-caption">生成完整任务计划</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="flex-wrap:wrap;justify-content:center;"><span style="font-size:.86em;">Task A</span><span class="d-icon" style="font-size:0.9em;">→</span><span style="font-size:.86em;">Task B</span><span class="d-icon" style="font-size:0.9em;">→</span><span style="font-size:.86em;">Task C</span></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Executor</strong></p><div class="d-caption">按照计划执行任务</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#16a34a12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">最终结果</p></div></div>
```

这种模式将规划和执行分离。规划器可以使用较强的模型，执行器则可以使用较低成本的模型或确定性程序。

它的优势是计划更加明确，便于审查和控制；缺点是初始计划可能建立在错误假设之上。

### 5.3 Plan-Execute-Replan：动态重新规划

这种模式在计划执行过程中引入结果检查机制。

```svg
<svg viewBox="0 0 350 320" width="100%">

      <rect x="45" y="8" width="210" height="36" rx="6" fill="#8b5cf615" stroke="#8b5cf6"></rect>
      <text x="150" y="31" text-anchor="middle" font-size="12" fill="currentColor">Planner · 制定计划</text>
      <path d="M150 44 v21" stroke="#94a3b8"></path>

      <rect x="45" y="65" width="210" height="36" rx="6" fill="#0891b215" stroke="#0891b2"></rect>
      <text x="150" y="88" text-anchor="middle" font-size="12" fill="currentColor">Validator · 校验计划</text>
      <path d="M150 101 v21" stroke="#94a3b8"></path>

      <rect x="45" y="122" width="210" height="36" rx="6" fill="#2563eb15" stroke="#2563eb"></rect>
      <text x="150" y="145" text-anchor="middle" font-size="12" fill="currentColor">Executor · 执行任务</text>
      <path d="M150 158 v21" stroke="#94a3b8"></path>

    <polygon points="150,179 242,213 150,247 58,213" fill="#d9770612" stroke="#d97706"></polygon>
    <text x="150" y="210" font-size="11" text-anchor="middle" fill="currentColor">结果是否满足</text>
    <text x="150" y="224" font-size="11" text-anchor="middle" fill="currentColor">任务要求？</text>
    <path d="M242 213 H314 V26 H255 l6 -4 m-6 4 l6 4" stroke="#dc2626" fill="none" stroke-width="1.5"></path>
    <text x="279" y="204" font-size="10" text-anchor="middle" fill="#dc2626">否</text>
    <text x="309" y="116" font-size="10" text-anchor="middle" transform="rotate(-90 309 116)" fill="currentColor">预算内重新规划</text>
    <path d="M150 247 V275" stroke="#16a34a"></path>
    <text x="160" y="265" font-size="10" fill="#16a34a">是</text>
    <rect x="45" y="275" width="210" height="36" rx="6" fill="#16a34a12" stroke="#16a34a"></rect>
    <text x="150" y="298" font-size="12" text-anchor="middle" fill="currentColor">完成或继续剩余任务</text>
  </svg>
```

如果 Agent 无法读取数据库慢查询日志，可以尝试获取已有的 APM 链路数据作为替代证据，但必须说明证据缺失，不能凭空生成慢查询记录。

### 5.4 三种模式对比

| 维度 | ReAct | Plan-and-Execute | 动态重新规划 |
|---|---|---|---|
| 初始全局计划 | 非必需 | 有 | 有 |
| 环境适应性 | 高 | 较低 | 高 |
| 计划可审查性 | 相对较低 | 高 | 高 |
| 工程复杂度 | 中 | 中 | 高 |
| 成本控制 | 需要额外限制 | 相对容易 | 需要预算机制 |
| 适用场景 | 探索式问答 | 明确的复杂任务 | 长时间复杂任务 |

这三种模式并不是严格互斥的。一套企业 Agent 系统可以使用全局规划器，并在每个子任务内部使用 ReAct 循环。

---

## 06. 规划器的底层工作原理

### 6.1 LLM 并不是传统意义上的规划求解器

传统 AI 规划可以使用形式化的状态、行动、前置条件和目标条件，通过搜索算法寻找满足约束的行动序列。

而基于 LLM 的规划器，通常是根据用户目标、工具描述和上下文生成候选计划。

它具有处理自然语言任务的优势，但不能天然保证计划正确、可执行或者最优。

因此，企业级 Agent 不应该采用下面这种架构：

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;justify-content:center;"><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p">LLM</p></div><span class="d-icon">→</span><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p">计划</p></div><span class="d-icon">→</span><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p">直接执行</p></div></div><div class="d-caption">缺少权限、依赖关系与执行条件校验。</div></div>
```

更加合理的架构是让模型提出计划，由确定性程序判断计划是否合法。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#8b5cf615;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">LLM 生成候选计划</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>确定性校验器</strong></p><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
          <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Schema 校验</span></div>
        </div><div class="d-grid-item">
          <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">工具白名单</span></div>
        </div><div class="d-grid-item">
          <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">依赖关系检查</span></div>
        </div><div class="d-grid-item">
          <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">权限检查</span></div>
        </div><div class="d-grid-item">
          <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">执行预算</span></div>
        </div><div class="d-grid-item">
          <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">业务规则</span></div>
        </div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#16a34a12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">合法计划进入执行器</p></div></div>
```

**LLM 负责提出候选方案，Runtime 负责决定哪些操作可以真正执行。**

### 6.2 规划粒度

任务拆解得太粗，执行器无法判断任务是否完成；拆解得太细，又会增加模型调用、状态管理和调度成本。

| 粒度 | 示例 | 问题 |
|---|---|---|
| 太粗 | 解决公司所有性能问题 | 范围不明确 |
| 合理 | 获取订单接口过去7天的 P95 延迟 | 输入输出明确 |
| 太细 | 逐字符读取每条日志 | 调度成本过高 |

一个合理的任务单元通常具有明确输入、可执行工具、可验证输出和适当的失败边界。

---

## 07. 重新规划与重试有什么区别？

这两个概念在 Agent 开发中非常容易混淆。

| 概念 | 重试 Retry | 重新规划 Replan |
|---|---|---|
| 目的 | 再次执行原操作 | 改变后续执行方案 |
| 任务目标 | 通常不变 | 通常不变 |
| 执行方法 | 通常不变 | 可以改变 |
| 典型原因 | 临时网络故障 | 原方案不可行 |
| 示例 | 再次请求监控接口 | 改用备用监控数据源 |

假设 Agent 无法读取日志：

- 网络请求超时：可能适合有限次数的重试。
- 日志服务已经下线：可能需要重新规划。
- 用户没有读取日志的权限：不能通过重新规划绕过权限限制。
- 所有合法数据源都不可用：应该报告无法完成或证据不足。

### 7.1 交互实验：观察重新规划

任务规划决策模拟器
改变环境条件，观察合理的执行策略。

- 所有数据源正常

- 日志接口临时超时

- 日志服务永久不可用

- 用户无权访问日志

---

---

## 08. 企业级任务规划架构

```svg
<svg viewBox="0 0 350 465" width="100%">
    <rect x="90" y="8" width="170" height="34" rx="6" fill="#64748b12" stroke="#94a3b8"></rect>
    <text x="175" y="29" text-anchor="middle" font-size="12" fill="currentColor">用户目标 / 业务需求</text>
    <path d="M175 42 V62" stroke="#94a3b8"></path>
    <rect x="65" y="62" width="220" height="40" rx="6" fill="#8b5cf615" stroke="#8b5cf6"></rect>
    <text x="175" y="79" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Planner</text>
    <text x="175" y="93" text-anchor="middle" font-size="10" fill="currentColor">目标分解与候选计划生成</text>
    <path d="M175 102 V122" stroke="#94a3b8"></path>
    <rect x="65" y="122" width="220" height="40" rx="6" fill="#0891b212" stroke="#0891b2"></rect>
    <text x="175" y="139" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Plan Validator</text>
    <text x="175" y="153" text-anchor="middle" font-size="10" fill="currentColor">依赖 / 权限 / 预算 / Schema</text>
    <path d="M175 162 V182" stroke="#94a3b8"></path>
    <rect x="65" y="182" width="220" height="40" rx="6" fill="#2563eb15" stroke="#2563eb"></rect>
    <text x="175" y="199" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Scheduler</text>
    <text x="175" y="213" text-anchor="middle" font-size="10" fill="currentColor">依赖调度与任务领取</text>
    <path d="M175 222 V242 H85 V260 M175 242 H265 V260" stroke="#94a3b8" fill="none"></path>
    <rect x="10" y="260" width="150" height="44" rx="6" fill="#d9770615" stroke="#d97706"></rect>
    <text x="85" y="278" text-anchor="middle" font-size="12" fill="currentColor">Executor</text>
    <text x="85" y="293" text-anchor="middle" font-size="10" fill="currentColor">模型与工具调用</text>
    <rect x="190" y="260" width="150" height="44" rx="6" fill="#16a34a12" stroke="#16a34a"></rect>
    <text x="265" y="278" text-anchor="middle" font-size="12" fill="currentColor">State Store</text>
    <text x="265" y="293" text-anchor="middle" font-size="10" fill="currentColor">计划版本与任务状态</text>
    <path d="M85 304 V324 H175 V342 M265 304 V324 H175" stroke="#94a3b8" fill="none"></path>
    <rect x="65" y="342" width="220" height="42" rx="6" fill="#0891b212" stroke="#0891b2"></rect>
    <text x="175" y="359" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Result Evaluator</text>
    <text x="175" y="374" text-anchor="middle" font-size="10" fill="currentColor">结果验证与重新规划决策</text>
    <path d="M285 363 H335 V82 H285 l6 -4 m-6 4 l6 4" stroke="#d97706" fill="none"></path>
    <text x="330" y="215" transform="rotate(-90 330 215)" text-anchor="middle" font-size="10" fill="currentColor">必要时重新规划</text>
    <path d="M175 384 V410" stroke="#94a3b8"></path>
    <rect x="65" y="410" width="220" height="42" rx="6" fill="#16a34a12" stroke="#16a34a"></rect>
    <text x="175" y="427" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Final Result</text>
    <text x="175" y="442" text-anchor="middle" font-size="10" fill="currentColor">结果 / 证据 / 未完成事项</text>
  </svg>
```

| 模块 | 核心职责 |
|---|---|
| Planner | 将目标转换为候选任务计划 |
| Validator | 拒绝非法、越权或不可执行的计划 |
| Scheduler | 选择满足依赖条件的任务 |
| Executor | 调用模型或业务工具 |
| State Store | 保存计划版本、状态及执行结果 |
| Evaluator | 判断结果是否满足验收要求 |
| Budget Manager | 限制步骤数、时间、费用及重规划次数 |

上一课学习的 State Manager 在这里发挥重要作用：重新规划之前，需要知道哪些任务已经完成，哪些结果仍然有效，哪些任务需要替换。

---

## 09. 企业案例：生产故障诊断 Agent

假设公司希望开发一个只读的生产故障诊断助手。

用户输入：

> 调查订单服务最近一周响应时间增长的原因，生成诊断报告。

Agent 可使用的工具如下：

| 工具 | 用途 | 权限 |
|---|---|---|
| `read_metrics` | 查询监控指标 | 只读 |
| `read_logs` | 获取应用日志 | 只读 |
| `read_apm` | 获取链路监控数据 | 只读 |
| `analyze` | 综合已有证据 | 本地计算 |
| `report` | 生成诊断报告 | 本地输出 |

如果日志服务不可用，规划器可以尝试使用授权的 APM 数据作为替代信息来源。

但它不能擅自重启生产服务、修改数据库索引、部署新代码或扩大自身权限。

即使 Agent 判断某个 SQL 查询可能是问题原因，也只能提出建议，真正的生产变更必须经过企业授权与审批流程。

---

## 10. 编程实践：实现最小任务规划 Agent

### 10.1 技术选型

| 项目 | 选择 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| 规划器 | Mock，可替换 |
| 调度算法 | DAG 拓扑调度 |
| 模型 API Key | 不需要 |
| 执行方式 | 串行 |
| 状态存储 | 内存，教学原型 |

今天重点学习规划器、校验器和执行器之间的关系，因此暂时不重复上一课的 SQLite 实现。

项目结构：

```text
day40/
├── planner.py
└── test_planner.py
```

### 10.2 实现规划器与计划校验器

创建 `planner.py`。

```python
import argparse
from dataclasses import dataclass
from collections import deque

@dataclass(frozen=True)
class Task:
    id: str
    tool: str
    deps: tuple[str, ...] = ()

ALLOWED_TOOLS = {
    "read_metrics",
    "read_logs",
    "read_apm",
    "analyze",
    "report",
}

class SourceUnavailable(Exception):
    pass

def validate_plan(plan, allowed=ALLOWED_TOOLS):
    tasks = {task.id: task for task in plan}

    if len(tasks) != len(plan):
        raise ValueError("Duplicate task ID")

    if not plan:
        raise ValueError("Empty plan")

    indegree = {task.id: 0 for task in plan}
    edges = {task.id: [] for task in plan}

    for task in plan:
        if task.tool not in allowed:
            raise ValueError(
                f"Forbidden tool: {task.tool}"
            )

        if len(set(task.deps)) != len(task.deps):
            raise ValueError("Duplicate dependency")

        for dep in task.deps:
            if dep not in tasks:
                raise ValueError(
                    f"Unknown dependency: {dep}"
                )

            indegree[task.id] += 1
            edges[dep].append(task.id)

    ready = deque(
        key for key, value in indegree.items()
        if value == 0
    )

    order = []

    while ready:
        current = ready.popleft()
        order.append(current)

        for child in edges[current]:
            indegree[child] -= 1

            if indegree[child] == 0:
                ready.append(child)

    if len(order) != len(plan):
        raise ValueError("Cyclic dependency")

    return order

def mock_plan(goal):
    if not goal.strip():
        raise ValueError("Goal cannot be empty")

    return [
        Task("metrics", "read_metrics"),
        Task("logs", "read_logs"),
        Task(
            "analysis",
            "analyze",
            ("metrics", "logs")
        ),
        Task(
            "report",
            "report",
            ("analysis",)
        ),
    ]

def mock_replan(plan, failed_task):
    if failed_task.tool != "read_logs":
        raise ValueError("No fallback available")

    # 保持任务ID和依赖关系不变，
    # 仅替换尚未完成任务的数据源。
    return [
        Task(task.id, "read_apm", task.deps)
        if task.id == failed_task.id
        else task
        for task in plan
    ]

class Executor:

    def __init__(self, logs_available=True):
        self.logs_available = logs_available

    def execute(self, task, inputs):
        if task.tool == "read_metrics":
            return {
                "source": "metrics",
                "p95_ms": 2300,
                "baseline_ms": 420,
            }

        if task.tool == "read_logs":
            if not self.logs_available:
                raise SourceUnavailable(
                    "Log service unavailable"
                )

            return {
                "source": "logs",
                "observation": "Database timeout"
            }

        if task.tool == "read_apm":
            return {
                "source": "apm",
                "observation": "Slow database spans",
                "limitation": "Application logs unavailable"
            }

        if task.tool == "analyze":
            return {
                "hypothesis": "Database latency",
                "verified": False,
                "evidence": inputs,
            }

        if task.tool == "report":
            return {
                "status": "draft",
                "requires_review": True,
                "analysis": inputs,
            }

        raise ValueError("Unknown tool")

class Agent:

    def __init__(
        self,
        executor,
        planner=mock_plan,
        replanner=mock_replan,
        max_steps=10,
        max_replans=2,
    ):
        self.executor = executor
        self.planner = planner
        self.replanner = replanner
        self.max_steps = max_steps
        self.max_replans = max_replans

    def run(self, goal):
        plan = self.planner(goal)
        results = {}
        events = []
        steps = 0
        replans = 0

        while True:
            order = validate_plan(plan)
            tasks = {task.id: task for task in plan}

            pending = [
                task_id for task_id in order
                if task_id not in results
            ]

            if not pending:
                return {
                    "status": "SUCCEEDED",
                    "results": results,
                    "events": events,
                    "steps": steps,
                    "replans": replans,
                }

            if steps >= self.max_steps:
                return {
                    "status": "BUDGET_EXCEEDED",
                    "results": results,
                    "events": events,
                }

            task = tasks[pending[0]]

            inputs = {
                dep: results[dep]
                for dep in task.deps
            }

            steps += 1

            try:
                results[task.id] = (
                    self.executor.execute(task, inputs)
                )

                events.append(
                    f"COMPLETED:{task.id}:{task.tool}"
                )

            except SourceUnavailable:
                events.append(
                    f"FAILED:{task.id}:{task.tool}"
                )

                if replans >= self.max_replans:
                    return {
                        "status": "FAILED",
                        "results": results,
                        "events": events,
                    }

                candidate = self.replanner(plan, task)
                validate_plan(candidate)

                new_tasks = {
                    item.id: item for item in candidate
                }

                # 本课采用保守策略：
                # 不允许修改已经完成的任务定义。
                for task_id in results:
                    if new_tasks.get(task_id) != tasks[task_id]:
                        raise ValueError(
                            "Completed task modified"
                        )

                plan = candidate
                replans += 1

                events.append(
                    f"REPLAN:{replans}"
                )

if __name__ == "__main__":
    import json

    parser = argparse.ArgumentParser()
    parser.add_argument("--logs-down", action="store_true")
    args = parser.parse_args()

    agent = Agent(
        Executor(
            logs_available=not args.logs_down
        )
    )

    result = agent.run("调查订单接口性能问题")

    print(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2
        )
    )
```

### 10.3 启动项目

```bash
mkdir day40
cd day40

python3 -m venv .venv
source .venv/bin/activate
```

保存上述代码，然后运行：

```bash
python planner.py
```

正常情况下，预期执行事件为：

```text
COMPLETED:metrics:read_metrics
COMPLETED:logs:read_logs
COMPLETED:analysis:analyze
COMPLETED:report:report
```

接下来模拟日志服务不可用：

```bash
python planner.py --logs-down
```

预期事件：

```text
COMPLETED:metrics:read_metrics
FAILED:logs:read_logs
REPLAN:1
COMPLETED:logs:read_apm
COMPLETED:analysis:analyze
COMPLETED:report:report
```

注意，已经完成的 `metrics` 任务不会重新执行。

这里保留了 `logs` 这个任务 ID，是为了简化教学中的依赖管理。实际项目更适合使用 `diagnostic_evidence` 之类不绑定具体数据源的逻辑任务名称。

### 10.4 代码执行过程

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;font-weight:600;">1</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>mock_plan()</strong></p><div class="d-caption">生成候选任务列表</div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;"><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;font-weight:600;">2</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>validate_plan()</strong></p><div class="d-caption">校验工具与依赖，执行拓扑排序</div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;"><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;font-weight:600;">3</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Agent.run()</strong></p><div class="d-caption">选择尚未完成且依赖满足的任务</div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;"><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;font-weight:600;">4</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Executor.execute()</strong></p><div class="d-caption">执行工具并保存结果</div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;"><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;font-weight:600;">5</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>mock_replan()</strong></p><div class="d-caption">数据源不可用时替换失败任务</div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;"><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;font-weight:600;">6</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>validate_plan()</strong></p><div class="d-caption">重新验证修改后的计划</div></div></div></div>
```

`mock_plan()` 并不是真正具有通用任务分解能力的 AI 规划器，它只返回预设计划。

我们通过依赖注入，将规划器作为可替换组件传入 Agent。后续可以将它替换为真实模型调用，并保留相同的计划校验和执行机制。

---

## 11. 自动化测试

创建 `test_planner.py`。

```python
import unittest

from planner import (
    Task,
    Agent,
    Executor,
    validate_plan,
)

class PlanningTests(unittest.TestCase):

    def test_valid_plan(self):
        plan = [
            Task("b", "report", ("a",)),
            Task("a", "read_metrics"),
        ]

        self.assertEqual(
            validate_plan(plan),
            ["a", "b"]
        )

    def test_cycle_rejected(self):
        plan = [
            Task("a", "analyze", ("b",)),
            Task("b", "report", ("a",)),
        ]

        with self.assertRaises(ValueError):
            validate_plan(plan)

    def test_unknown_dependency(self):
        with self.assertRaises(ValueError):
            validate_plan([
                Task("a", "report", ("missing",))
            ])

    def test_forbidden_tool(self):
        with self.assertRaises(ValueError):
            validate_plan([
                Task("a", "restart_production")
            ])

    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            validate_plan([
                Task("a", "read_metrics"),
                Task("a", "read_logs"),
            ])

    def test_normal_execution(self):
        result = Agent(Executor()).run("诊断")

        self.assertEqual(
            result["status"], "SUCCEEDED"
        )

        self.assertEqual(result["replans"], 0)
        self.assertEqual(result["steps"], 4)

    def test_replanning(self):
        agent = Agent(
            Executor(logs_available=False)
        )

        result = agent.run("诊断")

        self.assertEqual(
            result["status"], "SUCCEEDED"
        )

        self.assertEqual(result["replans"], 1)

        self.assertEqual(
            result["results"]["logs"]["source"],
            "apm"
        )

        self.assertEqual(
            result["events"].count(
                "COMPLETED:metrics:read_metrics"
            ),
            1
        )

    def test_step_budget(self):
        result = Agent(
            Executor(),
            max_steps=1
        ).run("诊断")

        self.assertEqual(
            result["status"],
            "BUDGET_EXCEEDED"
        )

    def test_replan_budget(self):
        result = Agent(
            Executor(logs_available=False),
            max_replans=0
        ).run("诊断")

        self.assertEqual(
            result["status"], "FAILED"
        )

if __name__ == "__main__":
    unittest.main()
```

运行测试：

```bash
python -m unittest -v test_planner.py
```

预期结果：

```text
Ran 9 tests

OK
```

本次没有实际执行上述源码与测试，因此这里提供的是预期结果，而非真实测试通过报告。

---

## 12. 如何控制 Agent 的规划成本？

动态规划的一个典型风险是：Agent 为了完成任务不断生成新计划，最终消耗大量 Token，却没有产生有效结果。

假设每次规划、执行、评估都需要模型调用，那么一个任务的费用可能远高于普通问答。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Agent 规划成本计算器</div><div class="d-caption">教学估算：假设每个子任务调用一次模型，每次重新规划增加指定数量的任务，不含独立评估、缓存和工具费用。</div><div class="d-row" style=""><span class="d-label">初始子任务数量</span><div style="flex:1;min-width:4px"></div><span style="font-weight:600;">8</span></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">8</span></div><input type="range" class="d-slider-input" min="1" max="30" step="0.29" value="8" style="--fill:24.14%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">重新规划次数</span><div style="flex:1;min-width:4px"></div><span style="font-weight:600;">2</span></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">2</span></div><input type="range" class="d-slider-input" min="0" max="10" step="0.1" value="2" style="--fill:20.00%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">每次重规划新增任务</span><div style="flex:1;min-width:4px"></div><span style="font-weight:600;">3</span></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">3</span></div><input type="range" class="d-slider-input" min="1" max="10" step="0.09" value="3" style="--fill:22.22%" data-sid="c3" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">每次调用输入 Token</span><div style="flex:1;min-width:4px"></div><span style="font-weight:600;">2000</span></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">2000</span></div><input type="range" class="d-slider-input" min="500" max="20000" step="500" value="2000" style="--fill:7.69%" data-sid="c4" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">每次调用输出 Token</span><div style="flex:1;min-width:4px"></div><span style="font-weight:600;">500</span></div><div class="d-slider-wrap" data-slider="c5"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c5">500</span></div><input type="range" class="d-slider-input" min="100" max="5000" step="100" value="500" style="--fill:8.16%" data-sid="c5" aria-label="滑块"/></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <span class="d-label">输入价格（元/百万 Token）</span>
      <input class="d-field d-input" type="number" data-sid="c6" value="3" placeholder=""/>
    </div><div class="d-grid-item">
      <span class="d-label">输出价格（元/百万 Token）</span>
      <input class="d-field d-input" type="number" data-sid="c7" value="15" placeholder=""/>
    </div></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">模型调用次数</div>
      <div class="d-title" style="font-size:1.55em">17</div>
    </div><div class="d-grid-item">
      <div class="d-caption">预计模型费用</div>
      <div class="d-title" style="font-size:1.55em">¥0.2295</div>
    </div><div class="d-grid-item">
      <div class="d-caption">累计输入 Token</div>
      **34,000**
    </div><div class="d-grid-item">
      <div class="d-caption">累计输出 Token</div>
      **8,500**
    </div></div><div class="d-caption">默认价格为虚构教学参数，不代表任何真实模型的报价。</div></div>
```

企业级 Agent 应该在 Runtime 层控制最大执行步骤、最大重规划次数、Token 预算、任务截止时间以及工具调用次数。

不能只在 Prompt 中告诉模型“不要浪费 Token”，因为这不是可靠的工程约束。

---

## 13. 当前原型距离生产系统还有多远？

| 能力 | 教学代码状态 |
|---|---|
| 规划器接口 | 已编写 |
| 任务依赖校验 | 已编写 |
| 拓扑排序 | 已编写 |
| 工具白名单 | 已编写 |
| 循环依赖检测 | 已编写 |
| 数据源替换 | 已编写 |
| 已完成任务保护 | 已编写 |
| 执行步骤预算 | 已编写 |
| 重新规划预算 | 已编写 |
| 真实 LLM 规划 | 未实现 |
| 计划版本持久化 | 未实现 |
| 结果质量自动评估 | 未实现 |
| 并发任务调度 | 未实现 |
| 用户级权限控制 | 未实现 |
| 真实费用与超时控制 | 未实现 |
| 人工审批 | 未实现 |

还有一个值得注意的问题：本课的代码只允许保留已完成任务的定义，没有实现完整的结果失效机制。

假设任务 A 的结果发生变化，而任务 B、C 已经基于旧结果完成，那么 B、C 可能需要重新执行。生产系统应当通过结果版本、依赖追踪和失效传播机制处理这种情况。

此外，代码中的 `SUCCEEDED` 只表示教学计划中的任务均已执行完成，并不代表性能问题已经得到真实验证。

任务执行成功与业务目标达成，是两个不同的概念。

---

## 14. 每日作业

```widget
<div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第40课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/6</div></div>
```

复制作业记录

建议重点完成第四项和第六项。它们能够帮助你将传统软件开发中的任务调度、状态管理和业务审批经验，与 Agent 的动态规划机制结合起来。

---

## 15. 课后自测

提交自测

---

## 16. 本课知识结构图

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Agent Planning</strong></p><div class="d-caption">从自然语言目标到可控的任务执行</div></div><svg viewBox="0 0 340 25" width="100%" height="25px">
    <path d="M170 0 V12 H85 V25 M170 12 H255 V25" stroke="currentColor" opacity=".4" fill="none"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **任务建模**

            <span style="font-size:.86em;">· Goal / Plan / Task</span>

            <span style="font-size:.86em;">· Action / Observation</span>

            <span style="font-size:.86em;">· 验收条件</span>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **依赖调度**

            <span style="font-size:.86em;">· DAG</span>

            <span style="font-size:.86em;">· 拓扑排序</span>

            <span style="font-size:.86em;">· 循环依赖检测</span>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **规划模式**

            <span style="font-size:.86em;">· ReAct</span>

            <span style="font-size:.86em;">· Plan-and-Execute</span>

            <span style="font-size:.86em;">· Replanning</span>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **运行控制**

            <span style="font-size:.86em;">· 计划校验</span>

            <span style="font-size:.86em;">· 执行预算</span>

            <span style="font-size:.86em;">· 终止条件</span>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **状态管理**

            <span style="font-size:.86em;">· 计划版本</span>

            <span style="font-size:.86em;">· 已完成结果</span>

            <span style="font-size:.86em;">· 依赖失效</span>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **企业安全**

            <span style="font-size:.86em;">· 工具白名单</span>

            <span style="font-size:.86em;">· 权限边界</span>

            <span style="font-size:.86em;">· 人工审批</span>

        </div>
      </div></div></div>
```

今天最重要的认知是：**任务规划不是让模型拥有无限自主权，而是让模型在明确的工程约束下，动态提出实现目标的行动方案。**

---

## 17. 参考论文与技术资料

| 资料 | 推荐阅读内容 |
|---|---|
| [ReAct: Synergizing Reasoning and Acting in Language Models（2022）](https://arxiv.org/abs/2210.03629) | 推理与行动结合的基本思想 |
| [Plan-and-Solve Prompting（2023）](https://arxiv.org/abs/2305.04091) | 先制定计划再解决问题 |
| [LLMCompiler（2023）](https://arxiv.org/abs/2312.04511) | 工具任务依赖与并行执行 |
| [On the Planning Abilities of Large Language Models（2023）](https://arxiv.org/abs/2305.15771) | LLM 规划能力及其局限性 |
| [Python 3.11 graphlib 官方文档](https://docs.python.org/3.11/library/graphlib.html) | 拓扑排序的标准库实现 |
| [Anthropic：Building effective agents（2024）](https://www.anthropic.com/research/building-effective-agents) | 工作流与 Agent 架构设计 |

本课使用稳定的 Python 标准库，没有引入频繁变化的模型 SDK。以上参考资料未进行本次实时网页核验；课程中的模块划分和 Mock 实现属于教学设计，并非某个框架的官方架构。

---

## 参考答案

| 题号 | 答案 | 核心知识点 |
|---|---|---|
| 1 | B | 计划合法性校验 |
| 2 | C | DAG 循环依赖 |
| 3 | D | 重新规划与权限边界 |
| 4 | A | 任务结果复用与失效 |
| 5 | B | 业务验收与执行状态 |
