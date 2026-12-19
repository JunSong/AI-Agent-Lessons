---
lesson: 41
week: 6
day: 6
title: "Human-in-the-loop：如何让人类参与 Agent 的决策与执行？"
duration: "65分钟"
license: CC-BY-NC-SA-4.0
---
# 第 41 课：Human-in-the-loop：如何让人类参与 Agent 的决策与执行？
```widget
<div class="d-row" style=""><span style="font-size:.86em;">课程推送进度</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>41 / 84</strong></p></div>
```

48.81% · 课程推送进度不等于实际学习完成度

上一课，我们学习了如何让 Agent 自主制定计划、执行任务，以及根据环境反馈重新规划。

但是，如果 Agent 具备了修改数据库、发送邮件、操作生产环境、发起退款的能力，我们是否应该允许它自主执行所有操作？

显然，企业需要的不只是一个能够自主完成任务的 Agent，还需要一个**自主能力可控、执行过程可干预、操作责任可追溯的 Agent**。

这就是今天要学习的 Human-in-the-loop（HITL，人在环路）。

## 01. 学习目标

- 理解 HITL 的产生背景、运行机制，以及它与传统人工审批的区别。
- 掌握 Agent 暂停、人工审批、状态持久化、恢复执行的完整技术链路。
- 使用 Python 和 SQLite 实现一个能够跨进程保存审批状态、拒绝重复审批的最小 Agent 原型。

| 学习环节 | 预计时间 |
|---|---|
| 基础概念 | 10分钟 |
| 底层运行机制 | 15分钟 |
| 企业架构与案例 | 10分钟 |
| 编程实践 | 25分钟 |
| 自测与复盘 | 5分钟 |

---

## 02. 为什么 Agent 需要人在环路？

### 2.1 自主能力越强，是否就越好？

假设我们开发了一个企业运维 Agent，并为它提供以下工具：

| 工具 | 功能 | 潜在影响 |
|---|---|---|
| `read_metrics` | 查询监控 | 较低 |
| `read_logs` | 查询日志 | 可能涉及敏感数据 |
| `restart_service` | 重启服务 | 业务中断 |
| `execute_sql` | 执行 SQL | 可能修改数据 |
| `deploy_release` | 发布新版本 | 生产环境变更 |

用户要求 Agent 解决订单接口响应缓慢的问题。

Agent 分析日志后，认为重启服务可能解决问题。但这个判断可能是错误的。如果直接执行，可能导致业务中断，甚至扩大故障范围。

这里存在三个不同层面的问题：

**能力问题：** Agent 是否能够正确判断重启服务有用？

**权限问题：** Agent 是否被允许重启服务？

**授权问题：** 即使 Agent 拥有该工具的使用权限，本次操作是否获得了必要的业务批准？

这三个问题不能混为一谈。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Agent 提出操作</strong></p><div class="d-caption">建议重启订单服务</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>能力与参数校验</strong></p><div class="d-caption">操作是否合理、参数是否合法？</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>权限校验</strong></p><div class="d-caption">当前用户和 Agent 是否有权执行？</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="background:#d9770612;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>人工授权</strong></p><div class="d-caption">本次高风险操作是否获得批准？</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#16a34a12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>执行操作并记录审计日志</strong></p></div></div>
```

人工审批不能代替权限校验。没有权限的操作，即使有人点击了批准，也不应该执行。

### 2.2 HITL 到底是什么？

Human-in-the-loop 是指在自动化系统的运行过程中，将人类判断、反馈或授权纳入系统的控制流程。

它并不局限于审批。

例如，Agent 可以在人类参与下修正任务目标、补充缺失信息、确认执行计划、审核生成结果，或者决定是否继续执行。

对于企业 Agent，我们主要关注如何将这种人类参与机制落实为可靠的软件架构。

---

## 03. 人类参与 AI 系统的三种模式

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box" style=""><p class="d-p"><strong>Human-in-the-loop（人在环路）</strong></p><svg viewBox="0 0 340 105" width="100%">
      <rect x="5" y="15" width="90" height="38" rx="6" fill="#2563eb15" stroke="#2563eb"></rect>
      <rect x="125" y="15" width="90" height="38" rx="6" fill="#d9770615" stroke="#d97706"></rect>
      <rect x="245" y="15" width="90" height="38" rx="6" fill="#16a34a15" stroke="#16a34a"></rect>
      <g fill="currentColor" font-size="12" text-anchor="middle">
        <text x="50" y="38">Agent</text><text x="170" y="38">人工确认</text><text x="290" y="38">执行操作</text>
      </g>
      <g stroke="#94a3b8" fill="none"><path d="M95 34 H125 l-6 -4 m6 4 l-6 4"></path><path d="M215 34 H245 l-6 -4 m6 4 l-6 4"></path></g>
      <path d="M170 53 V75" stroke="#dc2626"></path>
      <text x="170" y="91" fill="#dc2626" font-size="11" text-anchor="middle">拒绝则停止或调整计划</text>
    </svg><div class="d-caption">指定操作必须等待人类参与，例如退款审批、生产环境变更。</div></div><hr class="d-divider"/><div class="d-box" style=""><p class="d-p"><strong>Human-on-the-loop（人在监督环路）</strong></p><svg viewBox="0 0 340 115" width="100%">
      <rect x="115" y="4" width="110" height="32" rx="6" fill="#d9770615" stroke="#d97706"></rect>
      <rect x="20" y="65" width="110" height="35" rx="6" fill="#2563eb15" stroke="#2563eb"></rect>
      <rect x="210" y="65" width="110" height="35" rx="6" fill="#16a34a15" stroke="#16a34a"></rect>
      <g fill="currentColor" font-size="12" text-anchor="middle"><text x="170" y="24">人工监督</text><text x="75" y="87">Agent</text><text x="265" y="87">自动执行</text></g>
      <path d="M130 82 H210 l-6 -4 m6 4 l-6 4" stroke="#94a3b8" fill="none"></path>
      <path d="M170 36 V48 H75 V65 M170 48 H265 V65" stroke="#d97706" stroke-dasharray="4 3" fill="none"></path>
    </svg><div class="d-caption">系统默认自动运行，人类监控运行过程，必要时暂停或干预。</div></div><hr class="d-divider"/><div class="d-box" style=""><p class="d-p"><strong>Human-out-of-the-loop（人不在实时环路）</strong></p><svg viewBox="0 0 340 65" width="100%">
      <rect x="15" y="12" width="120" height="40" rx="6" fill="#2563eb15" stroke="#2563eb"></rect>
      <rect x="205" y="12" width="120" height="40" rx="6" fill="#16a34a15" stroke="#16a34a"></rect>
      <text x="75" y="36" font-size="12" text-anchor="middle" fill="currentColor">Agent</text>
      <text x="265" y="36" font-size="12" text-anchor="middle" fill="currentColor">自动执行</text>
      <path d="M135 32 H205 l-6 -4 m6 4 l-6 4" stroke="#94a3b8" fill="none"></path>
    </svg><div class="d-caption">单次运行不需要人工实时参与，例如低风险的文本分类、格式转换。</div></div></div>
```

| 对比维度 | In-the-loop | On-the-loop | Out-of-the-loop |
|---|---|---|---|
| 人工实时参与 | 指定节点必须参与 | 必要时干预 | 不需要 |
| 自动化程度 | 相对较低 | 较高 | 高 |
| 响应速度 | 受人工影响 | 较快 | 快 |
| 典型场景 | 付款、审批 | 系统监控 | 文本分类 |
| 主要风险 | 审批积压 | 监督不及时 | 错误自动扩散 |

这些术语在不同研究领域中的具体定义可能存在差异，上表采用企业 Agent 工程中的常见解释。

同一个 Agent 完全可以同时使用三种模式，而不是为整个系统只选择一种。

---

## 04. HITL 的五种应用场景

```widget
<div class="d-box" style=""><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">○</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Clarification · 信息补充</strong></p><span style="font-size:.86em;">场景：用户要求生成销售报表，但没有指定统计时间范围。</span><span style="color:var(--d-t2);font-size:.86em;">处理方式：暂停任务，请用户补充时间范围。</span></div></div><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">📋</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Plan Review · 计划审核</strong></p><span style="font-size:.86em;">场景：Agent 制定了包含生产环境操作的故障处理计划。</span><span style="color:var(--d-t2);font-size:.86em;">处理方式：在执行前由运维负责人审核计划。</span></div></div><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🛡️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Action Approval · 行动审批</strong></p><span style="font-size:.86em;">场景：客服 Agent 准备发起一笔退款。</span><span style="color:var(--d-t2);font-size:.86em;">处理方式：展示退款金额、订单及原因，等待批准。</span></div></div><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">📄</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Output Review · 结果审核</strong></p><span style="font-size:.86em;">场景：Agent 生成一份对外发布的企业公告。</span><span style="color:var(--d-t2);font-size:.86em;">处理方式：由人工审核内容后再发布。</span></div></div><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">⚠️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Exception Escalation · 异常升级</strong></p><span style="font-size:.86em;">场景：Agent 无法获取关键证据，或者多次执行失败。</span><span style="color:var(--d-t2);font-size:.86em;">处理方式：将任务与已有证据交给人工处理。</span></div></div></div>
```

今天的编程实践重点研究第三种：行动审批。这是企业 Agent 中非常重要的安全控制机制。

---

## 05. HITL 的底层运行机制

### 5.1 为什么不能简单使用 `input()`？

作为 Python 开发者，你可能想到：

```python
answer = input("是否批准操作？")

if answer == "yes":
    execute_action()
```

在命令行演示程序中，这种方式可以工作。但在企业服务中，它存在明显问题。

假设 Agent 运行在 FastAPI 服务中，而审批人需要两个小时后才能处理申请。

难道我们应该让 HTTP 请求、工作线程和 Agent 进程一直等待两个小时？

如果服务重启怎么办？如果审批人使用手机进行审批怎么办？如果两个审批人同时提交决定怎么办？

企业级 HITL 应当采用**持久化状态 + 异步审批事件 + 恢复执行**的方式。

### 5.2 Interrupt、Checkpoint 和 Resume

这三个概念是理解 HITL 的关键。

```svg
<svg viewBox="0 0 350 325" width="100%">

      <rect x="40" y="8" width="270" height="46" rx="7" fill="#2563eb12" stroke="#2563eb"></rect>
      <text x="175" y="26" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Agent 正常执行</text>
      <text x="175" y="42" text-anchor="middle" font-size="10" fill="currentColor">读取数据、生成操作建议</text>
      <path d="M175 54 v18 m-4 -6 l4 6 l4 -6" stroke="#94a3b8" fill="none"></path>

      <rect x="40" y="72" width="270" height="46" rx="7" fill="#d9770612" stroke="#d97706"></rect>
      <text x="175" y="90" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Interrupt · 中断</text>
      <text x="175" y="106" text-anchor="middle" font-size="10" fill="currentColor">遇到必须审批的操作</text>
      <path d="M175 118 v18 m-4 -6 l4 6 l4 -6" stroke="#94a3b8" fill="none"></path>

      <rect x="40" y="136" width="270" height="46" rx="7" fill="#0891b212" stroke="#0891b2"></rect>
      <text x="175" y="154" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Checkpoint · 检查点</text>
      <text x="175" y="170" text-anchor="middle" font-size="10" fill="currentColor">持久化任务状态和操作参数</text>
      <path d="M175 182 v18 m-4 -6 l4 6 l4 -6" stroke="#94a3b8" fill="none"></path>

      <rect x="40" y="200" width="270" height="46" rx="7" fill="#8b5cf612" stroke="#8b5cf6"></rect>
      <text x="175" y="218" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Human Decision · 人工决策</text>
      <text x="175" y="234" text-anchor="middle" font-size="10" fill="currentColor">批准 / 拒绝 / 超时</text>
      <path d="M175 246 v18 m-4 -6 l4 6 l4 -6" stroke="#94a3b8" fill="none"></path>

      <rect x="40" y="264" width="270" height="46" rx="7" fill="#16a34a12" stroke="#16a34a"></rect>
      <text x="175" y="282" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Resume · 恢复</text>
      <text x="175" y="298" text-anchor="middle" font-size="10" fill="currentColor">读取状态，校验授权后继续</text>

  </svg>
```

**Interrupt（中断）**：Agent 在执行指定操作之前停止推进任务，并创建人工审批请求。

**Checkpoint（检查点）**：将任务状态、计划版本、待执行操作及相关上下文保存到持久化存储中。

**Resume（恢复）**：人工提交决定后，运行时重新加载检查点，验证审批是否有效，再决定是否执行。

这里的恢复不一定发生在原来的 Python 进程中。原进程可以退出，新的 Worker 可以从数据库读取状态并继续处理。

这正是前面学习持久化记忆、会话状态和任务规划的实际用途之一。

---

## 06. 用状态机管理审批流程

不能仅仅使用一个 `approved = True` 字段来表示整个审批过程。

因为 Agent 需要区分尚未审批、已经批准、正在执行、执行成功、拒绝和审批超时等状态。

```svg
<svg viewBox="0 0 350 365" width="100%">
    <g stroke="#94a3b8" fill="none" stroke-width="1.4">
      <path d="M175 43 V67"></path>
      <path d="M175 105 V127 H62 V151 M175 127 V151 M175 127 H288 V151"></path>
      <path d="M175 189 V215"></path>
      <path d="M175 253 V275 H95 V300 M175 275 H255 V300"></path>
    </g>

      <rect x="100" y="5" width="150" height="38" rx="6" fill="#2563eb12" stroke="#2563eb"></rect>
      <text x="175" y="20" font-size="10" font-weight="bold" text-anchor="middle" fill="currentColor">PROPOSED</text>
      <text x="175" y="34" font-size="10" text-anchor="middle" fill="currentColor">已提出操作</text>

      <rect x="85" y="67" width="180" height="38" rx="6" fill="#d9770612" stroke="#d97706"></rect>
      <text x="175" y="82" font-size="10" font-weight="bold" text-anchor="middle" fill="currentColor">WAITING_APPROVAL</text>
      <text x="175" y="96" font-size="10" text-anchor="middle" fill="currentColor">等待审批</text>

      <rect x="7" y="151" width="110" height="38" rx="6" fill="#dc262612" stroke="#dc2626"></rect>
      <text x="62" y="166" font-size="10" font-weight="bold" text-anchor="middle" fill="currentColor">REJECTED</text>
      <text x="62" y="180" font-size="10" text-anchor="middle" fill="currentColor">拒绝</text>

      <rect x="120" y="151" width="110" height="38" rx="6" fill="#16a34a12" stroke="#16a34a"></rect>
      <text x="175" y="166" font-size="10" font-weight="bold" text-anchor="middle" fill="currentColor">APPROVED</text>
      <text x="175" y="180" font-size="10" text-anchor="middle" fill="currentColor">批准</text>

      <rect x="233" y="151" width="110" height="38" rx="6" fill="#64748b12" stroke="#64748b"></rect>
      <text x="288" y="166" font-size="10" font-weight="bold" text-anchor="middle" fill="currentColor">EXPIRED</text>
      <text x="288" y="180" font-size="10" text-anchor="middle" fill="currentColor">超时</text>

      <rect x="105" y="215" width="140" height="38" rx="6" fill="#2563eb12" stroke="#2563eb"></rect>
      <text x="175" y="230" font-size="10" font-weight="bold" text-anchor="middle" fill="currentColor">EXECUTING</text>
      <text x="175" y="244" font-size="10" text-anchor="middle" fill="currentColor">正在执行</text>

      <rect x="35" y="300" width="120" height="38" rx="6" fill="#16a34a12" stroke="#16a34a"></rect>
      <text x="95" y="315" font-size="10" font-weight="bold" text-anchor="middle" fill="currentColor">SUCCEEDED</text>
      <text x="95" y="329" font-size="10" text-anchor="middle" fill="currentColor">执行成功</text>

      <rect x="195" y="300" width="120" height="38" rx="6" fill="#dc262612" stroke="#dc2626"></rect>
      <text x="255" y="315" font-size="10" font-weight="bold" text-anchor="middle" fill="currentColor">FAILED</text>
      <text x="255" y="329" font-size="10" text-anchor="middle" fill="currentColor">执行失败</text>

    <text x="175" y="359" text-anchor="middle" font-size="10" fill="currentColor">批准成功不等于操作执行成功</text>
  </svg>
```

### 6.1 合法状态转换

| 当前状态 | 触发事件 | 下一状态 |
|---|---|---|
| PROPOSED | 创建审批 | WAITING_APPROVAL |
| WAITING_APPROVAL | 人工批准 | APPROVED |
| WAITING_APPROVAL | 人工拒绝 | REJECTED |
| WAITING_APPROVAL | 超时 | EXPIRED |
| APPROVED | Worker 领取任务 | EXECUTING |
| EXECUTING | 操作成功 | SUCCEEDED |
| EXECUTING | 操作失败 | FAILED |

非法状态转换必须由程序拒绝。例如，已经被拒绝的任务不能直接进入 EXECUTING，已经执行成功的任务不能因为重复点击审批按钮而再次执行。

### 6.2 交互实验：体验审批状态机

```widget
<div class="d-row" style=""><div class="d-title" style="font-size:1.14em">客服 Agent 退款审批模拟器</div><div style="flex:1;min-width:4px"></div><span class="d-badge"></span></div>
```

```widget
<div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">模拟订单 ORD-10086</div><div class="d-title" style="font-size:1.55em">¥299.00</div><p class="d-p">退款原因：商品存在质量问题。</p><div class="d-caption">此处仅为交互教学，不涉及真实退款。</div></div>
```

---

**审计事件**

重新实验

通过这个实验，你应该能够发现：审批是执行的前置条件，而不是执行本身。

---

## 07. 企业 Agent 如何决定哪些操作需要审批？

### 7.1 基于策略的风险分级

企业不应该完全依靠 LLM 判断某个操作是否需要审批。

模型可以提供风险分析，但真正的审批规则应该由确定性的策略引擎实施。

下面是一套虚构的客服系统审批规则。

| 操作 | 风险级别 | 控制策略 |
|---|---|---|
| 查询订单 | 低 | 权限校验后自动执行 |
| 生成客服回复草稿 | 低 | 自动执行 |
| 发送正式客服回复 | 中 | 根据业务规则审核 |
| 小额退款 | 中 | 满足预授权规则时自动执行 |
| 大额退款 | 高 | 必须人工审批 |
| 修改收款账户 | 极高 | 多人审批及额外身份验证 |
| 删除审计日志 | 禁止 | 直接拒绝 |

风险等级并不是工具的固定属性，还取决于操作对象、金额、用户身份、环境和业务上下文。

例如，重启测试环境服务与重启生产环境服务，虽然使用的是同一个工具，但风险完全不同。

### 7.2 交互实验：风险策略引擎

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">退款审批策略模拟器</div><div class="d-caption">以下金额阈值为虚构教学规则，并非通用行业标准。</div><div class="d-row" style=""><span class="d-label">退款金额</span><div style="flex:1;min-width:4px"></div><div class="d-title" style="font-size:1.14em">¥299</div></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">299</span></div><input type="range" class="d-slider-input" min="1" max="2000" step="1" value="299" style="--fill:14.91%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">自动退款额度上限</span><div style="flex:1;min-width:4px"></div><p class="d-p">¥100</p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">100</span></div><input type="range" class="d-slider-input" min="0" max="1000" step="50" value="100" style="--fill:10.00%" data-sid="c2" aria-label="滑块"/></div><label class="d-choice d-checkbox d-check sel" data-cbid="c3" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>订单符合自动退款业务条件</span></label><label class="d-choice d-checkbox d-check sel" data-cbid="c4" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>当前身份具有退款权限</span></label><hr class="d-divider"/><div class="d-row" style=""><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">策略判断结果</div><div class="d-title" style="font-size:1.28em">需要人工审批</div></div><span class="d-icon" style="color:#d97706;">⏱️</span></div><span style="color:var(--d-t2);font-size:.86em;">退款金额超过预授权额度，必须获得本次操作的批准。</span></div>
```

这个实验没有调用大模型，因为风险规则本身完全可以由传统代码实现。

**确定性的业务规则不应该为了使用 AI 而交给 AI。**

---

## 08. HITL 的四个关键工程问题

### 8.1 审批必须绑定具体操作

假设审批人批准的是：

```json
{
  "tool": "refund_order",
  "order_id": "ORD-10086",
  "amount_cents": 29900
}
```

Agent 在获得批准后，不能擅自将退款金额改成 2999 元。

审批记录应该绑定操作名称、目标对象、参数、申请人、计划版本、有效期等信息。

一种常见工程方案是对规范化后的操作内容计算摘要：

$$
digest = SHA256(canonical\_action)
$$

执行前重新计算摘要，确认待执行操作与批准时的内容一致。

注意，普通 SHA-256 摘要本身不具备身份认证能力。如果攻击者可以同时修改操作和摘要，它不能阻止篡改。因此仍然需要可信存储、访问控制，必要时采用 HMAC 或数字签名。

### 8.2 TOCTOU：审批时合法，执行时可能已经不合法

TOCTOU 是 Time-of-check to Time-of-use 的缩写，指检查时刻与实际使用时刻之间的状态变化问题。

```widget
<div class="d-row" style="align-items:start;"><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">10:00</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">Agent 查询订单，发现可以退款。</p></div></div>
```

```widget
<div class="d-row" style="align-items:start;"><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">10:05</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">主管批准退款申请。</p></div></div>
```

```widget
<div class="d-row" style="align-items:start;"><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">10:06</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">其他客服已经完成该订单退款。</p></div></div>
```

```widget
<div class="d-row" style="align-items:start;"><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">10:07</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Agent 恢复执行</strong></p><span style="color:#dc2626;font-size:.86em;">如果不重新检查，可能发生重复退款。</span></div></div>
```

因此，获得批准之后，执行器仍然需要重新检查权限、业务对象状态、审批有效期和执行条件。

### 8.3 幂等性 Idempotency

网络超时、消息重复投递、Worker 重启，都可能导致同一个操作被多次触发。

幂等性的目标是让重复提交同一个逻辑操作时，不会重复产生业务副作用。

例如：

```text
idempotency_key = refund-request-20261214-001
```

业务服务可以根据这个唯一标识判断退款是否已经处理。

但是，只有 Agent 自己保存幂等键是不够的。真正产生业务副作用的退款服务也必须支持相应的幂等机制。

### 8.4 审批不能无限等待

每个审批请求都应该拥有有效期。

过期后，系统应当停止执行、重新申请审批或者将任务升级给人工处理。

对于高风险操作，不能因为审批超时就默认批准。这属于 Fail-open（失败时放行），而高风险授权通常应该采用 Fail-closed（失败时拒绝）。

---

## 09. 企业级 HITL 技术架构

```svg
<svg viewBox="0 0 350 455" width="100%">

      <rect x="90" y="8" width="170" height="42" rx="6" fill="#2563eb12" stroke="#2563eb"></rect>
      <text x="175" y="25" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">Agent Runtime</text>
      <text x="175" y="40" text-anchor="middle" font-size="10" fill="currentColor">任务规划与执行</text>

      <rect x="90" y="70" width="170" height="42" rx="6" fill="#0891b212" stroke="#0891b2"></rect>
      <text x="175" y="87" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">Policy Engine</text>
      <text x="175" y="102" text-anchor="middle" font-size="10" fill="currentColor">权限与风险策略</text>

      <rect x="10" y="150" width="145" height="42" rx="6" fill="#d9770612" stroke="#d97706"></rect>
      <text x="82.5" y="167" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">Approval Service</text>
      <text x="82.5" y="182" text-anchor="middle" font-size="10" fill="currentColor">创建与管理审批</text>

      <rect x="195" y="150" width="145" height="42" rx="6" fill="#8b5cf612" stroke="#8b5cf6"></rect>
      <text x="267.5" y="167" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">State Store</text>
      <text x="267.5" y="182" text-anchor="middle" font-size="10" fill="currentColor">检查点与操作摘要</text>

      <rect x="10" y="230" width="145" height="42" rx="6" fill="#d9770612" stroke="#d97706"></rect>
      <text x="82.5" y="247" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">Human Reviewer</text>
      <text x="82.5" y="262" text-anchor="middle" font-size="10" fill="currentColor">人工审核与决策</text>

      <rect x="195" y="230" width="145" height="42" rx="6" fill="#64748b12" stroke="#64748b"></rect>
      <text x="267.5" y="247" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">Audit Store</text>
      <text x="267.5" y="262" text-anchor="middle" font-size="10" fill="currentColor">审批与执行事件</text>

      <rect x="90" y="310" width="170" height="42" rx="6" fill="#2563eb12" stroke="#2563eb"></rect>
      <text x="175" y="327" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">Resume Worker</text>
      <text x="175" y="342" text-anchor="middle" font-size="10" fill="currentColor">恢复与重新校验</text>

      <rect x="90" y="390" width="170" height="42" rx="6" fill="#16a34a12" stroke="#16a34a"></rect>
      <text x="175" y="407" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">Business API</text>
      <text x="175" y="422" text-anchor="middle" font-size="10" fill="currentColor">执行授权操作</text>

    <g stroke="#94a3b8" fill="none" stroke-width="1.4">
      <path d="M175 50 V70"></path>
      <path d="M175 112 V130 H82 V150 M175 130 H267 V150"></path>
      <path d="M155 171 H195"></path>
      <path d="M82 192 V230"></path>
      <path d="M82 272 V290 H175 V310"></path>
      <path d="M267 192 H345 V290 H175"></path>
      <path d="M175 352 V390"></path>
      <path d="M260 331 H267 V272" stroke-dasharray="4 3"></path>
      <path d="M155 251 H195" stroke-dasharray="4 3"></path>
    </g>
  </svg>
```

| 模块 | 职责 |
|---|---|
| Agent Runtime | 执行任务，提出待审批操作 |
| Policy Engine | 判断操作是否允许、是否需要审批 |
| Approval Service | 管理审批申请、审批人及有效期 |
| State Store | 保存任务检查点和待执行参数 |
| Human Reviewer | 审核证据并作出决定 |
| Resume Worker | 领取已授权任务，重新校验 |
| Business API | 真正执行业务操作 |
| Audit Store | 记录审批、授权及执行结果 |

审批服务应该独立于模型推理过程。即使模型服务暂时不可用，已经创建的审批记录仍然应该能够被查询和管理。

---

## 10. 企业案例：智能客服退款 Agent

假设某电商公司希望使用 Agent 自动处理售后请求。

客户输入：“收到的商品有质量问题，希望退款。”

Agent 可以读取订单信息、查询售后规则、整理用户提供的证据，并生成退款建议。

- 读取订单和售后政策。

- 判断退款申请是否满足基本业务条件。

- 生成退款建议及支持证据。

- 策略引擎判断是否需要人工审批。

- 需要审批时保存任务状态，暂停执行。

- 主管审核订单、金额及退款原因。

- Worker 恢复任务，重新检查订单状态。

- 调用退款服务，记录业务执行结果。

Agent 不应该自行扩大退款权限、修改已批准的退款金额、伪造客户证据，或者将审批超时解释为同意退款。

如果退款失败，也不能仅凭模型生成一句“退款成功”就结束任务。最终状态必须来自真实业务系统的执行结果。

---

## 11. 编程实践：实现可持久化的人工审批 Agent

### 11.1 技术选型

| 项目 | 选择 |
|---|---|
| Python | 3.11+ |
| 数据库 | SQLite |
| 第三方依赖 | 无 |
| 模型 | Mock |
| API Key | 不需要 |
| 审批方式 | CLI |
| 业务操作 | 模拟退款记录 |
| 状态持久化 | SQLite 事务 |

本次不引入 LangGraph 等框架，目的是先理解审批机制的底层实现。

### 11.2 数据库设计

```svg
<svg viewBox="0 0 350 270" width="100%">
    <rect x="5" y="5" width="180" height="252" rx="7" stroke="#2563eb" fill="#2563eb08"></rect>
    <rect x="5" y="5" width="180" height="30" rx="7" fill="#2563eb20"></rect>
    <text x="95" y="24" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">approvals</text>

      <text x="16" y="53" font-size="11" fill="currentColor">id · PK</text>

      <text x="16" y="75" font-size="11" fill="currentColor">action_json</text>

      <text x="16" y="97" font-size="11" fill="currentColor">action_hash</text>

      <text x="16" y="119" font-size="11" fill="currentColor">requester</text>

      <text x="16" y="141" font-size="11" fill="currentColor">status</text>

      <text x="16" y="163" font-size="11" fill="currentColor">reviewer</text>

      <text x="16" y="185" font-size="11" fill="currentColor">expires_at</text>

      <text x="16" y="207" font-size="11" fill="currentColor">decided_at</text>

      <text x="16" y="229" font-size="11" fill="currentColor">created_at</text>

    <rect x="215" y="5" width="130" height="115" rx="7" stroke="#16a34a" fill="#16a34a08"></rect>
    <rect x="215" y="5" width="130" height="30" rx="7" fill="#16a34a20"></rect>
    <text x="280" y="24" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">refunds</text>

      <text x="223" y="53" font-size="10" fill="currentColor">approval_id · PK</text>

      <text x="223" y="76" font-size="10" fill="currentColor">order_id · UNIQUE</text>

      <text x="223" y="99" font-size="10" fill="currentColor">amount_cents</text>

    <rect x="215" y="143" width="130" height="114" rx="7" stroke="#64748b" fill="#64748b08"></rect>
    <rect x="215" y="143" width="130" height="30" rx="7" fill="#64748b20"></rect>
    <text x="280" y="162" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">audit_events</text>

      <text x="225" y="191" font-size="11" fill="currentColor">approval_id</text>

      <text x="225" y="214" font-size="11" fill="currentColor">event</text>

      <text x="225" y="237" font-size="11" fill="currentColor">created_at</text>

    <path d="M185 65 H215 M185 200 H215" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="4 3"></path>
  </svg>
```

三个表分别保存审批请求、模拟退款结果和审计事件。

这里使用整数分表示金额，避免直接使用浮点数处理货币精度问题。

### 11.3 实现审批服务

创建 `hitl.py`。

```python
import sqlite3
import json
import hashlib
import time
import uuid

from contextlib import contextmanager

def canonical_json(action):
    return json.dumps(
        action,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )

def action_hash(payload):
    return hashlib.sha256(
        payload.encode("utf-8")
    ).hexdigest()

class ApprovalService:

    def __init__(self, db_path="agent.db"):
        self.db_path = db_path

        with self.transaction() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS approvals (
                    id TEXT PRIMARY KEY,
                    action_json TEXT NOT NULL,
                    action_hash TEXT NOT NULL,
                    requester TEXT NOT NULL,
                    status TEXT NOT NULL,
                    reviewer TEXT,
                    expires_at INTEGER NOT NULL,
                    decided_at INTEGER,
                    created_at INTEGER NOT NULL
                );

                CREATE TABLE IF NOT EXISTS refunds (
                    approval_id TEXT PRIMARY KEY,
                    order_id TEXT NOT NULL UNIQUE,
                    amount_cents INTEGER NOT NULL
                );

                CREATE TABLE IF NOT EXISTS audit_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    approval_id TEXT NOT NULL,
                    event TEXT NOT NULL,
                    created_at INTEGER NOT NULL
                );
            """)

    @contextmanager
    def transaction(self):
        db = sqlite3.connect(
            self.db_path,
            timeout=5
        )
        db.row_factory = sqlite3.Row

        try:
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def audit(self, db, approval_id, event):
        db.execute("""
            INSERT INTO audit_events
            (approval_id, event, created_at)
            VALUES (?, ?, ?)
        """, (
            approval_id,
            event,
            int(time.time())
        ))

    def propose(
        self,
        order_id,
        amount_cents,
        requester,
        ttl=3600
    ):
        if (
            not isinstance(amount_cents, int)
            or isinstance(amount_cents, bool)
            or amount_cents <= 0
        ):
            raise ValueError("Invalid amount")

        if ttl <= 0:
            raise ValueError("Invalid TTL")

        if not order_id or not requester:
            raise ValueError("Missing identity or order")

        action = {
            "tool": "refund_order",
            "order_id": order_id,
            "amount_cents": amount_cents,
        }

        payload = canonical_json(action)
        approval_id = str(uuid.uuid4())
        now = int(time.time())

        with self.transaction() as db:
            db.execute("""
                INSERT INTO approvals (
                    id, action_json, action_hash,
                    requester, status,
                    expires_at, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                approval_id,
                payload,
                action_hash(payload),
                requester,
                "WAITING_APPROVAL",
                now + ttl,
                now,
            ))

            self.audit(
                db, approval_id, "PROPOSED"
            )

        return approval_id

    def decide(
        self,
        approval_id,
        reviewer,
        approve
    ):
        # 教学用固定审批人名单。
        # 生产环境必须使用可信身份认证。
        if reviewer not in {"manager"}:
            raise PermissionError(
                "Reviewer not authorized"
            )

        if not isinstance(approve, bool):
            raise ValueError("Invalid decision")

        with self.transaction() as db:
            row = db.execute("""
                SELECT * FROM approvals
                WHERE id = ?
            """, (approval_id,)).fetchone()

            if row is None:
                raise ValueError("Unknown approval")

            if row["requester"] == reviewer:
                raise PermissionError(
                    "Self-approval forbidden"
                )

            if row["status"] != "WAITING_APPROVAL":
                raise ValueError(
                    "Approval already decided"
                )

            now = int(time.time())

            if now >= row["expires_at"]:
                status = "EXPIRED"
            else:
                status = (
                    "APPROVED"
                    if approve else "REJECTED"
                )

            db.execute("""
                UPDATE approvals
                SET status = ?,
                    reviewer = ?,
                    decided_at = ?
                WHERE id = ?
            """, (
                status,
                reviewer,
                now,
                approval_id
            ))

            self.audit(db, approval_id, status)

        return status

    def resume(self, approval_id):
        with self.transaction() as db:
            row = db.execute("""
                SELECT * FROM approvals
                WHERE id = ?
            """, (approval_id,)).fetchone()

            if row is None:
                raise ValueError("Unknown approval")

            if row["status"] == "SUCCEEDED":
                return "ALREADY_EXECUTED"

            if row["status"] != "APPROVED":
                raise PermissionError(
                    "Action is not approved"
                )

            if int(time.time()) >= row["expires_at"]:
                db.execute("""
                    UPDATE approvals
                    SET status = 'EXPIRED'
                    WHERE id = ?
                """, (approval_id,))

                self.audit(
                    db, approval_id, "EXPIRED"
                )
                return "EXPIRED"

            payload = row["action_json"]

            if action_hash(payload) != row["action_hash"]:
                raise ValueError("Action modified")

            action = json.loads(payload)

            if action["tool"] != "refund_order":
                raise PermissionError("Forbidden tool")

            existing = db.execute("""
                SELECT approval_id FROM refunds
                WHERE order_id = ?
            """, (
                action["order_id"],
            )).fetchone()

            if existing:
                db.execute("""
                    UPDATE approvals
                    SET status = 'FAILED'
                    WHERE id = ?
                """, (approval_id,))

                self.audit(
                    db, approval_id,
                    "ORDER_ALREADY_REFUNDED"
                )
                return "FAILED"

            # 模拟业务操作：
            # 不调用真实支付或退款接口。
            db.execute("""
                INSERT INTO refunds (
                    approval_id,
                    order_id,
                    amount_cents
                )
                VALUES (?, ?, ?)
            """, (
                approval_id,
                action["order_id"],
                action["amount_cents"],
            ))

            db.execute("""
                UPDATE approvals
                SET status = 'SUCCEEDED'
                WHERE id = ?
            """, (approval_id,))

            self.audit(
                db, approval_id, "SUCCEEDED"
            )

        return "SUCCEEDED"

    def inspect(self, approval_id):
        with self.transaction() as db:
            row = db.execute("""
                SELECT * FROM approvals
                WHERE id = ?
            """, (approval_id,)).fetchone()

            if row is None:
                raise ValueError("Unknown approval")

            return dict(row)
```

### 11.4 理解代码中的事务控制

这里使用：

```python
db.execute("BEGIN IMMEDIATE")
```

SQLite 会尝试立即开启写事务。对于这个教学程序，审批判断、状态更新和模拟退款记录都在事务保护下进行，可以降低多个进程同时修改状态所导致的竞争问题。

尤其重要的是，模拟退款记录和任务成功状态处于同一个数据库事务中。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>SQLite Transaction</strong></p><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><ol class="d-list"><li>检查审批状态与有效期</li></ol></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><ol class="d-list"><li>校验操作参数摘要</li></ol></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><ol class="d-list"><li>检查是否已经退款</li></ol></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><ol class="d-list"><li>写入模拟退款记录</li></ol></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><ol class="d-list"><li>更新任务状态与审计记录</li></ol></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item"><div class="d-box d-center" style="background:#16a34a12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">COMMIT<div class="d-caption">提交变更</div></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:#dc262612;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">ROLLBACK<div class="d-caption">撤销未提交变更</div></div></div></div></div>
```

但如果真正的退款发生在外部支付系统中，SQLite 事务就不能保证外部退款与本地状态更新的原子性。

这个问题属于分布式系统的一致性问题，需要结合业务幂等键、可靠消息、状态查询和对账机制处理。

### 11.5 实现命令行入口

创建 `cli.py`。

```python
import argparse
import json

from hitl import ApprovalService

parser = argparse.ArgumentParser()

commands = parser.add_subparsers(
    dest="command",
    required=True
)

propose = commands.add_parser("propose")
propose.add_argument("order_id")
propose.add_argument("amount_cents", type=int)
propose.add_argument(
    "--requester",
    default="customer_service"
)

for name in ["approve", "reject"]:
    command = commands.add_parser(name)
    command.add_argument("approval_id")
    command.add_argument(
        "--reviewer",
        default="manager"
    )

for name in ["resume", "inspect"]:
    command = commands.add_parser(name)
    command.add_argument("approval_id")

args = parser.parse_args()
service = ApprovalService()

if args.command == "propose":
    result = service.propose(
        args.order_id,
        args.amount_cents,
        args.requester
    )

elif args.command in {"approve", "reject"}:
    result = service.decide(
        args.approval_id,
        args.reviewer,
        args.command == "approve"
    )

elif args.command == "resume":
    result = service.resume(
        args.approval_id
    )

else:
    result = service.inspect(
        args.approval_id
    )

print(json.dumps(
    result,
    ensure_ascii=False,
    indent=2
))
```

---

## 12. 启动与验证

项目目录：

```text
day41/
├── hitl.py
├── cli.py
└── test_hitl.py
```

创建 Python 虚拟环境：

```bash
mkdir day41
cd day41

python3 -m venv .venv
source .venv/bin/activate
```

不需要安装额外依赖。

### 实验一：创建退款申请

```bash
python cli.py propose ORD-10086 29900
```

程序将返回一个 UUID，复制它并设置为环境变量：

```bash
export APPROVAL_ID="替换为实际返回的UUID"
```

查询审批状态：

```bash
python cli.py inspect "$APPROVAL_ID"
```

预期状态：

```text
WAITING_APPROVAL
```

### 实验二：尝试未经审批直接执行

```bash
python cli.py resume "$APPROVAL_ID"
```

预期程序拒绝执行：

```text
PermissionError: Action is not approved
```

### 实验三：批准并恢复执行

```bash
python cli.py approve "$APPROVAL_ID"
```

预期返回：

```text
APPROVED
```

现在恢复执行：

```bash
python cli.py resume "$APPROVAL_ID"
```

预期返回：

```text
SUCCEEDED
```

### 实验四：重复执行

```bash
python cli.py resume "$APPROVAL_ID"
```

预期返回：

```text
ALREADY_EXECUTED
```

注意，这些命令分别运行在不同的 Python 进程中。

Agent 并没有一直等待审批。它通过 SQLite 保存状态，从而实现了跨进程恢复执行。

---

## 13. 自动化测试

创建 `test_hitl.py`。

```python
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from hitl import ApprovalService

class HITLTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.path = str(
            Path(self.temp.name) / "test.db"
        )

        self.service = ApprovalService(self.path)

        self.approval_id = self.service.propose(
            "ORD-001",
            29900,
            "customer_service"
        )

    def approve(self):
        return self.service.decide(
            self.approval_id,
            "manager",
            True
        )

    def test_unapproved_action_rejected(self):
        with self.assertRaises(PermissionError):
            self.service.resume(self.approval_id)

    def test_approval_and_execution(self):
        self.assertEqual(
            self.approve(), "APPROVED"
        )

        self.assertEqual(
            self.service.resume(self.approval_id),
            "SUCCEEDED"
        )

    def test_rejected_action_cannot_execute(self):
        self.service.decide(
            self.approval_id,
            "manager",
            False
        )

        with self.assertRaises(PermissionError):
            self.service.resume(self.approval_id)

    def test_unauthorized_reviewer(self):
        with self.assertRaises(PermissionError):
            self.service.decide(
                self.approval_id,
                "unknown_user",
                True
            )

    def test_duplicate_approval(self):
        self.approve()

        with self.assertRaises(ValueError):
            self.approve()

    def test_duplicate_execution(self):
        self.approve()
        self.service.resume(self.approval_id)

        self.assertEqual(
            self.service.resume(self.approval_id),
            "ALREADY_EXECUTED"
        )

    def test_restart_and_resume(self):
        self.approve()

        new_service = ApprovalService(self.path)

        self.assertEqual(
            new_service.resume(self.approval_id),
            "SUCCEEDED"
        )

    def test_expired_approval(self):
        expires = self.service.inspect(
            self.approval_id
        )["expires_at"]

        with patch(
            "hitl.time.time",
            return_value=expires + 1
        ):
            self.assertEqual(
                self.approve(), "EXPIRED"
            )

    def test_modified_action(self):
        self.approve()

        with self.service.transaction() as db:
            db.execute("""
                UPDATE approvals
                SET action_json = ?
                WHERE id = ?
            """, (
                '{"amount_cents":999999}',
                self.approval_id
            ))

        with self.assertRaises(ValueError):
            self.service.resume(self.approval_id)

    def test_order_cannot_refund_twice(self):
        self.approve()
        self.service.resume(self.approval_id)

        second = self.service.propose(
            "ORD-001",
            29900,
            "customer_service"
        )

        self.service.decide(
            second, "manager", True
        )

        self.assertEqual(
            self.service.resume(second),
            "FAILED"
        )

if __name__ == "__main__":
    unittest.main()
```

运行：

```bash
python -m unittest -v test_hitl.py
```

预期结果：

```text
Ran 10 tests

OK
```

本次没有实际运行上述源码和测试，因此这属于预期结果，不是已通过测试的证明。

---

## 14. 如何将 HITL 整合到上一课的规划 Agent？

上一课的任务结构包含任务 ID、工具名称和依赖关系。

现在我们可以增加审批相关信息。

```json
{
  "id": "refund-task",
  "tool": "refund_order",
  "depends_on": [
    "verify_order",
    "check_policy"
  ],
  "status": "WAITING_APPROVAL",
  "approval_id": "approval-001",
  "plan_version": 2
}
```

但这里的审批要求必须由可信策略引擎计算，不能由 LLM 随意填写并决定是否跳过。

```svg
<svg viewBox="0 0 350 320" width="100%">

      <rect x="65" y="8" width="220" height="34" rx="6" fill="#2563eb12" stroke="#2563eb"></rect>
      <text x="175" y="30" font-size="12" text-anchor="middle" fill="currentColor">读取订单</text>
      <path d="M175 42 v20 m-4 -6 l4 6 l4 -6" stroke="#94a3b8" fill="none"></path>

      <rect x="65" y="62" width="220" height="34" rx="6" fill="#2563eb12" stroke="#2563eb"></rect>
      <text x="175" y="84" font-size="12" text-anchor="middle" fill="currentColor">验证售后政策</text>
      <path d="M175 96 v20 m-4 -6 l4 6 l4 -6" stroke="#94a3b8" fill="none"></path>

      <rect x="65" y="116" width="220" height="34" rx="6" fill="#8b5cf612" stroke="#8b5cf6"></rect>
      <text x="175" y="138" font-size="12" text-anchor="middle" fill="currentColor">生成退款建议</text>
      <path d="M175 150 v20 m-4 -6 l4 6 l4 -6" stroke="#94a3b8" fill="none"></path>

      <rect x="65" y="170" width="220" height="34" rx="6" fill="#d9770612" stroke="#d97706"></rect>
      <text x="175" y="192" font-size="12" text-anchor="middle" fill="currentColor">人工审批节点</text>
      <path d="M175 204 v20 m-4 -6 l4 6 l4 -6" stroke="#94a3b8" fill="none"></path>

      <rect x="65" y="224" width="220" height="34" rx="6" fill="#16a34a12" stroke="#16a34a"></rect>
      <text x="175" y="246" font-size="12" text-anchor="middle" fill="currentColor">执行退款</text>
      <path d="M175 258 v20 m-4 -6 l4 6 l4 -6" stroke="#94a3b8" fill="none"></path>

      <rect x="65" y="278" width="220" height="34" rx="6" fill="#0891b212" stroke="#0891b2"></rect>
      <text x="175" y="300" font-size="12" text-anchor="middle" fill="currentColor">生成最终处理报告</text>

    <path d="M285 187 H330 V215" stroke="#dc2626" fill="none"></path>
    <text x="330" y="230" text-anchor="middle" font-size="10" fill="#dc2626">停止</text>
    <text x="307" y="178" text-anchor="middle" font-size="10" fill="#dc2626">拒绝</text>
  </svg>
```

当审批节点处于 WAITING_APPROVAL 状态时，所有依赖该节点的任务都不能执行。

这就将上一课的 DAG 任务依赖调度与今天的人工审批机制结合了起来。

如果重新规划修改了已经批准的操作参数，那么旧审批应当失效，新的操作必须根据策略重新申请审批。

---

## 15. 生产环境还需要解决哪些问题？

| 能力 | 本课教学原型 |
|---|---|
| 审批状态持久化 | 已编写 |
| 人工批准与拒绝 | 已编写 |
| 审批有效期 | 已编写 |
| 禁止自我审批 | 已编写 |
| 跨进程恢复 | 已编写 |
| 重复执行防护 | 已编写 |
| 操作摘要校验 | 已编写 |
| 基础审计事件 | 已编写 |
| 真实身份认证 | 未实现 |
| RBAC 权限系统 | 未实现 |
| 多租户隔离 | 未实现 |
| 多人审批 | 未实现 |
| 外部支付服务 | 未实现 |
| 分布式一致性 | 未实现 |
| 审批通知 | 未实现 |
| 完整自动化测试验证 | 未执行 |

本课使用固定字符串 `manager` 模拟审批人身份。调用者实际上可以自行传入这个字符串，因此它不是可信的身份认证方案。

另外，本课假设每个订单只能全额退款一次，通过唯一约束阻止重复退款。真实业务可能允许多次部分退款，需要改用退款申请幂等键，并校验累计退款金额。

这些都是教学原型的明确边界。

---

## 16. 每日作业

```widget
<div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第41课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/6</div></div>
```

复制作业记录

建议重点完成最后一项。对于具备软件开发经验的学习者，把前几节课的状态管理、任务规划和人工审批整合起来，比单独运行每节课的示例更有价值。

---

## 17. 课后自测

提交自测

---

## 18. 本课知识结构图

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Human-in-the-loop</strong></p><div class="d-caption">在自主执行与人工控制之间建立可靠边界</div></div><svg viewBox="0 0 340 25" width="100%" height="25px">
    <path d="M170 0 V12 H85 V25 M170 12 H255 V25" stroke="currentColor" opacity=".4" fill="none"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **控制模式**

            <span style="font-size:.86em;">· In-the-loop</span>

            <span style="font-size:.86em;">· On-the-loop</span>

            <span style="font-size:.86em;">· Out-of-the-loop</span>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **运行机制**

            <span style="font-size:.86em;">· Interrupt</span>

            <span style="font-size:.86em;">· Checkpoint</span>

            <span style="font-size:.86em;">· Resume</span>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **状态管理**

            <span style="font-size:.86em;">· 审批状态机</span>

            <span style="font-size:.86em;">· 合法状态转换</span>

            <span style="font-size:.86em;">· 跨进程恢复</span>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **风险控制**

            <span style="font-size:.86em;">· Policy Engine</span>

            <span style="font-size:.86em;">· 风险分级</span>

            <span style="font-size:.86em;">· 最小权限</span>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **执行安全**

            <span style="font-size:.86em;">· 参数绑定</span>

            <span style="font-size:.86em;">· TOCTOU</span>

            <span style="font-size:.86em;">· Idempotency</span>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **企业治理**

            <span style="font-size:.86em;">· 人工授权</span>

            <span style="font-size:.86em;">· 审计记录</span>

            <span style="font-size:.86em;">· 超时与异常升级</span>

        </div>
      </div></div></div>
```

今天最重要的认知是：**人类负责提供必要的判断与授权，而 Agent Runtime 负责可靠地实施这些控制。不能让模型自行决定是否遵守审批规则。**

---

## 19. 参考资料

| 资料 | 建议阅读内容 |
|---|---|
| [NIST AI Risk Management Framework 1.0（2023）](https://doi.org/10.6028/NIST.AI.100-1) | AI 风险管理与治理 |
| [Anthropic：Building effective agents（2024）](https://www.anthropic.com/research/building-effective-agents) | Agent 架构与人工检查点 |
| [LangGraph Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts) | 中断、持久化与恢复机制 |
| [SQLite Transactions](https://www.sqlite.org/lang_transaction.html) | 数据库事务与写入控制 |
| [Python 3.11 sqlite3](https://docs.python.org/3.11/library/sqlite3.html) | Python 数据库操作 |
| [CWE-367：TOCTOU](https://cwe.mitre.org/data/definitions/367.html) | 检查与使用之间的竞争条件 |

本课采用 Python 3.11 标准库设计，不依赖外部模型 SDK。上述参考资料本次未进行实时网页核验，LangGraph 等持续更新的框架文档应以官方当前版本为准。

---

## 参考答案

| 题号 | 答案 | 核心知识点 |
|---|---|---|
| 1 | B | 异步审批与状态持久化 |
| 2 | C | 权限优先于审批 |
| 3 | D | 审批与操作参数绑定 |
| 4 | A | TOCTOU |
| 5 | B | 分布式一致性 |
