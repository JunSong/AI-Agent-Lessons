---
lesson: 43
week: 7
day: 1
title: "工作流编排：Workflow Orchestration 的原理与实现"
duration: "70分钟"
license: CC-BY-NC-SA-4.0
---
# 第 43 课：工作流编排：Workflow Orchestration 的原理与实现
```widget
<div class="d-row" style=""><span style="color:var(--d-t2);font-size:.86em;">课程推送进度</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>43 / 84</strong></p></div>
```
从今天开始，我们正式进入课程的后半程：企业级 Agent 工程。

上一课，我们实现了一个具有多轮交互、任务状态持久化和人工确认能力的 IT 工单助手。但是，当企业需要接入几十种业务流程、数百个工具以及不同的审批规则时，继续在原来的 Agent Runtime 中堆叠 `if/else`，就会逐渐出现架构问题。

今天要学习的工作流编排，正是解决这类问题的重要技术。

## 一、学习目标

- 理解工作流编排出现的原因，以及 Workflow、Orchestrator、Executor、Scheduler、State Machine、DAG 之间的关系。
- 掌握顺序执行、条件分支、依赖关系、失败重试、人工审批与断点恢复的底层机制。
- 不依赖任何 Agent 框架，使用 Python 实现一个最小工作流编排引擎。

| 学习环节 | 时间 |
|---|---|
| 工作流的产生背景 | 10分钟 |
| 核心概念与运行原理 | 20分钟 |
| 企业案例与架构设计 | 10分钟 |
| Python 编程实践 | 20分钟 |
| 测试、作业与复盘 | 10分钟 |

---

## 二、为什么会出现工作流编排？

### 2.1 从传统业务代码说起

假设公司需要开发一个员工报销助手。

员工只需要告诉 Agent：

> 上周去上海出差花了2800元，帮我申请报销。

整个业务过程实际上包含多个步骤：

```python
expense = extract_expense(user_input)
employee = get_employee(user_id)
policy = get_expense_policy(employee)
result = validate_expense(expense, policy)

if result.valid:
    approval = request_approval(expense)

    if approval.approved:
        create_expense_record(expense)
        notify_employee()
```

对于简单业务，这样写完全没有问题。

但如果业务进一步复杂化呢？

例如，财务政策查询失败需要重试，主管审批需要等待两天，金额超过5000元需要增加财务审批，报销单已经创建但通知服务调用失败，服务器在审批过程中重启。

这时，程序就不再只是处理业务逻辑，还需要管理整个业务过程的生命周期。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-box" style="">
        <strong>传统函数调用</strong>
        <svg viewBox="0 0 155 230" width="100%">

            <rect x="10" y="5" width="135" height="30" rx="5" fill="#64748b12" stroke="#94a3b8"></rect>
            <text x="77.5" y="24" text-anchor="middle" font-size="11" fill="currentColor">提取报销信息</text>
            <path d="M77.5 35 v15 m-4 -5 l4 5 4 -5" stroke="#94a3b8" fill="none"></path>

            <rect x="10" y="50" width="135" height="30" rx="5" fill="#64748b12" stroke="#94a3b8"></rect>
            <text x="77.5" y="69" text-anchor="middle" font-size="11" fill="currentColor">查询报销政策</text>
            <path d="M77.5 80 v15 m-4 -5 l4 5 4 -5" stroke="#94a3b8" fill="none"></path>

            <rect x="10" y="95" width="135" height="30" rx="5" fill="#64748b12" stroke="#94a3b8"></rect>
            <text x="77.5" y="114" text-anchor="middle" font-size="11" fill="currentColor">校验报销金额</text>
            <path d="M77.5 125 v15 m-4 -5 l4 5 4 -5" stroke="#94a3b8" fill="none"></path>

            <rect x="10" y="140" width="135" height="30" rx="5" fill="#64748b12" stroke="#94a3b8"></rect>
            <text x="77.5" y="159" text-anchor="middle" font-size="11" fill="currentColor">等待审批</text>
            <path d="M77.5 170 v15 m-4 -5 l4 5 4 -5" stroke="#94a3b8" fill="none"></path>

            <rect x="10" y="185" width="135" height="30" rx="5" fill="#64748b12" stroke="#94a3b8"></rect>
            <text x="77.5" y="204" text-anchor="middle" font-size="11" fill="currentColor">创建报销单</text>

        </svg>
        <div class="d-caption">控制逻辑分散在业务代码中。</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box" style="">
        <strong>工作流编排</strong>
        <svg viewBox="0 0 155 230" width="100%">
          <rect x="5" y="5" width="145" height="40" rx="6" fill="#2563eb15" stroke="#2563eb"></rect>
          <text x="77.5" y="21" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">Orchestrator</text>
          <text x="77.5" y="35" font-size="10" text-anchor="middle" fill="currentColor">统一调度与状态管理</text>

            <rect x="20" y="65" width="115" height="28" rx="5" fill="#16a34a12" stroke="#16a34a"></rect>
            <text x="77.5" y="83" font-size="11" text-anchor="middle" fill="currentColor">任务依赖</text>
            <path d="M12 45 V79 H20" fill="none" stroke="#94a3b8"></path>

            <rect x="20" y="105" width="115" height="28" rx="5" fill="#16a34a12" stroke="#16a34a"></rect>
            <text x="77.5" y="123" font-size="11" text-anchor="middle" fill="currentColor">失败重试</text>
            <path d="M12 45 V119 H20" fill="none" stroke="#94a3b8"></path>

            <rect x="20" y="145" width="115" height="28" rx="5" fill="#16a34a12" stroke="#16a34a"></rect>
            <text x="77.5" y="163" font-size="11" text-anchor="middle" fill="currentColor">人工审批</text>
            <path d="M12 45 V159 H20" fill="none" stroke="#94a3b8"></path>

            <rect x="20" y="185" width="115" height="28" rx="5" fill="#16a34a12" stroke="#16a34a"></rect>
            <text x="77.5" y="203" font-size="11" text-anchor="middle" fill="currentColor">断点恢复</text>
            <path d="M12 45 V199 H20" fill="none" stroke="#94a3b8"></path>

        </svg>
        <div class="d-caption">控制逻辑由独立的编排层统一管理。</div>
      </div>
    </div></div></div>
```

工作流编排并没有消灭业务逻辑，而是将业务逻辑与执行控制逻辑分离。

这与传统软件开发中将业务代码与数据库事务管理、消息队列、任务调度进行分离的思想非常相似。

### 2.2 为什么 Agent 更需要工作流编排？

传统业务系统的执行逻辑通常具有较强的确定性，而大模型引入了额外的不确定性。

| 特征 | 传统业务系统 | LLM Agent 系统 |
|---|---|---|
| 输入 | 结构化参数 | 经常是自然语言 |
| 执行路径 | 通常预先确定 | 可以动态选择 |
| 输出 | 通常符合固定契约 | 可能不符合预期 |
| 执行时间 | 相对容易估计 | 可能存在较大波动 |
| 失败原因 | 网络、代码、数据等 | 额外包含模型输出错误 |
| 测试方式 | 主要是确定性测试 | 还需要概率性评测 |
| 业务权限 | 由程序控制 | 仍必须由程序控制 |

企业不能因为大模型具备自主决策能力，就将整个业务流程的控制权交给大模型。

工作流编排可以为 Agent 提供一个受控的执行环境，使模型在允许的范围内发挥能力。

---

## 三、什么是工作流编排？

Workflow Orchestration 是指根据预先定义或运行时生成的任务关系，对多个任务的执行顺序、依赖条件、运行状态、异常处理和生命周期进行协调管理。

其中包含六个核心概念。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">📜</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Workflow Definition · 工作流定义</strong></p><span style="font-size:.86em;">规定有哪些任务、任务之间有什么关系、什么条件下可以执行。</span></div></div><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🔀</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Orchestrator · 编排器</strong></p><span style="font-size:.86em;">根据工作流定义和当前运行状态，决定接下来应该做什么。</span></div></div><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🔒</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Scheduler · 调度器</strong></p><span style="font-size:.86em;">决定满足条件的任务什么时候执行，以及如何分配执行资源。</span></div></div><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🖥️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Executor · 执行器</strong></p><span style="font-size:.86em;">真正执行任务函数、模型请求或外部业务 API。</span></div></div><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🗄️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>State Store · 状态存储</strong></p><span style="font-size:.86em;">记录工作流实例、节点状态、输入输出及执行检查点。</span></div></div><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:40px;height:40px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🌿</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Transition · 状态转换</strong></p><span style="font-size:.86em;">描述任务完成、失败或等待时，工作流如何进入下一阶段。</span></div></div></div>
```

这些是逻辑职责，并不意味着每个模块都必须部署为独立服务。

一个小型 Python 程序也可以同时承担编排器、调度器和执行器的职责。

### 3.1 工作流定义与工作流实例

这是工作流系统中非常重要的一组概念。

假设我们定义了一个报销流程：

```json
{
  "workflow_id": "expense_approval",
  "version": 1,
  "steps": [
    "extract",
    "validate",
    "approve",
    "submit"
  ]
}
```

这是工作流定义，相当于类、模板或者业务流程蓝图。

当三个员工分别提交报销申请时，就会产生三个独立的工作流实例。

```svg
<svg viewBox="0 0 350 190" width="100%">
    <rect x="75" y="5" width="200" height="50" rx="6" fill="#2563eb12" stroke="#2563eb"></rect>
    <text x="175" y="25" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">expense_approval v1</text>
    <text x="175" y="42" text-anchor="middle" font-size="11" fill="currentColor">工作流定义</text>
    <path d="M175 55 V80 H60 V105 M175 80 V105 M175 80 H290 V105" stroke="#94a3b8" fill="none"></path>

      <rect x="5" y="105" width="110" height="65" rx="6" stroke="#2563eb" fill="#2563eb10"></rect>
      <text x="60" y="128" font-size="12" text-anchor="middle" fill="currentColor">实例 A</text>
      <text x="60" y="150" font-size="10" text-anchor="middle" fill="#2563eb">RUNNING</text>

      <rect x="120" y="105" width="110" height="65" rx="6" stroke="#d97706" fill="#d9770610"></rect>
      <text x="175" y="128" font-size="12" text-anchor="middle" fill="currentColor">实例 B</text>
      <text x="175" y="150" font-size="10" text-anchor="middle" fill="#d97706">WAITING</text>

      <rect x="235" y="105" width="110" height="65" rx="6" stroke="#16a34a" fill="#16a34a10"></rect>
      <text x="290" y="128" font-size="12" text-anchor="middle" fill="currentColor">实例 C</text>
      <text x="290" y="150" font-size="10" text-anchor="middle" fill="#16a34a">SUCCEEDED</text>

  </svg>
```

定义可以被多个实例复用，但每个实例拥有独立的输入、执行状态和输出结果。

这也意味着，当我们升级工作流定义时，需要考虑已经运行中的旧实例应该继续使用旧版本，还是迁移至新版本。

不能简单地修改流程定义，然后假设所有历史任务都能够正常继续。

---

## 四、工作流的五种基本执行结构

### 4.1 顺序执行（Sequence）

```svg
<svg viewBox="0 0 350 85" width="100%">

      <rect x="5" y="20" width="100" height="40" rx="6" stroke="#2563eb" fill="#2563eb10"></rect>
      <text x="55" y="44" text-anchor="middle" font-size="12" fill="currentColor">信息提取</text>
      <path d="M105 40 h20 m-5 -4 l5 4 -5 4" stroke="#94a3b8" fill="none"></path>

      <rect x="125" y="20" width="100" height="40" rx="6" stroke="#2563eb" fill="#2563eb10"></rect>
      <text x="175" y="44" text-anchor="middle" font-size="12" fill="currentColor">数据校验</text>
      <path d="M225 40 h20 m-5 -4 l5 4 -5 4" stroke="#94a3b8" fill="none"></path>

      <rect x="245" y="20" width="100" height="40" rx="6" stroke="#2563eb" fill="#2563eb10"></rect>
      <text x="295" y="44" text-anchor="middle" font-size="12" fill="currentColor">结果生成</text>

  </svg>
```

任务 B 必须等待任务 A 成功完成后才能执行。

这是最简单的工作流，也是后续所有复杂编排结构的基础。

### 4.2 条件分支（Conditional Branch）

```svg
<svg viewBox="0 0 350 190" width="100%">
    <path d="M175 5 L270 50 L175 95 L80 50 Z" stroke="#d97706" fill="#d9770610"></path>
    <text x="175" y="47" font-size="12" text-anchor="middle" fill="currentColor">报销金额</text>
    <text x="175" y="63" font-size="11" text-anchor="middle" fill="currentColor">超过5000元？</text>
    <path d="M80 50 H65 V125 M270 50 H285 V125" stroke="#94a3b8" fill="none"></path>
    <text x="45" y="90" font-size="11" fill="currentColor">否</text>
    <text x="295" y="90" font-size="11" fill="currentColor">是</text>
    <rect x="5" y="125" width="120" height="42" rx="6" stroke="#2563eb" fill="#2563eb10"></rect>
    <rect x="225" y="125" width="120" height="42" rx="6" stroke="#8b5cf6" fill="#8b5cf610"></rect>
    <text x="65" y="150" font-size="12" text-anchor="middle" fill="currentColor">主管审批</text>
    <text x="285" y="150" font-size="12" text-anchor="middle" fill="currentColor">主管＋财务审批</text>
  </svg>
```

根据任务数据选择不同的执行路径。

企业场景中的金额阈值、权限等级等规则，应由确定性代码或策略系统进行判断，而不是让模型自由决定。

### 4.3 并行执行（Parallel）

```svg
<svg viewBox="0 0 350 190" width="100%">
    <rect x="115" y="5" width="120" height="32" rx="5" stroke="#2563eb" fill="#2563eb10"></rect>
    <text x="175" y="25" text-anchor="middle" font-size="12" fill="currentColor">开始查询</text>
    <path d="M175 37 V55 H55 V75 M175 55 V75 M175 55 H295 V75" stroke="#94a3b8" fill="none"></path>

      <rect x="5" y="75" width="100" height="35" rx="5" stroke="#0891b2" fill="#0891b210"></rect>
      <text x="55" y="97" font-size="11" text-anchor="middle" fill="currentColor">员工信息</text>

      <rect x="125" y="75" width="100" height="35" rx="5" stroke="#0891b2" fill="#0891b210"></rect>
      <text x="175" y="97" font-size="11" text-anchor="middle" fill="currentColor">报销政策</text>

      <rect x="245" y="75" width="100" height="35" rx="5" stroke="#0891b2" fill="#0891b210"></rect>
      <text x="295" y="97" font-size="11" text-anchor="middle" fill="currentColor">预算余额</text>

    <path d="M55 110 V130 H175 V150 M175 110 V150 M295 110 V130 H175" stroke="#94a3b8" fill="none"></path>
    <rect x="115" y="150" width="120" height="32" rx="5" stroke="#16a34a" fill="#16a34a10"></rect>
    <text x="175" y="170" text-anchor="middle" font-size="12" fill="currentColor">汇总结果</text>
  </svg>
```

如果多个任务不存在数据依赖，就可以考虑并发执行，以降低整体等待时间。

但并行结构只说明任务可以独立执行，真正的并发能力还需要执行器、线程、异步 IO 或分布式 Worker 支持。

下一课会专门学习这个问题。

### 4.4 循环执行（Loop）

```svg
<svg viewBox="0 0 350 200" width="100%">
    <rect x="105" y="5" width="140" height="35" rx="6" stroke="#2563eb" fill="#2563eb10"></rect>
    <text x="175" y="27" font-size="12" text-anchor="middle" fill="currentColor">模型生成报告</text>
    <path d="M175 40 V60" stroke="#94a3b8"></path>
    <path d="M175 60 L250 100 L175 140 L100 100 Z" stroke="#d97706" fill="#d9770610"></path>
    <text x="175" y="104" font-size="12" text-anchor="middle" fill="currentColor">质量达标？</text>
    <path d="M250 100 H305 V22 H245" stroke="#d97706" fill="none" stroke-dasharray="4 3"></path>
    <text x="279" y="88" font-size="11" fill="currentColor">否</text>
    <path d="M175 140 V160" stroke="#94a3b8"></path>
    <text x="190" y="153" font-size="10" fill="currentColor">是</text>
    <rect x="105" y="160" width="140" height="32" rx="6" stroke="#16a34a" fill="#16a34a10"></rect>
    <text x="175" y="180" font-size="12" text-anchor="middle" fill="currentColor">输出报告</text>
  </svg>
```

循环结构常用于 Agent 的自我修正、反复检索和质量评估。

需要设置明确的终止条件，例如最大迭代次数、最大 Token 消耗、最大执行时间以及质量阈值。

否则，Agent 可能陷入无法结束的循环。

### 4.5 人工介入（Human-in-the-loop）

```svg
<svg viewBox="0 0 350 120" width="100%">
    <rect x="5" y="35" width="95" height="45" rx="6" stroke="#2563eb" fill="#2563eb10"></rect>
    <text x="52" y="53" font-size="11" text-anchor="middle" fill="currentColor">生成方案</text>
    <text x="52" y="68" font-size="9" text-anchor="middle" fill="currentColor">Agent</text>
    <rect x="120" y="20" width="110" height="75" rx="6" stroke="#d97706" fill="#d9770610"></rect>
    <text x="175" y="43" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">暂停执行</text>
    <text x="175" y="60" font-size="11" text-anchor="middle" fill="currentColor">持久化状态</text>
    <text x="175" y="77" font-size="11" text-anchor="middle" fill="currentColor">等待人工审批</text>
    <rect x="250" y="35" width="95" height="45" rx="6" stroke="#16a34a" fill="#16a34a10"></rect>
    <text x="297" y="53" font-size="11" text-anchor="middle" fill="currentColor">恢复执行</text>
    <text x="297" y="68" font-size="9" text-anchor="middle" fill="currentColor">Executor</text>
    <path d="M100 57 H120 M230 57 H250" stroke="#94a3b8" fill="none"></path>
  </svg>
```

真正的人工介入，不应该让一个线程或者 HTTP 请求一直等待用户审批。

系统应该保存执行检查点，释放运行资源，等待审批事件到达之后，再恢复对应的工作流实例。

---

## 五、深入理解 DAG：有向无环图

DAG 的全称是 Directed Acyclic Graph。

它由节点和有向边组成，并且不存在有向环。

很多数据处理、CI/CD、任务调度系统都会采用 DAG 表示任务之间的依赖关系。

### 5.1 一个具体的例子

假设我们需要生成企业经营分析报告。

```svg
<svg viewBox="0 0 350 285" width="100%">
    <g stroke="#94a3b8" stroke-width="1.5" fill="none">
      <path d="M175 40 V60 H60 V85 M175 60 V85 M175 60 H290 V85"></path>
      <path d="M60 125 V145 H175 V165 M175 125 V165 M290 125 V145 H175"></path>
      <path d="M175 205 V240"></path>
    </g>
    <rect x="115" y="5" width="120" height="35" rx="5" stroke="#2563eb" fill="#2563eb12"></rect>
    <text x="175" y="27" font-size="12" text-anchor="middle" fill="currentColor">A · 接收任务</text>

      <rect x="5" y="85" width="110" height="40" rx="5" stroke="#0891b2" fill="#0891b212"></rect>
      <text x="60" y="109" font-size="11" text-anchor="middle" fill="currentColor">B · 销售数据</text>

      <rect x="120" y="85" width="110" height="40" rx="5" stroke="#0891b2" fill="#0891b212"></rect>
      <text x="175" y="109" font-size="11" text-anchor="middle" fill="currentColor">C · 成本数据</text>

      <rect x="235" y="85" width="110" height="40" rx="5" stroke="#0891b2" fill="#0891b212"></rect>
      <text x="290" y="109" font-size="11" text-anchor="middle" fill="currentColor">D · 客户数据</text>

    <rect x="105" y="165" width="140" height="40" rx="5" stroke="#8b5cf6" fill="#8b5cf612"></rect>
    <text x="175" y="189" font-size="12" text-anchor="middle" fill="currentColor">E · LLM 分析</text>
    <rect x="105" y="240" width="140" height="35" rx="5" stroke="#16a34a" fill="#16a34a12"></rect>
    <text x="175" y="262" font-size="12" text-anchor="middle" fill="currentColor">F · 生成报告</text>
  </svg>
```

节点依赖关系如下：

| 节点 | 依赖节点 |
|---|---|
| A | 无 |
| B | A |
| C | A |
| D | A |
| E | B、C、D |
| F | E |

编排器不需要知道每个节点内部具体如何实现，只需要知道节点之间的依赖关系和执行状态。

### 5.2 什么是拓扑排序？

拓扑排序是一种对有向无环图进行线性排序的算法，使每个节点都出现在依赖它的节点之前。

例如，上述 DAG 可以得到：

```text
A → B → C → D → E → F
```

也可以得到：

```text
A → D → C → B → E → F
```

两种顺序都合法。

因为 B、C、D 之间没有相互依赖。

Python 标准库已经提供了 `graphlib.TopologicalSorter`，不需要我们重新实现拓扑排序算法。

### 5.3 DAG 是否适合所有 Agent？

不适合。

DAG 无法直接表达具有有向环的任务图，而许多 Agent 需要循环调用工具、反复验证结果或者动态调整计划。

| 场景 | 更适合的表示方式 |
|---|---|
| 每日报表生成 | DAG |
| 数据清洗与分析 | DAG |
| CI/CD 构建流程 | DAG |
| 多轮对话助手 | 状态机 |
| 动态工具调用 | Agent 控制循环 |
| 反复检索与自我修正 | 支持循环的状态图 |
| 企业审批与智能分析 | 混合工作流 |

DAG 不是工作流编排的唯一形式。工作流还可以使用状态机、事件驱动机制以及支持循环的有向图。

---

## 六、工作流与 Agent 应该如何结合？

在企业开发中，可以将两者结合成三种架构。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>模式一：工作流调用 Agent</strong></p><svg viewBox="0 0 350 105" width="100%">

      <rect x="5" y="30" width="100" height="40" rx="5" stroke="#64748b" fill="#64748b12"></rect>
      <text x="55" y="54" font-size="12" text-anchor="middle" fill="currentColor">读取数据</text>

      <rect x="125" y="30" width="100" height="40" rx="5" stroke="#8b5cf6" fill="#8b5cf612"></rect>
      <text x="175" y="54" font-size="12" text-anchor="middle" fill="currentColor">Agent 分析</text>

      <rect x="245" y="30" width="100" height="40" rx="5" stroke="#d97706" fill="#d9770612"></rect>
      <text x="295" y="54" font-size="12" text-anchor="middle" fill="currentColor">人工审核</text>

    <path d="M105 50 H125 M225 50 H245" stroke="#94a3b8"></path>
    <rect x="1" y="5" width="348" height="95" rx="7" fill="none" stroke="#94a3b8" stroke-dasharray="4 3"></rect>
    <text x="175" y="90" text-anchor="middle" font-size="10" fill="currentColor">Workflow 控制整个执行路径</text>
  </svg><div class="d-caption">适用于财务、审批、报表等流程相对明确的业务。</div><hr class="d-divider"/><p class="d-p"><strong>模式二：Agent 调用工作流</strong></p><svg viewBox="0 0 350 145" width="100%">
    <rect x="105" y="5" width="140" height="35" rx="6" stroke="#8b5cf6" fill="#8b5cf612"></rect>
    <text x="175" y="27" text-anchor="middle" font-size="12" fill="currentColor">Agent 决策</text>
    <path d="M175 40 V60 H60 V80 M175 60 V80 M175 60 H290 V80" stroke="#94a3b8" fill="none"></path>

      <rect x="5" y="80" width="110" height="40" rx="5" stroke="#2563eb" fill="#2563eb10"></rect>
      <text x="60" y="104" font-size="11" text-anchor="middle" fill="currentColor">查询订单流程</text>

      <rect x="120" y="80" width="110" height="40" rx="5" stroke="#2563eb" fill="#2563eb10"></rect>
      <text x="175" y="104" font-size="11" text-anchor="middle" fill="currentColor">申请退款流程</text>

      <rect x="235" y="80" width="110" height="40" rx="5" stroke="#2563eb" fill="#2563eb10"></rect>
      <text x="290" y="104" font-size="11" text-anchor="middle" fill="currentColor">创建工单流程</text>

  </svg><div class="d-caption">适用于需要理解自然语言，并在多个受控业务流程之间选择的场景。</div><hr class="d-divider"/><p class="d-p"><strong>模式三：工作流与 Agent 混合编排</strong></p><svg viewBox="0 0 350 160" width="100%">
    <rect x="5" y="5" width="340" height="150" rx="8" fill="none" stroke="#94a3b8" stroke-dasharray="4 3"></rect>

      <rect x="20" y="25" width="90" height="35" rx="5" stroke="#64748b" fill="#64748b12"></rect>
      <text x="65" y="47" font-size="11" text-anchor="middle" fill="currentColor">规则节点</text>

      <rect x="130" y="25" width="90" height="35" rx="5" stroke="#8b5cf6" fill="#8b5cf612"></rect>
      <text x="175" y="47" font-size="11" text-anchor="middle" fill="currentColor">Agent 节点</text>

      <rect x="240" y="25" width="90" height="35" rx="5" stroke="#d97706" fill="#d9770612"></rect>
      <text x="285" y="47" font-size="11" text-anchor="middle" fill="currentColor">审批节点</text>

    <path d="M110 42 H130 M220 42 H240 M175 60 V85 H65 V100 M175 85 V100 M175 85 H285 V100" stroke="#94a3b8" fill="none"></path>

      <rect x="20" y="100" width="90" height="30" rx="5" stroke="#16a34a" fill="#16a34a10"></rect>
      <text x="65" y="119" font-size="10" text-anchor="middle" fill="currentColor">检索工具</text>

      <rect x="130" y="100" width="90" height="30" rx="5" stroke="#16a34a" fill="#16a34a10"></rect>
      <text x="175" y="119" font-size="10" text-anchor="middle" fill="currentColor">计算工具</text>

      <rect x="240" y="100" width="90" height="30" rx="5" stroke="#16a34a" fill="#16a34a10"></rect>
      <text x="285" y="119" font-size="10" text-anchor="middle" fill="currentColor">模型服务</text>

  </svg><div class="d-caption">在明确的业务边界内，允许局部 Agent 进行动态推理和工具选择。</div></div>
```

对于企业系统，我建议优先从第一种模式开始，在业务确实需要动态决策时，再引入第二种或第三种模式。

不要为了使用 Agent 而把原本可以通过确定性代码解决的问题全部交给模型。

---

## 七、企业案例：经营分析报告助手

今天的实践项目是一个企业经营分析报告工作流。

用户提出：

> 帮我分析本月的经营情况，生成一份管理层报告。

系统需要读取销售收入、经营成本，计算利润和利润率，然后由模型生成分析说明，最终等待管理人员审核。

### 7.1 业务职责划分

| 节点 | 实现方式 |
|---|---|
| 获取销售收入 | 只读业务 API，教学中使用 Mock |
| 获取经营成本 | 只读业务 API，教学中使用 Mock |
| 计算利润率 | 确定性 Python 函数 |
| 生成经营分析 | LLM，教学中使用 Mock |
| 审核报告 | 人工审批 |
| 保存报告 | 本地模拟业务操作 |

这里有一个重要的设计细节：利润率应该由程序计算，而不是由模型根据自然语言自行估算。

Agent 可以解释计算结果，但不应该成为财务数据的唯一事实来源。

### 7.2 工作流实例的生命周期

```svg
<svg viewBox="0 0 350 265" width="100%">

      <rect x="110" y="5" width="130" height="35" rx="6" stroke="#64748b" fill="#64748b12"></rect>
      <text x="175" y="27" font-size="12" text-anchor="middle" fill="currentColor">PENDING</text>

      <rect x="110" y="60" width="130" height="35" rx="6" stroke="#2563eb" fill="#2563eb12"></rect>
      <text x="175" y="82" font-size="12" text-anchor="middle" fill="currentColor">RUNNING</text>

      <rect x="5" y="130" width="130" height="35" rx="6" stroke="#d97706" fill="#d9770612"></rect>
      <text x="70" y="152" font-size="12" text-anchor="middle" fill="currentColor">WAITING</text>

      <rect x="215" y="130" width="130" height="35" rx="6" stroke="#dc2626" fill="#dc262612"></rect>
      <text x="280" y="152" font-size="12" text-anchor="middle" fill="currentColor">FAILED</text>

      <rect x="110" y="220" width="130" height="35" rx="6" stroke="#16a34a" fill="#16a34a12"></rect>
      <text x="175" y="242" font-size="12" text-anchor="middle" fill="currentColor">SUCCEEDED</text>

    <path d="M175 40 V60 M110 77 H70 V130 M70 165 V185 H150 V95 M240 77 H280 V130 M175 95 V220" stroke="#94a3b8" fill="none"></path>
    <text x="20" y="111" font-size="10" fill="currentColor">等待审批</text>
    <text x="79" y="200" font-size="10" fill="currentColor">审批通过后恢复</text>
    <text x="285" y="110" font-size="10" fill="currentColor">失败</text>
    <text x="184" y="211" font-size="10" fill="currentColor">全部完成</text>
  </svg>
```

生产环境还需要取消、超时、重试等待等状态。本课先聚焦核心执行机制。

---

## 八、交互实验：观察编排器如何调度任务

下面模拟一个支持任务依赖关系的工作流引擎。

点击执行下一节点，观察节点如何根据前置任务的完成情况变为可执行状态。

```widget
<div class="d-row" style=""><div class="d-title" style="font-size:1.14em">Workflow 调度模拟器</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/7 节点</div></div>
```

```svg
<svg viewBox="0 0 350 355" width="100%">
    <path d="M175 37 V50 H85 V65 M175 50 H265 V65 M85 97 V110 H175 V125 M265 97 V110 H175 M175 157 V185 M175 217 V245 M175 277 V305" stroke="#94a3b8" fill="none"></path>

      <rect x="110" y="5" width="130" height="32" rx="5" stroke="" fill=""></rect>
      <text x="175" y="25" font-size="11" text-anchor="middle" fill="currentColor">A · 接收任务</text>

      <rect x="20" y="65" width="130" height="32" rx="5" stroke="" fill=""></rect>
      <text x="85" y="85" font-size="11" text-anchor="middle" fill="currentColor">B · 销售收入</text>

      <rect x="200" y="65" width="130" height="32" rx="5" stroke="" fill=""></rect>
      <text x="265" y="85" font-size="11" text-anchor="middle" fill="currentColor">C · 经营成本</text>

      <rect x="110" y="125" width="130" height="32" rx="5" stroke="" fill=""></rect>
      <text x="175" y="145" font-size="11" text-anchor="middle" fill="currentColor">D · 计算指标</text>

      <rect x="110" y="185" width="130" height="32" rx="5" stroke="" fill=""></rect>
      <text x="175" y="205" font-size="11" text-anchor="middle" fill="currentColor">E · 生成报告</text>

      <rect x="110" y="245" width="130" height="32" rx="5" stroke="" fill=""></rect>
      <text x="175" y="265" font-size="11" text-anchor="middle" fill="currentColor">F · 人工审批</text>

      <rect x="110" y="305" width="130" height="32" rx="5" stroke="" fill=""></rect>
      <text x="175" y="325" font-size="11" text-anchor="middle" fill="currentColor">G · 保存报告</text>

  </svg>
```

```widget
<div class="d-row" style="flex-wrap:wrap;gap:calc(var(--d-unit)*3);"><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#16a34a;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div class="d-caption">已完成</div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#2563eb;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div class="d-caption">可执行</div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#d97706;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div class="d-caption">等待审批</div></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#94a3b8;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div class="d-caption">依赖未满足</div></div></div>
```

当前可执行节点：

重新运行

请重点观察：当 A 执行完成后，B 和 C 都具备执行条件，但是 D 必须等待两者全部完成。

这就是基于依赖关系的调度。

---

## 九、编程实践：从零实现一个 DAG 编排器

### 9.1 技术选型

| 项目 | 方案 |
|---|---|
| Python | 3.11+ |
| 图调度 | graphlib |
| 状态持久化 | SQLite |
| 模型 | Mock |
| 第三方依赖 | 无 |
| API 密钥 | 不需要 |
| 执行模式 | 单进程、串行调度 |

今天暂时不引入 LangGraph、Airflow、Temporal 等框架。先理解编排器内部究竟在做什么。

项目目录：

```text
day43/
├── engine.py
├── workflow.py
├── test_engine.py
└── workflow.db
```

### 9.2 实现编排引擎

创建 `engine.py`。

```python
import json
import sqlite3
import uuid

from dataclasses import dataclass
from graphlib import TopologicalSorter
from contextlib import closing
from typing import Callable

class ApprovalRequired(Exception):
    pass

@dataclass(frozen=True)
class Node:
    name: str
    dependencies: tuple[str, ...]
    handler: Callable
    retries: int = 0

class WorkflowEngine:

    def __init__(self, nodes, path="workflow.db"):
        self.path = path
        self.nodes = {n.name: n for n in nodes}

        if len(self.nodes) != len(nodes):
            raise ValueError("Duplicate node name")

        for node in nodes:
            if node.retries < 0:
                raise ValueError("Invalid retries")

            for dep in node.dependencies:
                if dep not in self.nodes:
                    raise ValueError(
                        f"Unknown dependency: {dep}"
                    )

        graph = {
            n.name: n.dependencies
            for n in nodes
        }

        # 存在循环依赖时抛出 CycleError。
        self.order = tuple(
            TopologicalSorter(graph).static_order()
        )

        with closing(self.connect()) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS runs (
                    id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    input_json TEXT NOT NULL,
                    approved INTEGER DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS results (
                    run_id TEXT NOT NULL,
                    node TEXT NOT NULL,
                    output_json TEXT NOT NULL,
                    PRIMARY KEY (run_id, node)
                );
            """)

    def connect(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        return db

    def create_run(self, data):
        run_id = str(uuid.uuid4())

        with closing(self.connect()) as db, db:
            db.execute("""
                INSERT INTO runs
                    (id, status, input_json)
                VALUES (?, 'PENDING', ?)
            """, (
                run_id,
                json.dumps(data)
            ))

        return run_id

    def load(self, run_id):
        with closing(self.connect()) as db:
            row = db.execute("""
                SELECT * FROM runs
                WHERE id = ?
            """, (run_id,)).fetchone()

            if row is None:
                raise KeyError(run_id)

            results = db.execute("""
                SELECT node, output_json
                FROM results
                WHERE run_id = ?
            """, (run_id,)).fetchall()

        return dict(row), {
            r["node"]: json.loads(r["output_json"])
            for r in results
        }

    def set_status(self, run_id, status):
        with closing(self.connect()) as db, db:
            db.execute("""
                UPDATE runs
                SET status = ?
                WHERE id = ?
            """, (status, run_id))

    def checkpoint(self, run_id, node, output):
        with closing(self.connect()) as db, db:
            db.execute("""
                INSERT INTO results
                    (run_id, node, output_json)
                VALUES (?, ?, ?)
            """, (
                run_id,
                node,
                json.dumps(
                    output,
                    ensure_ascii=False
                )
            ))

    def approve(self, run_id):
        with closing(self.connect()) as db, db:
            cursor = db.execute("""
                UPDATE runs
                SET approved = 1
                WHERE id = ?
                  AND status = 'WAITING'
            """, (run_id,))

            if cursor.rowcount != 1:
                raise ValueError(
                    "Run is not awaiting approval"
                )

    def run(self, run_id):
        run, results = self.load(run_id)

        if run["status"] in {
            "SUCCEEDED", "FAILED"
        }:
            return run["status"]

        if (
            run["status"] == "WAITING"
            and not run["approved"]
        ):
            return "WAITING"

        self.set_status(run_id, "RUNNING")

        for name in self.order:
            # 已完成节点不再执行。
            if name in results:
                continue

            node = self.nodes[name]

            context = {
                "run_id": run_id,
                "input": json.loads(
                    run["input_json"]
                ),
                "approved": bool(
                    run["approved"]
                ),
                "dependencies": {
                    dep: results[dep]
                    for dep in node.dependencies
                }
            }

            for attempt in range(node.retries + 1):
                try:
                    output = node.handler(context)

                    self.checkpoint(
                        run_id, name, output
                    )

                    results[name] = output

                    print(
                        f"[OK] {name}, "
                        f"attempt={attempt + 1}"
                    )
                    break

                except ApprovalRequired:
                    self.set_status(
                        run_id, "WAITING"
                    )
                    return "WAITING"

                except Exception as exc:
                    print(
                        f"[ERROR] {name}: {exc}"
                    )

                    if attempt == node.retries:
                        self.set_status(
                            run_id, "FAILED"
                        )
                        return "FAILED"

        self.set_status(run_id, "SUCCEEDED")
        return "SUCCEEDED"
```

### 9.3 理解编排器的核心代码

首先是工作流定义：

```python
@dataclass(frozen=True)
class Node:
    name: str
    dependencies: tuple[str, ...]
    handler: Callable
    retries: int = 0
```

一个节点包含名称、依赖关系、执行函数和重试策略。

编排器不需要理解节点是调用模型、查询数据库还是进行数学计算。

接着是拓扑排序：

```python
self.order = tuple(
    TopologicalSorter(graph).static_order()
)
```

这一步根据节点依赖关系，计算合法的执行顺序。

最后是检查点：

```python
if name in results:
    continue
```

每次运行前，编排器都会读取已经持久化的节点结果。已经完成的节点直接跳过，从尚未完成的节点继续执行。

这就是本课最小断点恢复机制的核心。

需要注意，当前实现只能保证在单执行器、已成功写入检查点的情况下跳过已完成节点，并不能保证外部业务操作的 Exactly-once 语义。

---

## 十、定义企业经营分析工作流

创建 `workflow.py`。

```python
import argparse

from engine import (
    Node,
    WorkflowEngine,
    ApprovalRequired
)

def get_revenue(ctx):
    # Mock：模拟只读业务 API。
    return {"revenue": 120000}

def get_cost(ctx):
    return {"cost": 85000}

def calculate(ctx):
    deps = ctx["dependencies"]

    revenue = deps["revenue"]["revenue"]
    cost = deps["cost"]["cost"]

    profit = revenue - cost

    margin = (
        profit / revenue
        if revenue != 0
        else None
    )

    return {
        "revenue": revenue,
        "cost": cost,
        "profit": profit,
        "margin": margin
    }

def generate_report(ctx):
    # Mock：未来可替换为真实 LLM。
    data = ctx["dependencies"]["calculate"]

    margin = data["margin"]

    margin_text = (
        f"{margin:.2%}"
        if margin is not None
        else "无法计算"
    )

    report = (
        f"本期收入：{data['revenue']}元\n"
        f"本期成本：{data['cost']}元\n"
        f"本期利润：{data['profit']}元\n"
        f"利润率：{margin_text}\n"
        "建议结合历史数据进一步分析。"
    )

    return {"report": report}

def approval(ctx):
    if not ctx["approved"]:
        raise ApprovalRequired()

    return ctx["dependencies"]["report"]

def save_report(ctx):
    # 模拟保存：结果由编排器写入 SQLite。
    return {
        "saved": True,
        "report": (
            ctx["dependencies"]["approval"]["report"]
        )
    }

def build_engine(path="workflow.db"):
    nodes = [
        Node("revenue", (), get_revenue, 2),
        Node("cost", (), get_cost, 2),

        Node(
            "calculate",
            ("revenue", "cost"),
            calculate
        ),

        Node(
            "report",
            ("calculate",),
            generate_report
        ),

        Node(
            "approval",
            ("report",),
            approval
        ),

        Node(
            "save",
            ("approval",),
            save_report
        )
    ]

    return WorkflowEngine(nodes, path)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("--run")
    parser.add_argument(
        "--approve",
        action="store_true"
    )

    args = parser.parse_args()
    engine = build_engine()

    run_id = (
        args.run
        or engine.create_run({
            "period": "demo"
        })
    )

    print("Run ID:", run_id)

    if args.approve:
        engine.approve(run_id)

    status = engine.run(run_id)

    print("Status:", status)

    _, results = engine.load(run_id)

    if "report" in results:
        print(results["report"]["report"])
```

业务代码只负责具体任务的实现，而不负责整个流程的控制。

这就是编排器与执行节点分离带来的好处。

例如，未来需要将报表生成节点替换成真实模型，只需要修改 `generate_report()`，不必重新实现整个工作流引擎。

---

## 十一、运行与断点恢复实验

创建环境并保存前面的源码：

```bash
mkdir day43
cd day43

python3 -m venv .venv
source .venv/bin/activate

python workflow.py
```

预期输出：

```text
Run ID: <UUID>

[OK] revenue, attempt=1
[OK] cost, attempt=1
[OK] calculate, attempt=1
[OK] report, attempt=1

Status: WAITING

本期收入：120000元
本期成本：85000元
本期利润：35000元
利润率：29.17%
建议结合历史数据进一步分析。
```

程序运行到审批节点时暂停，并结束当前进程。

记录输出的 Run ID，然后重新运行：

```bash
python workflow.py --run "你的Run ID"
```

由于尚未获得审批，预期仍然返回：

```text
Status: WAITING
```

现在执行审批并恢复工作流：

```bash
python workflow.py \
  --run "你的Run ID" \
  --approve
```

预期输出：

```text
[OK] approval, attempt=1
[OK] save, attempt=1

Status: SUCCEEDED
```

注意，此时收入查询、成本查询、指标计算和报告生成节点都不会再次执行。

### 11.1 查看经营报告结果

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">教学模拟数据 · 经营分析报告</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-caption">营业收入</div>
      <div class="d-title" style="font-size:1.55em">¥120,000</div>
    </div><div class="d-grid-item">
      <div class="d-caption">经营成本</div>
      <div class="d-title" style="font-size:1.55em">¥85,000</div>
    </div><div class="d-grid-item">
      <div class="d-caption">模拟利润</div>
      <div class="d-title" style="font-size:1.55em">¥35,000</div>
    </div><div class="d-grid-item">
      <div class="d-caption">利润率</div>
      <div class="d-title" style="font-size:1.55em">29.17%</div>
    </div></div><div class="d-box" style=""><div class="d-row" style=""><div class="d-caption">收入构成</div><div style="flex:1;min-width:4px"></div><div class="d-caption">100%</div></div><div class="d-row" style=""><div class="d-box d-center" style="background:#64748b;width:70.833%;text-align:center;"><span style="color:#ffffff;font-size:.86em;">成本 70.83%</span></div><div class="d-box d-center" style="background:#16a34a;width:29.167%;text-align:center;"><span style="color:#ffffff;font-size:.86em;">利润 29.17%</span></div></div></div><div class="d-caption">这里使用收入减成本作为教学简化利润口径，不等同于完整企业财务报表中的净利润。</div></div>
```

---

## 十二、自动化测试

创建 `test_engine.py`。

```python
import tempfile
import unittest

from pathlib import Path
from graphlib import CycleError

from engine import Node, WorkflowEngine
from workflow import build_engine

class WorkflowTests(unittest.TestCase):

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)

        self.path = str(
            Path(temp.name) / "test.db"
        )

    def test_cycle_detection(self):
        with self.assertRaises(CycleError):
            WorkflowEngine([
                Node("a", ("b",), lambda c: 1),
                Node("b", ("a",), lambda c: 2)
            ], self.path)

    def test_unknown_dependency(self):
        with self.assertRaises(ValueError):
            WorkflowEngine([
                Node("a", ("missing",), lambda c: 1)
            ], self.path)

    def test_dependency_order(self):
        calls = []

        def a(ctx):
            calls.append("a")
            return 10

        def b(ctx):
            calls.append("b")
            return (
                ctx["dependencies"]["a"] * 2
            )

        engine = WorkflowEngine([
            Node("b", ("a",), b),
            Node("a", (), a)
        ], self.path)

        run_id = engine.create_run({})

        self.assertEqual(
            engine.run(run_id),
            "SUCCEEDED"
        )

        self.assertEqual(calls, ["a", "b"])

        _, results = engine.load(run_id)
        self.assertEqual(results["b"], 20)

    def test_retry(self):
        calls = []

        def unstable(ctx):
            calls.append(1)

            if len(calls) < 3:
                raise RuntimeError("Temporary error")

            return "ok"

        engine = WorkflowEngine([
            Node("unstable", (), unstable, 2)
        ], self.path)

        run_id = engine.create_run({})

        self.assertEqual(
            engine.run(run_id),
            "SUCCEEDED"
        )
        self.assertEqual(len(calls), 3)

    def test_approval_required(self):
        engine = build_engine(self.path)
        run_id = engine.create_run({})

        self.assertEqual(
            engine.run(run_id),
            "WAITING"
        )

        _, results = engine.load(run_id)
        self.assertNotIn("save", results)

    def test_resume(self):
        engine = build_engine(self.path)
        run_id = engine.create_run({})

        engine.run(run_id)

        # 创建新引擎实例，模拟重新启动。
        engine = build_engine(self.path)
        engine.approve(run_id)

        self.assertEqual(
            engine.run(run_id),
            "SUCCEEDED"
        )

        _, results = engine.load(run_id)
        self.assertTrue(results["save"]["saved"])

    def test_retry_exhausted(self):
        def broken(ctx):
            raise RuntimeError("Permanent error")

        engine = WorkflowEngine([
            Node("broken", (), broken, 1),
            Node(
                "next",
                ("broken",),
                lambda c: "should not run"
            )
        ], self.path)

        run_id = engine.create_run({})

        self.assertEqual(
            engine.run(run_id),
            "FAILED"
        )

        _, results = engine.load(run_id)
        self.assertNotIn("next", results)

if __name__ == "__main__":
    unittest.main()
```

运行：

```bash
python -m unittest -v test_engine.py
```

预期七项测试全部通过。

| 测试 | 验证目标 |
|---|---|
| 循环依赖检测 | 拒绝非法 DAG |
| 未知依赖检测 | 拒绝错误的节点配置 |
| 依赖执行顺序 | 前置节点先于后置节点执行 |
| 失败重试 | 临时故障可以恢复 |
| 审批限制 | 未审批不得执行保存 |
| 跨实例恢复 | 从持久化检查点继续 |
| 重试耗尽 | 停止执行后续依赖节点 |

本次尚未实际运行这些测试，因此上述结果属于验收预期，而非已经通过的测试报告。

---

## 十三、深入理解重试、幂等性与补偿机制

这是企业工作流编排中非常容易被忽略的部分。

### 13.1 为什么不能对所有失败无条件重试？

假设一个节点负责创建报销单。

它调用财务系统 API，财务系统成功创建报销单，但是响应在网络传输过程中丢失。

编排器看到的结果是请求超时。

如果直接重试，就有可能创建第二张报销单。

```svg
<svg viewBox="0 0 350 250" width="100%">
    <rect x="20" y="5" width="120" height="30" rx="5" fill="#2563eb12" stroke="#2563eb"></rect>
    <rect x="210" y="5" width="120" height="30" rx="5" fill="#64748b12" stroke="#64748b"></rect>
    <text x="80" y="24" font-size="12" text-anchor="middle" fill="currentColor">编排器</text>
    <text x="270" y="24" font-size="12" text-anchor="middle" fill="currentColor">财务系统</text>
    <path d="M80 35 V240 M270 35 V240" stroke="#94a3b8" stroke-dasharray="4 3"></path>
    <path d="M80 65 H270 l-6 -4 m6 4 l-6 4" stroke="#2563eb" fill="none"></path>
    <text x="175" y="58" font-size="11" text-anchor="middle" fill="currentColor">创建报销单</text>
    <rect x="225" y="80" width="90" height="25" rx="4" fill="#16a34a15" stroke="#16a34a"></rect>
    <text x="270" y="96" font-size="10" text-anchor="middle" fill="currentColor">创建成功 #001</text>
    <path d="M270 120 H175" stroke="#dc2626" stroke-dasharray="4 3"></path>
    <path d="M169 114 l12 12 m0 -12 l-12 12" stroke="#dc2626" stroke-width="2"></path>
    <text x="220" y="137" font-size="10" text-anchor="middle" fill="currentColor">响应丢失</text>
    <text x="80" y="155" font-size="10" text-anchor="middle" fill="#dc2626">请求超时</text>
    <path d="M80 180 H270 l-6 -4 m6 4 l-6 4" stroke="#d97706" fill="none"></path>
    <text x="175" y="173" font-size="11" text-anchor="middle" fill="currentColor">再次创建</text>
    <rect x="225" y="200" width="90" height="25" rx="4" fill="#dc262612" stroke="#dc2626"></rect>
    <text x="270" y="216" font-size="10" text-anchor="middle" fill="currentColor">重复创建 #002</text>
  </svg>
```

解决这类问题的常见方式，是使用幂等键。

```python
idempotency_key = f"{run_id}:create_expense"
```

每次重试使用相同的幂等键，由目标业务系统识别重复请求，并返回之前的处理结果。

前提是目标系统真正支持幂等处理，而不是仅仅在请求中增加一个字段。

### 13.2 重试策略应该如何设计？

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">重试退避策略实验</div><div class="d-seg" data-sid="c1"><button class="d-seg-btn" type="button" data-sid="c1" data-val="fixed">固定间隔</button><button class="d-seg-btn sel" type="button" data-sid="c1" data-val="exponential">指数退避</button></div><div class="d-row" style=""><span class="d-label">最大重试次数</span><div style="flex:1;min-width:4px"></div><p class="d-p">4次</p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">4</span></div><input type="range" class="d-slider-input" min="1" max="7" step="1" value="4" style="--fill:50.00%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">初始等待时间</span><div style="flex:1;min-width:4px"></div><p class="d-p">1秒</p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">1</span></div><input type="range" class="d-slider-input" min="1" max="5" step="1" value="1" style="--fill:0.00%" data-sid="c3" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><div class="d-caption">重试 1</div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#64748b;width:12.5%;height:22px;border-radius:4px;"></div></div><div class="d-box" style="width:55px;padding:0;margin:0;"><span style="font-size:.86em;">1秒</span></div></div><div class="d-row" style="align-items:center;"><div class="d-caption">重试 2</div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#64748b;width:25%;height:22px;border-radius:4px;"></div></div><div class="d-box" style="width:55px;padding:0;margin:0;"><span style="font-size:.86em;">2秒</span></div></div><div class="d-row" style="align-items:center;"><div class="d-caption">重试 3</div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#64748b;width:50%;height:22px;border-radius:4px;"></div></div><div class="d-box" style="width:55px;padding:0;margin:0;"><span style="font-size:.86em;">4秒</span></div></div><div class="d-row" style="align-items:center;"><div class="d-caption">重试 4</div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#64748b;width:100%;height:22px;border-radius:4px;"></div></div><div class="d-box" style="width:55px;padding:0;margin:0;"><span style="font-size:.86em;">8秒</span></div></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">最多请求次数</div>
      <div class="d-title" style="font-size:1.28em">5次</div>
    </div><div class="d-grid-item">
      <div class="d-caption">累计退避时间</div>
      <div class="d-title" style="font-size:1.28em">15秒</div>
    </div></div><div class="d-caption">不包含请求本身的耗时、最大退避上限和随机抖动。</div></div>
```

指数退避可以降低服务故障时的重试压力。生产环境通常还会加入随机抖动（Jitter），避免大量客户端在同一时刻集中重试。

### 13.3 补偿操作（Compensation）

假设一个采购工作流包含：

```text
冻结预算 → 创建采购单 → 通知供应商
```

如果冻结预算成功，但创建采购单永久失败，系统可能需要释放预算。

这个释放预算的操作就是补偿操作。

它并不是数据库事务中的自动回滚，而是一个独立的业务动作。

分布式系统中的 Saga 模式，正是通过一系列本地事务与相应的补偿操作，管理跨系统业务一致性。

需要注意，并不是所有业务操作都可以补偿。例如已经发送的邮件、已经泄露的信息，就无法通过简单的逆向操作恢复原状。

---

## 十四、生产级工作流引擎是怎么运行的？

```svg
<svg viewBox="0 0 350 420" width="100%">
    <rect x="95" y="5" width="160" height="36" rx="6" stroke="#64748b" fill="#64748b12"></rect>
    <text x="175" y="27" text-anchor="middle" font-size="12" fill="currentColor">API / Event Trigger</text>
    <rect x="75" y="65" width="200" height="45" rx="6" stroke="#2563eb" fill="#2563eb12"></rect>
    <text x="175" y="83" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Orchestration Engine</text>
    <text x="175" y="99" text-anchor="middle" font-size="10" fill="currentColor">流程定义 / 状态转换</text>
    <rect x="5" y="135" width="160" height="45" rx="6" stroke="#0891b2" fill="#0891b212"></rect>
    <text x="85" y="153" font-size="12" text-anchor="middle" fill="currentColor">State Store</text>
    <text x="85" y="169" font-size="10" text-anchor="middle" fill="currentColor">实例与检查点</text>
    <rect x="185" y="135" width="160" height="45" rx="6" stroke="#d97706" fill="#d9770612"></rect>
    <text x="265" y="153" font-size="12" text-anchor="middle" fill="currentColor">Scheduler</text>
    <text x="265" y="169" font-size="10" text-anchor="middle" fill="currentColor">任务调度</text>
    <rect x="95" y="205" width="160" height="36" rx="6" stroke="#8b5cf6" fill="#8b5cf612"></rect>
    <text x="175" y="227" text-anchor="middle" font-size="12" fill="currentColor">Task Queue</text>

      <rect x="5" y="265" width="110" height="35" rx="6" stroke="#16a34a" fill="#16a34a12"></rect>
      <text x="60" y="287" font-size="11" text-anchor="middle" fill="currentColor">Worker A</text>

      <rect x="120" y="265" width="110" height="35" rx="6" stroke="#16a34a" fill="#16a34a12"></rect>
      <text x="175" y="287" font-size="11" text-anchor="middle" fill="currentColor">Worker B</text>

      <rect x="235" y="265" width="110" height="35" rx="6" stroke="#16a34a" fill="#16a34a12"></rect>
      <text x="290" y="287" font-size="11" text-anchor="middle" fill="currentColor">Worker C</text>

      <rect x="5" y="325" width="110" height="35" rx="6" stroke="#64748b" fill="#64748b12"></rect>
      <text x="60" y="347" font-size="11" text-anchor="middle" fill="currentColor">LLM API</text>

      <rect x="120" y="325" width="110" height="35" rx="6" stroke="#64748b" fill="#64748b12"></rect>
      <text x="175" y="347" font-size="11" text-anchor="middle" fill="currentColor">企业系统</text>

      <rect x="235" y="325" width="110" height="35" rx="6" stroke="#64748b" fill="#64748b12"></rect>
      <text x="290" y="347" font-size="11" text-anchor="middle" fill="currentColor">知识库</text>

    <rect x="5" y="385" width="340" height="27" rx="5" stroke="#94a3b8" fill="#64748b10"></rect>
    <text x="175" y="402" text-anchor="middle" font-size="11" fill="currentColor">Tracing · Metrics · Logs · Audit</text>
    <path d="M175 41 V65 M175 110 V122 H85 V135 M175 122 H265 V135 M265 180 V192 H175 V205 M175 241 V253 H60 V265 M175 253 V265 M175 253 H290 V265 M60 300 V325 M175 300 V325 M290 300 V325" stroke="#94a3b8" fill="none"></path>
  </svg>
```

与今天的 Python 教学引擎相比，生产级架构通常会将编排器和执行器分离。

编排器负责判断应该执行什么任务，任务队列负责传递任务，Worker 负责实际执行，状态存储负责记录真实进度。

这种设计允许系统增加 Worker 数量、隔离不同类型的任务，以及处理长时间运行的工作流。

但与此同时，也引入了消息重复投递、Worker 崩溃、分布式锁、状态竞争等问题。

这些都是企业 Agent 系统不能忽略的工程挑战。

---

## 十五、主流工作流框架初步认识

今天先了解定位，不急于安装。

```widget
<div class="d-box" style=""><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">**</p><p class="d-p">**</p><span style="font-size:.86em;">主要用于批处理、数据工程和任务依赖调度，典型使用方式是定义 DAG。</span><div class="d-caption"><a href="https://airflow.apache.org/docs/" target="_blank" rel="noopener">官方文档</a></div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">**</p><p class="d-p">**</p><span style="font-size:.86em;">强调持久化执行、故障恢复和长时间运行的业务工作流。</span><div class="d-caption"><a href="https://docs.temporal.io/" target="_blank" rel="noopener">官方文档</a></div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">**</p><p class="d-p">**</p><span style="font-size:.86em;">面向有状态的 Agent 编排，支持条件路由、循环和检查点等能力。</span><div class="d-caption"><a href="https://docs.langchain.com/oss/python/langgraph/overview" target="_blank" rel="noopener">官方文档</a></div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">**</p><p class="d-p">**</p><span style="font-size:.86em;">面向可视化工作流与系统集成，适合连接多个业务应用和自动化服务。</span><div class="d-caption"><a href="https://docs.n8n.io/" target="_blank" rel="noopener">官方文档</a></div></div></div></div>
```

| 框架 | 主要关注点 | 典型场景 |
|---|---|---|
| Airflow | 数据任务依赖与调度 | 数据分析、ETL |
| Temporal | 持久化业务执行 | 长事务、跨服务流程 |
| LangGraph | 有状态 Agent 编排 | 多轮任务、智能决策 |
| n8n | 可视化自动化与集成 | 业务系统连接 |
| 自研轻量引擎 | 自定义控制逻辑 | 小型系统、原理学习 |

它们之间存在功能重叠，但设计重点不同，并不是简单的替代关系。

第45课将专门对比 LangGraph 与无框架实现。

本节未实时核验这些框架的最新版本，因此这里只介绍相对稳定的设计定位，不提供未经核实的版本号或最新 API 用法。

---

## 十六、当前教学引擎的工程缺陷

今天实现的引擎是一个教学原型，距离企业生产标准仍然有明显差距。

| 能力 | 当前实现 | 生产环境要求 |
|---|---|---|
| 任务依赖 | 静态 DAG | 支持版本管理和动态路由 |
| 并发 | 串行执行 | 并发控制与资源调度 |
| 重试 | 立即重试 | 错误分类、退避、抖动 |
| 检查点 | SQLite 节点结果 | 持久化状态与一致性 |
| 人工审批 | 布尔标志 | 可信身份、审批范围、有效期 |
| 幂等性 | 跳过已保存节点 | 外部操作幂等与对账 |
| 多 Worker | 不支持 | 租约、锁与任务领取 |
| 工作流升级 | 不支持 | 定义版本绑定与迁移 |
| 可观测性 | 控制台日志 | Trace、Metrics、Audit |
| 安全性 | 本地模拟 | RBAC、租户隔离、最小权限 |

尤其需要注意两个问题：

第一，节点的业务操作和检查点写入并不一定处于同一个事务中。如果业务操作成功后、检查点保存前发生崩溃，恢复执行时可能重复操作。

第二，当前引擎没有工作流定义版本绑定。如果修改节点名称或依赖关系，再恢复旧实例，可能导致错误的执行结果。

后续课程会逐步解决这些问题，而不是通过增加一个 Agent 框架就假设问题已经消失。

---

## 十七、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第43课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行经营分析工作流**
      <div class="d-caption">验收标准：完成报告生成、暂停、退出进程、重新启动和审批恢复。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证全部7项自动化测试**
      <div class="d-caption">验收标准：保存真实测试日志，记录遇到的异常和修复方式。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：新增税费计算节点**
      <div class="d-caption">验收标准：使报告节点依赖利润和税费计算结果，使用确定性代码完成计算。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：设计报销审批工作流**
      <div class="d-caption">验收标准：画出5000元以下和以上的不同审批路径，并标记哪些节点可以调用LLM。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：实现指数退避**
      <div class="d-caption">验收标准：支持可配置重试次数、退避上限和可替换的sleep函数。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：实现节点级审批**
      <div class="d-caption">验收标准：将全局approved标志替换为与节点、审批人及参数绑定的审批记录。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="Day43 作业记录
- [ ] 运行经营分析工作流
完成报告生成、暂停、退出进程、重新启动和审批恢复。
- [ ] 验证全部7项自动化测试
保存真实测试日志，记录遇到的异常和修复方式。
- [ ] 新增税费计算节点
使报告节点依赖利润和税费计算结果，使用确定性代码完成计算。
- [ ] 设计报销审批工作流
画出5000元以下和以上的不同审批路径，并标记哪些节点可以调用LLM。
- [ ] 实现指数退避
支持可配置重试次数、退避上限和可替换的sleep函数。
- [ ] 实现节点级审批
将全局approved标志替换为与节点、审批人及参数绑定的审批记录。">复制验收记录</button></div>
```

考虑到你已有软件开发经验，本课最值得深入思考的不是如何使用拓扑排序，而是如何保证业务操作、工作流状态和执行检查点之间的一致性。

---

## 十八、课后自测

提交自测

---

## 十九、参考资料

本课实践使用 Python 标准库，不依赖第三方模型 SDK，也不需要 API 密钥。

| 原始资料 | 建议阅读重点 |
|---|---|
| [Python 3.11 graphlib](https://docs.python.org/3.11/library/graphlib.html) | 拓扑排序、循环检测 |
| [Python 3.11 sqlite3](https://docs.python.org/3.11/library/sqlite3.html) | 状态持久化与事务 |
| [Building Effective Agents — Anthropic](https://www.anthropic.com/research/building-effective-agents) | Workflow 与 Agent 的区别 |
| [Temporal 官方文档](https://docs.temporal.io/) | Durable Execution |
| [Apache Airflow 官方文档](https://airflow.apache.org/docs/) | DAG 与任务调度 |
| [AWS：Timeouts, retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) | 重试、超时与随机退避 |
| [LangGraph 官方文档](https://docs.langchain.com/oss/python/langgraph/overview) | 有状态 Agent 编排 |

以上为本课推荐的原始技术资料。本次未进行实时网页核验，不将其描述为已经完成最新版本调研。

## 二十、本课知识结构总结

```svg
<svg viewBox="0 0 350 285" width="100%">
    <rect x="85" y="5" width="180" height="40" rx="6" stroke="#2563eb" fill="#2563eb12"></rect>
    <text x="175" y="29" font-size="14" font-weight="bold" text-anchor="middle" fill="currentColor">工作流编排</text>

      <rect x="5" y="80" width="110" height="130" rx="6" stroke="#2563eb" fill="#2563eb08"></rect>
      <text x="60" y="102" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">流程定义</text>

        <rect x="13" y="115" width="94" height="23" rx="4" stroke="#2563eb70" fill="#2563eb10"></rect>
        <text x="60" y="130" font-size="11" text-anchor="middle" fill="currentColor">DAG</text>

        <rect x="13" y="144" width="94" height="23" rx="4" stroke="#2563eb70" fill="#2563eb10"></rect>
        <text x="60" y="159" font-size="11" text-anchor="middle" fill="currentColor">状态机</text>

        <rect x="13" y="173" width="94" height="23" rx="4" stroke="#2563eb70" fill="#2563eb10"></rect>
        <text x="60" y="188" font-size="11" text-anchor="middle" fill="currentColor">条件与循环</text>

      <rect x="120" y="80" width="110" height="130" rx="6" stroke="#8b5cf6" fill="#8b5cf608"></rect>
      <text x="175" y="102" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">运行时控制</text>

        <rect x="128" y="115" width="94" height="23" rx="4" stroke="#8b5cf670" fill="#8b5cf610"></rect>
        <text x="175" y="130" font-size="11" text-anchor="middle" fill="currentColor">调度</text>

        <rect x="128" y="144" width="94" height="23" rx="4" stroke="#8b5cf670" fill="#8b5cf610"></rect>
        <text x="175" y="159" font-size="11" text-anchor="middle" fill="currentColor">执行</text>

        <rect x="128" y="173" width="94" height="23" rx="4" stroke="#8b5cf670" fill="#8b5cf610"></rect>
        <text x="175" y="188" font-size="11" text-anchor="middle" fill="currentColor">检查点</text>

      <rect x="235" y="80" width="110" height="130" rx="6" stroke="#16a34a" fill="#16a34a08"></rect>
      <text x="290" y="102" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">可靠性治理</text>

        <rect x="243" y="115" width="94" height="23" rx="4" stroke="#16a34a70" fill="#16a34a10"></rect>
        <text x="290" y="130" font-size="11" text-anchor="middle" fill="currentColor">重试</text>

        <rect x="243" y="144" width="94" height="23" rx="4" stroke="#16a34a70" fill="#16a34a10"></rect>
        <text x="290" y="159" font-size="11" text-anchor="middle" fill="currentColor">幂等</text>

        <rect x="243" y="173" width="94" height="23" rx="4" stroke="#16a34a70" fill="#16a34a10"></rect>
        <text x="290" y="188" font-size="11" text-anchor="middle" fill="currentColor">补偿</text>

    <path d="M175 45 V62 H60 V80 M175 62 V80 M175 62 H290 V80 M60 210 V225 H175 V245 M175 210 V245 M290 210 V225 H175" stroke="#94a3b8" fill="none"></path>
    <rect x="45" y="245" width="260" height="35" rx="6" stroke="#64748b" fill="#64748b12"></rect>
    <text x="175" y="267" font-size="12" text-anchor="middle" fill="currentColor">可控、可恢复的企业 Agent 系统</text>
  </svg>
```

本课最重要的认知是：**Agent 解决不确定性决策问题，工作流编排解决任务协调与执行控制问题，两者共同构成企业智能系统的重要基础。**

## 参考答案

| 题号 | 答案 | 核心知识点 |
|---|---|---|
| 1 | B | 编排器与执行器职责分离 |
| 2 | C | DAG 的无环约束 |
| 3 | D | 持久化与事件驱动恢复 |
| 4 | A | 幂等性与外部业务一致性 |
| 5 | C | 任务依赖与并发执行的区别 |
