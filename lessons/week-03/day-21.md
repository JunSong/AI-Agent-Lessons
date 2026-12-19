---
lesson: 21
week: 3
day: 7
title: "周综合项目：从零实现任务分解 Agent"
duration: "75 分钟"
license: CC-BY-NC-SA-4.0
---
# 第 21 课：周综合项目：从零实现任务分解 Agent
```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">W3 · Day7｜Agent 核心原理</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计 75 分钟</div></div>
```

```widget
<div class="d-row" style=""><span style="color:var(--d-t2);font-size:.86em;">课程推送进度</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>21 / 84</strong></p></div>
```

课程已推进至25% · 第三周收官 · 实际学习进度待确认

经过前三周的学习，我们已经接触了大语言模型、Prompt、Tool Calling、Agent 控制循环、状态机、工具注册中心、失败重试和终止条件。

今天，我们要把这些原本独立的知识点串联起来，开发一个能够分析企业工单的 Agent。

这是一个教学版 Agent Runtime。我们暂时不使用 LangChain、LangGraph 等框架，因为现阶段最重要的是理解这些框架究竟替我们解决了什么问题。

## 一、学习目标

- 理解任务分解、任务依赖、计划执行和动态调整的关系。
- 掌握 Planner、Executor、Tool Registry、State Store 等核心组件的职责。
- 使用 Python 和 SQLite 实现一个具有任务分解、工具调用、状态保存、有限重试和执行预算的 Agent 原型。

| 学习环节 | 建议时间 |
|---|---|
| 任务分解原理 | 15分钟 |
| 系统架构与企业案例 | 15分钟 |
| 项目编码实践 | 30分钟 |
| 测试与作业 | 15分钟 |

## 二、什么是任务分解？

### 2.1 从一个复杂问题说起

假设公司的客服主管提出一个需求：

> 帮我分析最近的客户投诉工单，统计主要投诉类型，找出最严重的问题，并给出处理建议。

如果我们直接把这个问题交给一个没有工具的大语言模型，它可能会生成一份看起来很专业的分析报告。

但它没有公司的真实工单数据，因此无法保证报告中的数字和结论是真实的。

正确的做法是将复杂任务拆解成多个可以执行、可以验证的子任务。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#2563eb15;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">复杂任务</div><p class="d-p">分析客户投诉并提出建议</p></div><svg viewBox="0 0 320 35" width="100%">
    <path d="M160 0 V15 H40 V35 M160 15 H120 V35 M160 15 H200 V35 M160 15 H280 V35" stroke="currentColor" opacity=".5" fill="none"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(4,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🗄️</span>
          <span style="font-size:.86em;font-weight:600;">获取工单</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">◆</span>
          <span style="font-size:.86em;font-weight:600;">统计分类</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">⚠️</span>
          <span style="font-size:.86em;font-weight:600;">识别风险</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">📄</span>
          <span style="font-size:.86em;font-weight:600;">生成报告</span>
        </div>
      </div></div><div class="d-caption">将抽象的业务目标转换为可执行的子任务</div></div>
```

任务分解（Task Decomposition）的本质，是把无法直接完成的复杂目标，转换为一组具有明确输入、输出和完成条件的子任务。

这与传统软件开发中的函数拆分、模块划分有相似之处。

区别在于，Agent 可以根据用户提出的不同目标，在运行时选择或生成不同的任务计划，而不一定需要开发者提前编写所有业务流程。

### 2.2 任务分解不等于任务执行

这两个概念必须区分清楚。

| 概念 | 职责 | 示例 |
|---|---|---|
| Planning | 制定执行计划 | 决定先获取工单，再统计 |
| Execution | 实际执行任务 | 调用数据库查询函数 |
| Observation | 获取执行结果 | 得到100条工单 |
| Replanning | 根据结果调整计划 | 数据不足时补充查询 |
| Verification | 验证完成情况 | 检查统计结果是否正确 |

模型生成了一个任务计划，并不意味着这些任务已经完成。

就像开发人员写了一份技术方案，并不意味着系统已经开发上线。

## 三、任务之间的依赖关系

### 3.1 串行、并行与条件执行

并不是所有子任务都必须按照固定顺序执行。

例如，获取工单之后，统计投诉类型和识别高风险工单可以分别执行。生成最终报告则必须等待这两个任务完成。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 280" width="100%">

      <rect x="100" y="5" width="140" height="36" rx="7" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="170" y="28" font-size="12" text-anchor="middle" fill="currentColor">获取工单数据</text>

      <rect x="10" y="90" width="145" height="36" rx="7" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
      <text x="82.5" y="113" font-size="12" text-anchor="middle" fill="currentColor">统计投诉类型</text>

      <rect x="185" y="90" width="145" height="36" rx="7" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
      <text x="257.5" y="113" font-size="12" text-anchor="middle" fill="currentColor">识别高风险工单</text>

      <rect x="100" y="175" width="140" height="36" rx="7" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
      <text x="170" y="198" font-size="12" text-anchor="middle" fill="currentColor">汇总分析报告</text>

      <rect x="100" y="240" width="140" height="36" rx="7" fill="#64748b" fill-opacity=".1" stroke="#64748b"></rect>
      <text x="170" y="263" font-size="12" text-anchor="middle" fill="currentColor">验证并返回结果</text>

    <path d="M170 41 V62 H82 V90 M170 62 H257 V90 M82 126 V149 H170 V175 M257 126 V149 H170 M170 211 V240" stroke="currentColor" opacity=".65" stroke-width="1.5" fill="none"></path>
    <text x="170" y="80" font-size="10" text-anchor="middle" fill="currentColor">可并行</text>
    <text x="170" y="165" font-size="10" text-anchor="middle" fill="currentColor">等待依赖完成</text>
  </svg><div class="d-caption">工单分析任务依赖图（DAG）</div></div>
```

这种结构可以用有向无环图（Directed Acyclic Graph，DAG）表示。

- 节点代表子任务。
- 有向边代表任务依赖。
- 无环意味着不存在相互等待、永远无法启动的循环依赖。

例如，A依赖B，B又依赖A，那么两个任务都无法先执行。

本课会使用 DAG 表达任务计划，但执行器暂时采用串行调度，以降低实现难度。真正的并发调度将在第七周展开。

### 3.2 一个任务计划应该包含什么？

下面是一个简化的任务计划：

```json
{
  "goal": "分析客户投诉工单",
  "tasks": [
    {
      "id": "t1",
      "tool": "fetch_tickets",
      "depends_on": []
    },
    {
      "id": "t2",
      "tool": "count_categories",
      "depends_on": ["t1"]
    },
    {
      "id": "t3",
      "tool": "find_high_risk",
      "depends_on": ["t1"]
    },
    {
      "id": "t4",
      "tool": "build_report",
      "depends_on": ["t2", "t3"]
    }
  ]
}
```

这个计划至少表达了三件事情：需要执行哪些任务、每个任务调用哪个工具、任务之间有什么依赖。

在真实系统中，还应该包含参数、输出约束、执行权限、超时时间和验收条件。

## 四、Agent 的三种规划方式

```widget
<div class="d-box" style=""><div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>方式一：Plan-and-Execute（先规划，再执行）</strong></p><div class="d-row" style="align-items:center;"><div class="d-box d-col d-center" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">制定计划</span></div><span class="d-icon" style="color:var(--d-t2);">→</span><div class="d-box d-col d-center" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">执行任务</span></div><span class="d-icon" style="color:var(--d-t2);">→</span><div class="d-box d-col d-center" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">最终结果</span></div></div><p class="d-p">适合目标明确、任务之间存在清晰依赖关系的场景。计划容易审查，但可能无法适应执行过程中出现的新情况。</p></div><div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>方式二：ReAct 风格的迭代执行</strong></p><svg viewBox="0 0 320 105" width="100%">

        <rect x="5" y="8" width="90" height="36" rx="6" fill="#2563eb12" stroke="#648bc8"></rect>
        <text x="50" y="30" text-anchor="middle" font-size="13" fill="currentColor">决策</text>

        <rect x="115" y="8" width="90" height="36" rx="6" fill="#2563eb12" stroke="#648bc8"></rect>
        <text x="160" y="30" text-anchor="middle" font-size="13" fill="currentColor">行动</text>

        <rect x="225" y="8" width="90" height="36" rx="6" fill="#2563eb12" stroke="#648bc8"></rect>
        <text x="270" y="30" text-anchor="middle" font-size="13" fill="currentColor">观察</text>

      <path d="M95 26 H115 M205 26 H225 M270 44 V75 H50 V44" stroke="currentColor" fill="none"></path>
      <path d="M109 22 L115 26 L109 30 M219 22 L225 26 L219 30 M46 50 L50 44 L54 50" stroke="currentColor" fill="none"></path>
      <text x="160" y="91" font-size="11" text-anchor="middle" fill="currentColor">根据观察结果继续决策</text>
    </svg><p class="d-p">适合探索性任务，例如故障排查、资料研究。灵活性更高，但模型调用次数和执行路径更难预测。</p></div><div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>方式三：Plan-and-Replan（规划与动态调整）</strong></p><div class="d-row" style="align-items:center;"><div class="d-box d-col d-center" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">初始计划</span></div><span class="d-icon" style="color:var(--d-t2);">→</span><div class="d-box d-col d-center" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">执行反馈</span></div><span class="d-icon" style="color:var(--d-t2);">→</span><div class="d-box d-col d-center" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">调整计划</span></div></div><p class="d-p">结合整体规划与局部调整能力，适合较复杂的企业任务，但需要更严格的状态管理和预算控制。</p></div></div>
```

今天采用第一种方式，先实现可控的计划执行器。动态重新规划留作扩展练习。

## 五、企业案例：客服工单分析 Agent

假设我们有以下工单数据。

| 工单编号 | 投诉类型 | 严重程度 | 内容 |
|---|---|---|---|
| T001 | 物流 | 普通 | 配送延迟 |
| T002 | 退款 | 高 | 退款长时间未到账 |
| T003 | 物流 | 高 | 商品丢失 |
| T004 | 商品质量 | 普通 | 包装破损 |
| T005 | 退款 | 普通 | 退款进度咨询 |
| T006 | 物流 | 普通 | 物流信息未更新 |

Agent 需要自动完成统计与风险识别。

```widget
<div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">工单总数</div>
      <div class="d-title" style="font-size:1.55em">6</div>
    </div><div class="d-grid-item">
      <div class="d-caption">高风险工单</div>
      <div class="d-title" style="font-size:1.55em">2</div>
    </div><div class="d-grid-item">
      <div class="d-caption">高风险占比</div>
      <div class="d-title" style="font-size:1.55em">33.3%</div>
    </div></div>
```

---

投诉类型分布

```chart
{"chartType":"bar","xKey":"category","series":[{"dataKey":"count","label":"工单数量","axisLabel":"工单数量","valueSuffix":" 条"}],"yAxisMin":0,"yAxisMax":4,"data":[{"category":"物流","count":3},{"category":"退款","count":2},{"category":"商品质量","count":1}]}
```

教学模拟数据，并非真实企业运营数据。

基于这些真实输入（在本课中为模拟数据），Agent 可以得出：物流投诉占比最高，退款与物流各存在一条高风险工单，应优先交由人工客服处理。

### Agent 的业务边界

| 允许执行 | 不允许执行 |
|---|---|
| 查询授权范围内的工单 | 查询其他租户的工单 |
| 统计投诉类型 | 篡改工单数据 |
| 识别高风险问题 | 自动批准退款 |
| 生成处理建议 | 擅自关闭工单 |
| 保存分析过程 | 未经授权联系客户 |

统计工作应该由确定性的程序完成，而不是让大模型直接数工单。

大模型更适合任务理解、规划、语义分析和自然语言总结。程序负责精确计算、权限判断和业务执行。

## 六、系统技术架构

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Task Agent Runtime v0.1</div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>用户任务 / CLI</strong></p><div class="d-caption">输入业务目标</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="background:#2563eb12;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Planner 规划器</strong></p><div class="d-caption">Mock Planner / 可替换的 LLM Planner</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Plan Validator</strong></p><div class="d-caption">任务ID · 工具白名单 · 依赖关系 · DAG校验</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="background:#0d948810;border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Executor 执行器</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">依赖调度</span></div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">状态转换</span></div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">有限重试</span></div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">执行预算</span></div>
        </div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">🔧</span>
        <strong>Tool Registry</strong>
        <div class="d-caption">工具注册与调用</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">🗄️</span>
        <strong>State Store</strong>
        <div class="d-caption">SQLite 状态持久化</div>
      </div>
    </div></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">工单查询工具</span></div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">分类统计工具</span></div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">风险识别工具</span></div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">报告生成工具</span></div>
      </div></div><div class="d-caption">规划与执行分离，所有工具调用经过可信程序控制。</div></div>
```

### 核心组件职责

| 组件 | 负责什么 | 不负责什么 |
|---|---|---|
| Planner | 生成任务计划 | 直接操作业务系统 |
| Validator | 校验计划是否合法 | 判断业务目标是否最优 |
| Executor | 调度与执行任务 | 自行扩大工具权限 |
| Tool Registry | 管理允许调用的工具 | 信任任意模型生成的函数名 |
| State Store | 保存执行状态与结果 | 自动理解任务语义 |

这个架构最重要的特点是：规划器可以替换，但可信执行层不应该随着模型的更换而改变。

## 七、交互演示：任务计划如何执行？

点击下面的执行按钮，观察任务之间的依赖关系以及状态变化。

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">Agent 执行模拟器</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/4</div></div><div class="d-box d-bar" style="background:#88888825;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">▶️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>获取工单数据</strong></p><div class="d-caption">fetch_tickets · 依赖：无</div><div class="d-caption">就绪</div></div></div><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">🔒</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>统计投诉类型</strong></p><div class="d-caption">count_categories · 依赖：t1</div><div class="d-caption">等待前置任务</div></div></div><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">🔒</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>识别高风险工单</strong></p><div class="d-caption">find_high_risk · 依赖：t1</div><div class="d-caption">等待前置任务</div></div></div><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">🔒</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>生成分析报告</strong></p><div class="d-caption">build_report · 依赖：t2, t3</div><div class="d-caption">等待前置任务</div></div></div><hr class="d-divider"/><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>模拟首次查询失败</span></label><div class="d-row" style=""><div class="d-caption">累计执行尝试</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>0 次</strong></p></div><div class="d-row" style=""><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b2">重置</button><button class="d-btn d-btn-block" type="button"  data-bsid="b3">执行下一步</button></div><div class="d-caption">这是前端教学模拟，不会调用真实模型、数据库或业务系统。</div></div>
```

注意观察：如果获取工单失败，后续统计和风险识别任务都不能提前执行。

这就是依赖调度器存在的意义。

## 八、动手实践：实现最小任务分解 Agent

### 8.1 环境与目录

本课使用 Python 标准库和 SQLite，不需要安装第三方依赖，也不需要 API Key。

```bash
mkdir day21-task-agent
cd day21-task-agent

python3 --version

touch tools.py
touch planner.py
touch executor.py
touch main.py
touch test_agent.py
```

项目结构如下：

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span class="d-icon">📁</span><p class="d-p"><strong>day21-task-agent/</strong></p></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;font-weight:600;">tools.py</span><div class="d-caption">工具注册与业务逻辑</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;font-weight:600;">planner.py</span><div class="d-caption">任务规划与合法性校验</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;font-weight:600;">executor.py</span><div class="d-caption">任务调度、重试与状态保存</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;font-weight:600;">main.py</span><div class="d-caption">CLI 入口</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;font-weight:600;">test_agent.py</span><div class="d-caption">自动化测试</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:16px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">🗄️</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;font-weight:600;">agent.db</span><div class="d-caption">运行后自动生成</div></div></div></div>
```

### 8.2 实现业务工具

文件：`tools.py`

```python
from collections import Counter

class TransientError(Exception):
    pass

TICKETS = [
    {"id": "T001", "category": "物流", "risk": "normal"},
    {"id": "T002", "category": "退款", "risk": "high"},
    {"id": "T003", "category": "物流", "risk": "high"},
    {"id": "T004", "category": "商品质量", "risk": "normal"},
    {"id": "T005", "category": "退款", "risk": "normal"},
    {"id": "T006", "category": "物流", "risk": "normal"},
]

def fetch_tickets(inputs):
    return [dict(ticket) for ticket in TICKETS]

def count_categories(inputs):
    tickets = inputs["t1"]

    return {
        "total": len(tickets),
        "categories": dict(
            Counter(t["category"] for t in tickets)
        )
    }

def find_high_risk(inputs):
    return [
        t["id"]
        for t in inputs["t1"]
        if t["risk"] == "high"
    ]

def build_report(inputs):
    stats = inputs["t2"]
    high_risk = inputs["t3"]

    return {
        "total": stats["total"],
        "categories": stats["categories"],
        "high_risk_ids": high_risk,
        "recommendation": (
            "优先人工处理高风险工单"
            if high_risk
            else "按常规流程处理"
        )
    }

TOOLS = {
    "fetch_tickets": fetch_tickets,
    "count_categories": count_categories,
    "find_high_risk": find_high_risk,
    "build_report": build_report,
}
```

这里的 `TOOLS` 就是最简单的工具注册中心。

执行器只能通过这个字典访问已注册的工具，不使用 `eval()` 或任意动态函数执行。

### 8.3 实现 Planner 与计划校验

文件：`planner.py`

```python
from dataclasses import dataclass
from tools import TOOLS

@dataclass(frozen=True)
class Task:
    id: str
    tool: str
    depends_on: tuple[str, ...] = ()

class MockPlanner:

    def plan(self, goal: str) -> list[Task]:
        if not goal.strip():
            raise ValueError("任务目标不能为空")

        return [
            Task("t1", "fetch_tickets"),
            Task("t2", "count_categories", ("t1",)),
            Task("t3", "find_high_risk", ("t1",)),
            Task("t4", "build_report", ("t2", "t3")),
        ]

def validate_plan(tasks: list[Task]):
    if not tasks:
        raise ValueError("EMPTY_PLAN")

    if len(tasks) > 20:
        raise ValueError("PLAN_TOO_LARGE")

    ids = {task.id for task in tasks}

    if len(ids) != len(tasks):
        raise ValueError("DUPLICATE_TASK_ID")

    for task in tasks:
        if task.tool not in TOOLS:
            raise ValueError("UNKNOWN_TOOL")

        if not set(task.depends_on) <= ids:
            raise ValueError("UNKNOWN_DEPENDENCY")

    # 拓扑排序思想：逐步移除依赖已满足的任务
    remaining = list(tasks)
    resolved = set()

    while remaining:
        ready = [
            t for t in remaining
            if set(t.depends_on) <= resolved
        ]

        if not ready:
            raise ValueError("CYCLIC_DEPENDENCY")

        for task in ready:
            resolved.add(task.id)
            remaining.remove(task)
```

这里实现了一个重要的算法：拓扑排序式依赖校验。

如果所有剩余任务都依赖尚未完成的其他任务，就说明计划无法继续调度。在已排除不存在的依赖节点之后，这意味着存在循环依赖。

需要明确的是，`MockPlanner` 会对任意非空目标返回同一套工单分析计划，它不具备真正的自然语言任务理解能力。这是为了独立验证执行架构而设计的测试替身。

### 8.4 实现任务执行器

文件：`executor.py`

```python
import json
import sqlite3
import time
import uuid

from tools import TOOLS, TransientError
from planner import validate_plan

class Executor:

    def __init__(self, db_path="agent.db"):
        self.db = sqlite3.connect(db_path)

        self.db.execute("""
            CREATE TABLE IF NOT EXISTS task_events (
                seq INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL,
                task_id TEXT NOT NULL,
                status TEXT NOT NULL,
                payload TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        self.db.commit()

    def close(self):
        self.db.close()

    def record(self, run_id, task_id, status, payload=None):
        self.db.execute("""
            INSERT INTO task_events
                (run_id, task_id, status, payload)
            VALUES (?, ?, ?, ?)
        """, (
            run_id,
            task_id,
            status,
            json.dumps(payload, ensure_ascii=False)
        ))

        self.db.commit()

    def run(
        self,
        tasks,
        max_calls=10,
        max_retries=2,
        timeout=10
    ):
        validate_plan(tasks)

        if max_calls < 1 or max_retries < 0 or timeout <= 0:
            raise ValueError("INVALID_BUDGET")

        run_id = str(uuid.uuid4())
        deadline = time.monotonic() + timeout

        pending = list(tasks)
        results = {}
        calls = 0
        current = None

        self.record(run_id, "_run", "RUNNING")

        def check_time():
            if time.monotonic() >= deadline:
                raise RuntimeError("TIME_LIMIT")

        try:
            while pending:
                check_time()

                current = next(
                    (
                        task for task in pending
                        if set(task.depends_on) <= results.keys()
                    ),
                    None
                )

                if current is None:
                    raise RuntimeError("NO_READY_TASK")

                inputs = {
                    dep: results[dep]
                    for dep in current.depends_on
                }

                self.record(
                    run_id, current.id, "RUNNING"
                )

                for attempt in range(max_retries + 1):
                    check_time()

                    if calls >= max_calls:
                        raise RuntimeError("CALL_LIMIT")

                    calls += 1

                    try:
                        output = TOOLS[current.tool](inputs)
                        check_time()
                        break

                    except TransientError as exc:
                        self.record(
                            run_id,
                            current.id,
                            "RETRYABLE_ERROR",
                            {"attempt": attempt + 1}
                        )

                        if attempt >= max_retries:
                            raise

                        delay = 0.05 * 2 ** attempt

                        if time.monotonic() + delay >= deadline:
                            raise RuntimeError("TIME_LIMIT")

                        time.sleep(delay)

                self.record(
                    run_id,
                    current.id,
                    "SUCCESS",
                    output
                )

                results[current.id] = output
                pending.remove(current)
                current = None

            self.record(run_id, "_run", "SUCCESS")

            return {
                "run_id": run_id,
                "status": "SUCCESS",
                "calls": calls,
                "results": results
            }

        except Exception as exc:
            reason = str(exc)

            if current is not None:
                self.record(
                    run_id,
                    current.id,
                    "FAILED",
                    {"reason": reason}
                )

            self.record(
                run_id,
                "_run",
                "FAILED",
                {"reason": reason}
            )

            return {
                "run_id": run_id,
                "status": "FAILED",
                "reason": reason,
                "calls": calls,
                "results": results
            }
```

这段代码完成了整个项目最核心的执行机制。

每轮循环都会寻找一个依赖已满足的任务，然后从工具注册中心获取对应的函数，执行函数并记录结果。

如果工具发生临时故障，执行器可以有限重试。如果调用次数或时间预算耗尽，则停止任务，并返回已经成功完成的部分结果。

### 8.5 执行时序图

```mermaid
sequenceDiagram
    participant U as User
    participant P as Planner
    participant V as Validator
    participant E as Executor
    participant T as Tools
    participant S as SQLite

    U->>P: 提交任务目标
    P-->>U: 返回任务计划
    U->>E: 提交计划
    E->>V: 校验计划
    V-->>E: 校验通过
    E->>S: 保存 RUNNING
    loop 调度就绪任务
        E->>T: 执行工具
        T-->>E: 返回执行结果
        E->>S: 保存任务状态与结果
    end
    E->>S: 保存最终状态
    E-->>U: 返回分析报告
```

这里使用的 SQLite 是执行事件存储，不是完整的工作流恢复引擎。虽然记录了任务状态，但程序崩溃后自动恢复尚未实现。

### 8.6 实现 CLI 入口

文件：`main.py`

```python
import json

from planner import MockPlanner
from executor import Executor

def main():
    goal = "分析客户投诉工单并生成报告"

    planner = MockPlanner()
    tasks = planner.plan(goal)

    executor = Executor()

    try:
        result = executor.run(tasks)

        print(json.dumps(
            result,
            ensure_ascii=False,
            indent=2
        ))

    finally:
        executor.close()

if __name__ == "__main__":
    main()
```

运行：

```bash
python3 main.py
```

预期结果中的核心报告如下：

```json
{
  "status": "SUCCESS",
  "calls": 4,
  "results": {
    "t4": {
      "total": 6,
      "categories": {
        "物流": 3,
        "退款": 2,
        "商品质量": 1
      },
      "high_risk_ids": [
        "T002",
        "T003"
      ],
      "recommendation": "优先人工处理高风险工单"
    }
  }
}
```

实际程序还会返回 `run_id` 以及其他三个任务的中间结果。

## 九、查看 Agent 的执行记录

执行完成之后，当前目录应该出现 `agent.db`。

如果 Mac 上安装了 SQLite 命令行工具，可以使用：

```bash
sqlite3 agent.db
```

查询执行记录：

```sql
SELECT task_id, status, created_at
FROM task_events
ORDER BY seq;
```

预期记录：

| task_id | status |
|---|---|
| _run | RUNNING |
| t1 | RUNNING |
| t1 | SUCCESS |
| t2 | RUNNING |
| t2 | SUCCESS |
| t3 | RUNNING |
| t3 | SUCCESS |
| t4 | RUNNING |
| t4 | SUCCESS |
| _run | SUCCESS |

为什么要保存这些记录？

因为企业 Agent 不能只提供最终答案。我们还需要知道它调用过哪些工具、任务在哪一步失败、执行过多少次、产生了哪些中间结果。

这些信息将成为后续 Trace、可观测性、审计日志和故障恢复的基础。

## 十、编写自动化测试

文件：`test_agent.py`

```python
import unittest
from unittest.mock import patch

from planner import Task, MockPlanner, validate_plan
from executor import Executor
from tools import TOOLS, TransientError

class AgentTest(unittest.TestCase):

    def setUp(self):
        self.executor = Executor(":memory:")
        self.tasks = MockPlanner().plan("分析工单")

    def tearDown(self):
        self.executor.close()

    def test_success(self):
        result = self.executor.run(self.tasks)

        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["calls"], 4)

        report = result["results"]["t4"]

        self.assertEqual(report["total"], 6)
        self.assertEqual(report["categories"]["物流"], 3)
        self.assertEqual(len(report["high_risk_ids"]), 2)

    def test_unknown_tool(self):
        with self.assertRaisesRegex(
            ValueError, "UNKNOWN_TOOL"
        ):
            validate_plan([
                Task("t1", "delete_database")
            ])

    def test_cycle(self):
        with self.assertRaisesRegex(
            ValueError, "CYCLIC_DEPENDENCY"
        ):
            validate_plan([
                Task("a", "fetch_tickets", ("b",)),
                Task("b", "fetch_tickets", ("a",)),
            ])

    def test_missing_dependency(self):
        with self.assertRaisesRegex(
            ValueError, "UNKNOWN_DEPENDENCY"
        ):
            validate_plan([
                Task("a", "fetch_tickets", ("missing",))
            ])

    def test_duplicate_id(self):
        with self.assertRaisesRegex(
            ValueError, "DUPLICATE_TASK_ID"
        ):
            validate_plan([
                Task("a", "fetch_tickets"),
                Task("a", "fetch_tickets"),
            ])

    def test_call_budget(self):
        result = self.executor.run(
            self.tasks,
            max_calls=2
        )

        self.assertEqual(result["status"], "FAILED")
        self.assertEqual(result["reason"], "CALL_LIMIT")
        self.assertEqual(result["calls"], 2)
        self.assertNotIn("t4", result["results"])

    def test_transient_recovery(self):
        original = TOOLS["fetch_tickets"]
        attempts = []

        def flaky(inputs):
            attempts.append(1)

            if len(attempts) == 1:
                raise TransientError("temporary")

            return original(inputs)

        with patch.dict(
            TOOLS, {"fetch_tickets": flaky}
        ):
            result = self.executor.run(self.tasks)

        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["calls"], 5)

    def test_permanent_failure(self):
        def broken(inputs):
            raise ValueError("invalid data")

        with patch.dict(
            TOOLS, {"fetch_tickets": broken}
        ):
            result = self.executor.run(self.tasks)

        self.assertEqual(result["status"], "FAILED")
        self.assertEqual(result["calls"], 1)
        self.assertEqual(result["results"], {})

if __name__ == "__main__":
    unittest.main()
```

运行测试：

```bash
python3 -m unittest -v
```

预期：

```text
Ran 8 tests

OK
```

本次没有实际运行上述项目源码，因此这里是预期结果，不是已经通过的测试报告。

## 十一、如何将 Mock Planner 替换为真实 LLM？

当前项目已经有了任务执行器，但规划器仍然是固定的。

从架构上看，接入真实模型时，我们只需要替换 Planner。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">🧪</span>
        <strong>Mock Planner</strong>
        <div class="d-caption">固定任务计划</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">🧠</span>
        <strong>LLM Planner</strong>
        <div class="d-caption">动态生成计划</div>
      </div>
    </div></div><svg viewBox="0 0 320 38" width="100%">
    <path d="M80 0 V15 H160 V38 M240 0 V15 H160" stroke="currentColor" fill="none" opacity=".5"></path>
  </svg><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>统一任务计划结构</strong></p><div class="d-caption">list[Task]</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">Plan Validator</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-center" style="background:#0d948810;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>同一个 Executor</strong></p><div class="d-caption">不因模型更换而改变安全控制</div></div></div>
```

真实模型规划器的伪代码如下：

```python
class LLMPlanner:

    def __init__(self, model_client):
        self.model_client = model_client

    def plan(self, goal):
        prompt = build_planning_prompt(
            goal=goal,
            allowed_tools=TOOLS
        )

        raw_plan = self.model_client.generate(prompt)

        tasks = parse_and_validate_json(raw_plan)

        validate_plan(tasks)

        return tasks
```

这段是接口设计伪代码，不能直接运行。

真实模型接入需要 API Key、模型 SDK、结构化输出约束和参数校验。本课没有引入未经核验的供应商 API。

特别需要注意，即使模型返回了合法 JSON，也不意味着它生成的任务计划符合业务规则。

例如，它可能生成一个没有循环依赖的计划，却将错误类型的输出传给统计工具。

因此，生产环境还需要工具级输入输出 Schema、任务语义校验和业务权限检查。

## 十二、距离企业生产环境还有多远？

今天的项目是一个教学原型，而不是生产就绪的 Agent。

| 能力 | 当前项目状态 |
|---|---|
| 任务计划结构 | 已设计 |
| 工具白名单 | 已设计 |
| DAG 循环依赖校验 | 已设计 |
| 任务依赖调度 | 串行实现 |
| 有限重试 | 基础实现 |
| 调用次数预算 | 基础实现 |
| SQLite 执行事件记录 | 基础实现 |
| 真实 LLM 动态规划 | 未实现 |
| 动态重新规划 | 未实现 |
| 进程崩溃后恢复 | 未实现 |
| 并发调度 | 未实现 |
| 强制中断阻塞工具 | 未实现 |
| 企业身份认证与租户隔离 | 未实现 |
| 写入操作幂等与人工审批 | 未实现 |
| 源码实际运行验证 | 待验证 |

当前工具全部是只读查询或纯计算，因此可以采用统一的临时故障重试策略。未来加入写入工具时，必须根据工具的副作用和幂等属性分别控制重试。

另外，当前计划校验只检查工具名称和依赖结构，工具内部仍然依赖固定的任务 ID。这意味着它不是任意任务计划都能执行的通用引擎。

这些限制都是后续课程需要逐步解决的问题。

## 十三、第三周知识体系总结

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#2563eb12;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Agent 核心原理</div><div class="d-caption">W3 · Day15—Day21</div></div><svg viewBox="0 0 320 30" width="100%">
    <path d="M160 0 V12 H53 V30 M160 12 V30 M160 12 H267 V30" stroke="currentColor" opacity=".5" fill="none"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **认知基础**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Agent 定义</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">工作流与Agent</span></div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **执行机制**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">控制循环</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">状态机</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">工具注册</span></div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **可靠性**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">失败重试</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">终止条件</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">任务分解</span></div>

        </div>
      </div></div></div>
```

经过第三周，你应该能够从软件架构的角度理解 Agent，而不只是把它看作一个能够聊天的大模型。

可以将一个基础 Agent 系统概括为：

$$
Agent = Model + Tools + State + Control
$$

这不是严格的数学定义，而是一种工程理解方式。

模型提供决策能力，工具提供行动能力，状态保存执行过程，控制层负责约束整个系统。

## 十四、每日作业与验收标准

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第21课项目验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/9</div></div><div class="d-box d-bar" style="background:#88888825;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行完整项目**
      <div class="d-caption">正常执行4个任务，报告包含6条工单、3种投诉类型和2条高风险工单。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证任务依赖**
      <div class="d-caption">构造循环依赖计划，执行前必须拒绝。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证工具白名单**
      <div class="d-caption">使用未注册工具名称，确保工具不会被执行。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证失败重试**
      <div class="d-caption">模拟第一次查询失败、第二次成功，工具总调用次数应为5。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证预算保护**
      <div class="d-caption">设置最大调用次数为2，任务停止且保留已有结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：检查 SQLite 记录**
      <div class="d-caption">能够按 run_id 查询任务状态和执行结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行单元测试**
      <div class="d-caption">8项基础测试全部通过并保留终端记录。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c8" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：扩展工单分析能力**
      <div class="d-caption">增加统计高风险工单占比的工具，并正确配置依赖。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c9" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：实现工具 Schema**
      <div class="d-caption">工具输入不合法时，在执行函数之前拒绝请求。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="- [ ] 运行完整项目：正常执行4个任务，报告包含6条工单、3种投诉类型和2条高风险工单。
- [ ] 验证任务依赖：构造循环依赖计划，执行前必须拒绝。
- [ ] 验证工具白名单：使用未注册工具名称，确保工具不会被执行。
- [ ] 验证失败重试：模拟第一次查询失败、第二次成功，工具总调用次数应为5。
- [ ] 验证预算保护：设置最大调用次数为2，任务停止且保留已有结果。
- [ ] 检查 SQLite 记录：能够按 run_id 查询任务状态和执行结果。
- [ ] 运行单元测试：8项基础测试全部通过并保留终端记录。
- [ ] 扩展工单分析能力：增加统计高风险工单占比的工具，并正确配置依赖。
- [ ] 实现工具 Schema：工具输入不合法时，在执行函数之前拒绝请求。"><span class="d-icon" style="font-size:0.9em;">⧉</span> 复制项目验收记录</button></div>
```

建议你将今天的项目保留下来。第四周不会重新开发一套完全不同的系统，而是可以在这个原型的基础上逐步增加 API 服务、模型适配器、工具执行层和可观测性。

## 十五、课后自测

提交自测

## 十六、参考资料

本课主要涉及稳定的基础算法、Agent 规划模式及 Python 标准库。没有引入依赖特定版本的模型 SDK。

| 资料 | 学习内容 |
|---|---|
| [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629) | 决策与行动相结合的 Agent 方法 |
| [Anthropic：Building Effective Agents](https://www.anthropic.com/research/building-effective-agents) | 工作流与 Agent 架构模式 |
| [Python 3.11 graphlib](https://docs.python.org/3.11/library/graphlib.html) | 拓扑排序与任务依赖 |
| [Python 3.11 sqlite3](https://docs.python.org/3.11/library/sqlite3.html) | SQLite 数据库访问 |
| [Python 3.11 unittest.mock](https://docs.python.org/3.11/library/unittest.mock.html) | Mock 与自动化测试 |

以上是延伸阅读入口，本次没有进行在线版本核验。

## 参考答案

| 题号 | 答案 | 核心知识点 |
|---|---|---|
| 1 | B | 计划校验与执行安全 |
| 2 | C | DAG 循环依赖 |
| 3 | B | 确定性计算 |
| 4 | C | 状态持久化与故障恢复 |
| 5 | D | 模型适配与执行层解耦 |

**课程进度：21/84，第三周课程推送完毕。下一课从 W4 Day1、第22课继续，不重复第三周课程。**
