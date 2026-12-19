---
lesson: 49
week: 7
day: 7
title: "周实战：构建研究与总结 Agent 工作流"
duration: "75分钟"
license: CC-BY-NC-SA-4.0
---
# 第 49 课：周实战：构建研究与总结 Agent 工作流
```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">第7周 · Day 7 · 综合项目实践</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计学习时间：75分钟</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><p class="d-p"><strong>49 / 84</strong></p></div>
```

课程推送进度 58.33%，不代表实际学习完成度。

今天是第7周的综合实战课。我们不再单独学习某个技术概念，而是将工作流编排、异步并发、状态持久化、多 Agent 协作和 MCP 工具接入等知识组合起来。

本次项目选择一个你比较熟悉的业务场景：**AI 开源项目研究与技术选型助手。** 未来可以将它扩展为开源项目调研、技术选型分析、企业竞品研究，甚至自动化内容选题系统。

## 一、学习目标

- 掌握如何将复杂研究任务拆解成可执行、可追踪的工作流。
- 理解并发执行、状态持久化、证据校验与人工审核之间的关系。
- 独立实现一个不依赖 Agent 框架、能够保存研究进度的最小研究助手。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>学习时间分配</strong></p><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">需求分析与架构设计</span><div style="flex:1;min-width:4px"></div><div class="d-caption">15 分钟</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#0d9488;width:50%;height:6px;border-radius:999px;"></div></div><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">核心运行原理</span><div style="flex:1;min-width:4px"></div><div class="d-caption">20 分钟</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#0d9488;width:66.66666666666666%;height:6px;border-radius:999px;"></div></div><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">Python 工程实践</span><div style="flex:1;min-width:4px"></div><div class="d-caption">30 分钟</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#0d9488;width:100%;height:6px;border-radius:999px;"></div></div><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">测试与课后练习</span><div style="flex:1;min-width:4px"></div><div class="d-caption">10 分钟</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#0d9488;width:33.33333333333333%;height:6px;border-radius:999px;"></div></div></div>
```

## 二、为什么研究任务不能只调用一次 LLM？

假设你向大模型提出以下需求：

> 帮我研究两个开源 Agent 框架，分析它们的技术架构、维护情况、许可证、企业适用场景以及优缺点，并给出选型建议。

最简单的实现，是将整段需求直接发送给大模型，然后等待回答。

这种实现方式存在几个工程问题。

| 问题 | 可能产生的后果 |
|---|---|
| 信息来源不明确 | 模型可能编造项目功能 |
| 数据不够及时 | Star、版本、维护状态可能过时 |
| 任务没有拆解 | 部分研究维度被遗漏 |
| 没有中间状态 | 执行失败后只能重新开始 |
| 缺少证据校验 | 无法判断结论是否可靠 |
| 没有人工审核 | 错误报告可能直接发布 |

对于普通聊天，这些问题有时可以接受。但对于企业技术选型、采购决策、行业研究，错误结论可能直接影响业务。

因此，我们需要将一次模型问答升级为一个有明确执行过程的研究工作流。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 270" width="100%">
    <text x="80" y="18" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">普通 LLM 问答</text>
    <text x="255" y="18" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">研究工作流</text>

      <rect x="10" y="34" width="140" height="38" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="80" y="57" font-size="12" text-anchor="middle" fill="currentColor">用户问题</text>
      <path d="M80 72 v37 l-4 -6 m4 6 l4 -6" stroke="#64748b" fill="none"></path>

      <rect x="10" y="109" width="140" height="38" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="80" y="132" font-size="12" text-anchor="middle" fill="currentColor">LLM</text>
      <path d="M80 147 v37 l-4 -6 m4 6 l4 -6" stroke="#64748b" fill="none"></path>

      <rect x="10" y="184" width="140" height="38" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="80" y="207" font-size="12" text-anchor="middle" fill="currentColor">直接生成答案</text>

      <rect x="185" y="34" width="140" height="30" rx="5" stroke="#0d9488" fill="#0d9488" fill-opacity=".09"></rect>
      <text x="255" y="53" font-size="11" text-anchor="middle" fill="currentColor">任务规划</text>
      <path d="M255 64 v14 l-3 -4 m3 4 l3 -4" stroke="#0d9488" fill="none"></path>

      <rect x="185" y="78" width="140" height="30" rx="5" stroke="#0d9488" fill="#0d9488" fill-opacity=".09"></rect>
      <text x="255" y="97" font-size="11" text-anchor="middle" fill="currentColor">并发收集资料</text>
      <path d="M255 108 v14 l-3 -4 m3 4 l3 -4" stroke="#0d9488" fill="none"></path>

      <rect x="185" y="122" width="140" height="30" rx="5" stroke="#0d9488" fill="#0d9488" fill-opacity=".09"></rect>
      <text x="255" y="141" font-size="11" text-anchor="middle" fill="currentColor">证据校验</text>
      <path d="M255 152 v14 l-3 -4 m3 4 l3 -4" stroke="#0d9488" fill="none"></path>

      <rect x="185" y="166" width="140" height="30" rx="5" stroke="#0d9488" fill="#0d9488" fill-opacity=".09"></rect>
      <text x="255" y="185" font-size="11" text-anchor="middle" fill="currentColor">报告生成</text>
      <path d="M255 196 v14 l-3 -4 m3 4 l3 -4" stroke="#0d9488" fill="none"></path>

      <rect x="185" y="210" width="140" height="30" rx="5" stroke="#0d9488" fill="#0d9488" fill-opacity=".09"></rect>
      <text x="255" y="229" font-size="11" text-anchor="middle" fill="currentColor">人工审核</text>

  </svg><div class="d-caption">图1：研究工作流增加了可检查的中间步骤，使研究过程更容易验证和恢复。</div></div>
```

## 三、项目需求与边界

我们要开发的系统暂时命名为 Research Agent。

用户输入研究对象，系统收集资料、检查证据、生成对比报告，并将报告提交人工审核。

### 3.1 系统应该做什么？

系统需要具备研究任务拆解、资料收集、并发执行、证据记录、状态保存、失败恢复和报告生成能力。

### 3.2 系统不应该做什么？

它不能凭空编造数据，不能将未经验证的推测当成事实，不能自动替企业做采购决策，也不能未经授权修改外部系统或发布报告。

本节课的最小实现采用本地模拟资料和确定性报告生成器，不调用真实模型。这样可以先验证工作流本身是否可靠，再逐步接入 LLM、GitHub API 和 MCP。

## 四、技术架构设计

```svg
<svg viewBox="0 0 350 490" width="100%">
    <rect x="95" y="5" width="160" height="35" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="175" y="27" font-size="12" text-anchor="middle" fill="currentColor">用户 / CLI / Web API</text>
    <path d="M175 40 V59" stroke="#64748b"></path>
    <rect x="45" y="59" width="260" height="50" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
    <text x="175" y="79" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Workflow Orchestrator</text>
    <text x="175" y="96" font-size="10" text-anchor="middle" fill="currentColor">工作流编排、任务调度、状态控制</text>
    <path d="M175 109 V130" stroke="#64748b"></path>
    <rect x="95" y="130" width="160" height="38" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".1"></rect>
    <text x="175" y="153" font-size="12" text-anchor="middle" fill="currentColor">Planner 任务规划</text>
    <path d="M175 168 V182 H60 V199 M175 182 V199 M175 182 H290 V199" stroke="#64748b" fill="none"></path>

      <rect x="5" y="199" width="110" height="52" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
      <text x="60" y="219" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">Research Worker</text>
      <text x="60" y="237" font-size="11" text-anchor="middle" fill="currentColor">技术架构</text>
      <path d="M60 251 V270 H175" stroke="#64748b" fill="none"></path>

      <rect x="120" y="199" width="110" height="52" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
      <text x="175" y="219" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">Research Worker</text>
      <text x="175" y="237" font-size="11" text-anchor="middle" fill="currentColor">维护情况</text>
      <path d="M175 251 V270 H175" stroke="#64748b" fill="none"></path>

      <rect x="235" y="199" width="110" height="52" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
      <text x="290" y="219" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">Research Worker</text>
      <text x="290" y="237" font-size="11" text-anchor="middle" fill="currentColor">许可证</text>
      <path d="M290 251 V270 H175" stroke="#64748b" fill="none"></path>

    <path d="M175 270 V289" stroke="#64748b"></path>

      <rect x="65" y="289" width="220" height="48" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".08"></rect>
      <text x="175" y="308" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Evidence Validator</text>
      <text x="175" y="325" font-size="10" text-anchor="middle" fill="currentColor">证据结构与完整性校验</text>
      <path d="M175 337 v17" stroke="#64748b"></path>

      <rect x="65" y="354" width="220" height="48" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".08"></rect>
      <text x="175" y="373" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Report Generator</text>
      <text x="175" y="390" font-size="10" text-anchor="middle" fill="currentColor">组织研究结论与来源</text>
      <path d="M175 402 v17" stroke="#64748b"></path>

      <rect x="65" y="419" width="220" height="48" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="175" y="438" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Human Review</text>
      <text x="175" y="455" font-size="10" text-anchor="middle" fill="currentColor">人工审核与最终确认</text>

    <rect x="5" y="120" width="65" height="58" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="37" y="143" font-size="11" text-anchor="middle" fill="currentColor">SQLite</text>
    <text x="37" y="160" font-size="10" text-anchor="middle" fill="currentColor">状态存储</text>
    <path d="M37 120 V84 H45" stroke="#d97706" stroke-dasharray="4 3" fill="none"></path>
    <text x="175" y="486" font-size="10" text-anchor="middle" fill="currentColor">教学架构：工具层后续可接入 MCP 或普通 API</text>
  </svg>
```

### 4.1 各模块的职责

| 模块 | 职责 |
|---|---|
| Orchestrator | 控制整个工作流的执行顺序 |
| Planner | 将研究目标拆分为子任务 |
| Research Worker | 调用数据源收集资料 |
| Tool Adapter | 屏蔽 API、MCP 等接入差异 |
| Evidence Validator | 检查证据是否符合要求 |
| Report Generator | 根据证据生成报告 |
| State Store | 保存执行状态与中间结果 |
| Human Review | 控制报告是否可以正式使用 |

这里有一个值得注意的设计：**并不是每一个模块都需要大模型。**

例如状态存储、权限检查、字段校验、任务调度，都可以使用普通代码完成，而且通常更加可靠。

## 五、工作流与 Agent 应该如何组合？

### 5.1 确定性逻辑交给工作流

对于顺序明确的步骤，例如先收集资料，再生成报告，最后人工审核，应该由工作流程序控制。

```python
tasks = plan(request)
evidence = await research(tasks)
validated = validate(evidence)
report = generate_report(validated)
await human_review(report)
```

这些步骤不需要让 LLM 自由决定。

否则，模型可能跳过证据校验，直接生成报告。

### 5.2 不确定性任务交给模型

例如判断研究主题应该拆成哪些维度、理解复杂技术文档、归纳不同来源的观点、发现资料之间的矛盾，这些任务可以引入 LLM。

| 任务 | 推荐执行方式 |
|---|---|
| 任务状态更新 | 普通代码 |
| API 参数校验 | 普通代码 |
| 资料语义理解 | LLM |
| 研究维度规划 | 规则或 LLM |
| 并发任务调度 | 普通代码 |
| 报告语言组织 | LLM |
| 发布权限判断 | 普通代码 |
| 最终业务决策 | 人工审核 |

**成熟的企业 Agent 系统通常不是完全自主的 Agent，而是确定性工程逻辑与模型智能能力的组合。**

## 六、为什么需要并发执行？

假设我们要研究一个开源项目的三个维度：技术架构、维护情况和许可证。

三个任务分别需要4秒、3秒和2秒，而且彼此之间没有依赖关系。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">串行与并发执行模拟器</div><div class="d-row" style=""><span class="d-label">技术架构研究</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>4 秒</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">4</span></div><input type="range" class="d-slider-input" min="1" max="10" step="0.09" value="4" style="--fill:33.33%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">维护情况研究</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3 秒</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">3</span></div><input type="range" class="d-slider-input" min="1" max="10" step="0.09" value="3" style="--fill:22.22%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">许可证研究</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>2 秒</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">2</span></div><input type="range" class="d-slider-input" min="1" max="10" step="0.09" value="2" style="--fill:11.11%" data-sid="c3" aria-label="滑块"/></div><hr class="d-divider"/><svg viewBox="0 0 340 205" width="100%">
    <text x="5" y="16" font-size="12" font-weight="bold" fill="currentColor">串行执行</text>

      <rect x="5" y="27" width="144.66666666666666" height="30" rx="4" fill="#3b82f6"></rect>
      <text x="78.33333333333333" y="46" font-size="10" text-anchor="middle" fill="white">架构</text>

      <rect x="151.66666666666666" y="27" width="108" height="30" rx="4" fill="#0d9488"></rect>
      <text x="206.66666666666669" y="46" font-size="10" text-anchor="middle" fill="white">维护</text>

      <rect x="261.6666666666667" y="27" width="71.33333333333333" height="30" rx="4" fill="#d97706"></rect>
      <text x="298.3333333333333" y="46" font-size="10" text-anchor="middle" fill="white">许可</text>

    <text x="5" y="84" font-size="12" font-weight="bold" fill="currentColor">并发执行</text>

      <rect x="5" y="96" width="146.66666666666666" height="24" rx="4" fill="#3b82f6"></rect>
      <text x="12" y="112" font-size="10" fill="white">架构</text>

      <rect x="5" y="126" width="110" height="24" rx="4" fill="#0d9488"></rect>
      <text x="12" y="142" font-size="10" fill="white">维护</text>

      <rect x="5" y="156" width="73.33333333333333" height="24" rx="4" fill="#d97706"></rect>
      <text x="12" y="172" font-size="10" fill="white">许可</text>

    <path d="M151.66666666666666 90 V184" stroke="#94a3b8" stroke-dasharray="4 3"></path>
    <text x="5" y="200" font-size="10" fill="currentColor">0 秒</text>
    <text x="335" y="200" font-size="10" text-anchor="end" fill="currentColor">9 秒</text>
  </svg><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">串行耗时</div>
      <div class="d-title" style="font-size:1.55em">9s</div>
    </div><div class="d-grid-item">
      <div class="d-caption">理想并发耗时</div>
      <div class="d-title" style="font-size:1.55em">4s</div>
    </div><div class="d-grid-item">
      <div class="d-caption">理论加速比</div>
      <div class="d-title" style="font-size:1.55em">2.25×</div>
    </div></div><div class="d-caption">假设任务相互独立，不考虑网络开销、限流和资源竞争。</div></div>
```

Python 中可以使用 `asyncio.gather()` 同时等待多个异步任务。

```python
results = await asyncio.gather(
    research_architecture(),
    research_maintenance(),
    research_license()
)
```

但是并发不是越高越好。

企业系统还需要考虑 API 限流、模型并发限制、数据库连接池、Token 消耗以及服务端负载。

因此，通常还需要通过 `asyncio.Semaphore` 限制同时执行的任务数量。

## 七、状态机与断点恢复

### 7.1 研究任务的生命周期

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 350 345" width="100%">

      <rect x="25" y="5" width="170" height="45" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="110" y="23" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">PENDING</text>
      <text x="110" y="39" font-size="10" text-anchor="middle" fill="currentColor">等待执行</text>
      <path d="M110 50 v22 l-4 -5 m4 5 l4 -5" stroke="#64748b" fill="none"></path>

      <rect x="25" y="72" width="170" height="45" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="110" y="90" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">RUNNING</text>
      <text x="110" y="106" font-size="10" text-anchor="middle" fill="currentColor">正在研究</text>
      <path d="M110 117 v22 l-4 -5 m4 5 l4 -5" stroke="#64748b" fill="none"></path>

      <rect x="25" y="139" width="170" height="45" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="110" y="157" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">VALIDATING</text>
      <text x="110" y="173" font-size="10" text-anchor="middle" fill="currentColor">证据校验</text>
      <path d="M110 184 v22 l-4 -5 m4 5 l4 -5" stroke="#64748b" fill="none"></path>

      <rect x="25" y="206" width="170" height="45" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
      <text x="110" y="224" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">REVIEW</text>
      <text x="110" y="240" font-size="10" text-anchor="middle" fill="currentColor">等待人工审核</text>
      <path d="M110 251 v22 l-4 -5 m4 5 l4 -5" stroke="#64748b" fill="none"></path>

      <rect x="25" y="273" width="170" height="45" rx="6" stroke="#16a34a" fill="#16a34a" fill-opacity=".08"></rect>
      <text x="110" y="291" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">COMPLETED</text>
      <text x="110" y="307" font-size="10" text-anchor="middle" fill="currentColor">审核通过</text>

    <rect x="235" y="106" width="105" height="45" rx="6" stroke="#dc2626" fill="#dc2626" fill-opacity=".08"></rect>
    <text x="287" y="124" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">FAILED</text>
    <text x="287" y="140" font-size="10" text-anchor="middle" fill="currentColor">执行失败</text>
    <path d="M195 94 H215 V128 H235 M195 161 H215 V128" stroke="#dc2626" fill="none"></path>
    <path d="M287 106 V70 H195" stroke="#64748b" stroke-dasharray="4 3" fill="none"></path>
    <text x="269" y="63" font-size="10" text-anchor="middle" fill="currentColor">恢复 / 重试</text>
    <rect x="235" y="206" width="105" height="45" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="287" y="225" font-size="12" text-anchor="middle" fill="currentColor">REJECTED</text>
    <text x="287" y="241" font-size="10" text-anchor="middle" fill="currentColor">审核拒绝</text>
    <path d="M195 228 H235" stroke="#d97706"></path>
  </svg><div class="d-caption">图3：研究工作流的目标状态机。最小实践只实现其中的部分状态与人工批准路径。</div></div>
```

如果一个研究任务包含10个子任务，前9个已经执行完成，第10个由于网络异常而失败，那么我们没有必要重新执行前9个任务。

正确的工程思路是保存已经完成的中间结果，只恢复未完成的部分。

### 7.2 SQLite 中应该保存什么？

至少需要两类记录。

**研究任务表 `jobs`**

| 字段 | 用途 |
|---|---|
| job_id | 研究任务唯一标识 |
| topic | 研究主题 |
| status | 当前执行状态 |
| report | 已生成的报告 |

**子任务表 `results`**

| 字段 | 用途 |
|---|---|
| job_id | 所属研究任务 |
| dimension | 研究维度 |
| evidence | 已收集的证据 |

通过 `job_id + dimension` 建立联合主键，可以防止同一个研究维度被重复写入。

生产环境还需要记录执行次数、错误详情、时间戳、数据源版本和任务租约等信息。

## 八、证据驱动的研究机制

这是研究类 Agent 与普通文本生成应用之间的重要区别。

假设模型给出结论：

> Project A 使用 Python 开发，采用 MIT 许可证，适合企业二次开发。

我们需要将这段结论拆分为多个可以验证的事实。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>研究结论</strong></p><p class="d-p">Project A 使用 Python 开发，采用 MIT 许可证。</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
        <strong>事实 A</strong>
        <span style="font-size:.86em;">主要开发语言为 Python</span>
        <hr class="d-divider"/>
        <div class="d-caption">证据来源</div>
        <span style="font-size:.86em;">仓库语言统计、源码</span>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
        <strong>事实 B</strong>
        <span style="font-size:.86em;">采用 MIT 许可证</span>
        <hr class="d-divider"/>
        <div class="d-caption">证据来源</div>
        <span style="font-size:.86em;">仓库 LICENSE 文件</span>
      </div>
    </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>证据记录</strong></p><div class="d-caption">事实内容、来源标识、获取时间、原始内容、验证状态。</div></div></div>
```

### 8.1 有引用不等于事实正确

如果一个模型生成了一个 URL，并在报告中引用它，这不代表该网页真的存在，也不代表网页内容支持模型的结论。

证据校验可以分成四个层次。

| 校验层次 | 检查内容 |
|---|---|
| 结构校验 | 必填字段是否完整 |
| 来源校验 | 来源是否真实、可访问 |
| 内容校验 | 原始内容是否支持结论 |
| 时效校验 | 数据是否仍然有效 |

今天的代码实现第一层，并通过预定义的模拟数据控制来源范围。

真实互联网来源验证和语义事实核查，需要后续接入真实检索工具与审核机制。

### 8.2 如何处理相互矛盾的资料？

例如某篇博客声称项目使用 MIT 许可证，而仓库最新 LICENSE 文件显示 Apache-2.0。

系统应该保留两条证据，标记冲突，优先检查官方原始文件及其版本，必要时提交人工确认。

不能简单让模型挑选一个看起来合理的答案。

## 九、企业案例：开源项目技术选型助手

假设企业技术部门需要评估两个 Agent 框架。

可以设计以下研究任务。

| 研究维度 | 数据来源 | 输出结果 |
|---|---|---|
| 技术架构 | 源码、官方文档 | 核心模块与依赖 |
| 社区活跃度 | GitHub API | Star、提交、Issue |
| 许可证 | LICENSE 文件 | 商业使用约束 |
| 安全风险 | 安全公告、依赖扫描 | 已知风险 |
| 部署成本 | 部署文档、实测 | 资源需求 |
| 企业适用性 | 功能验证、业务需求 | 适用与不适用场景 |

这个场景也可以扩展到开源项目内容选题。

例如，每个项目都保留原始 Star 数据、统计窗口、来源和研究结论，最终由人工决定是否值得介绍。

不过，技术选型助手不能代替许可证法律审查，也不能仅凭 Star 数量判断项目的技术质量。

## 十、代码实践：实现最小研究工作流

### 10.1 实验环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 数据库 | SQLite |
| 并发机制 | asyncio |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 模型 | 确定性 Mock |
| 研究数据 | 本地模拟数据 |

本节课不引入 LangGraph 或其他 Agent 框架，目的是理解框架背后的工作流运行机制。

### 10.2 完整源码

创建 `day49.py` 文件，写入以下代码。

```python
import argparse
import asyncio
import json
import sqlite3
import uuid
from datetime import datetime, timezone

DB = "research.db"

DIMENSIONS = (
    "architecture",
    "maintenance",
    "license",
)

# 教学模拟数据，不代表真实开源项目
MOCK_DATA = {
    "Project A": {
        "architecture": "Python modular architecture",
        "maintenance": "Active in mock dataset",
        "license": "MIT",
    },
    "Project B": {
        "architecture": "TypeScript modular architecture",
        "maintenance": "Inactive in mock dataset",
        "license": "Apache-2.0",
    },
}

def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    return db

def init_db(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS jobs (
            job_id TEXT PRIMARY KEY,
            topic TEXT NOT NULL,
            status TEXT NOT NULL,
            report TEXT
        );

        CREATE TABLE IF NOT EXISTS results (
            job_id TEXT NOT NULL,
            dimension TEXT NOT NULL,
            evidence TEXT NOT NULL,
            PRIMARY KEY (job_id, dimension)
        );
    """)
    db.commit()

def create_job(db, topic):
    job_id = uuid.uuid4().hex

    db.execute(
        "INSERT INTO jobs VALUES (?, ?, ?, NULL)",
        (job_id, topic, "PENDING"),
    )
    db.commit()
    return job_id

def set_status(db, job_id, status):
    db.execute(
        "UPDATE jobs SET status=? WHERE job_id=?",
        (status, job_id),
    )
    db.commit()

def load_job(db, job_id):
    row = db.execute(
        "SELECT * FROM jobs WHERE job_id=?",
        (job_id,),
    ).fetchone()

    if row is None:
        raise ValueError("Unknown job")

    return row

def plan(topic):
    if topic not in MOCK_DATA:
        raise ValueError("Unsupported mock project")

    return list(DIMENSIONS)

async def research(topic, dimension, semaphore):
    async with semaphore:
        await asyncio.sleep(0.2)

        return {
            "topic": topic,
            "dimension": dimension,
            "claim": MOCK_DATA[topic][dimension],
            "source": f"mock://{topic}/{dimension}",
            "retrieved_at": datetime.now(
                timezone.utc
            ).isoformat(),
        }

def validate(evidence, topic, dimension):
    required = {
        "topic", "dimension", "claim",
        "source", "retrieved_at",
    }

    if not required.issubset(evidence):
        raise ValueError("Missing evidence fields")

    if evidence["topic"] != topic:
        raise ValueError("Topic mismatch")

    if evidence["dimension"] != dimension:
        raise ValueError("Dimension mismatch")

    if not evidence["claim"]:
        raise ValueError("Empty claim")

    expected = f"mock://{topic}/{dimension}"

    if evidence["source"] != expected:
        raise ValueError("Invalid mock source")

    return evidence

def generate_report(topic, evidence_list):
    lines = [
        f"# Research report: {topic}",
        "",
        "MOCK DATA — NOT FOR BUSINESS DECISIONS",
        "",
    ]

    for item in evidence_list:
        lines.extend([
            f"## {item['dimension']}",
            item["claim"],
            f"Source: {item['source']}",
            f"Retrieved: {item['retrieved_at']}",
            "",
        ])

    return "\n".join(lines)

async def run_workflow(db, job_id):
    job = load_job(db, job_id)

    if job["status"] in {"REVIEW", "COMPLETED"}:
        print("No additional research required")
        return job["report"]

    topic = job["topic"]
    set_status(db, job_id, "RUNNING")

    semaphore = asyncio.Semaphore(2)

    async def worker(dimension):
        cached = db.execute(
            """SELECT evidence FROM results
               WHERE job_id=? AND dimension=?""",
            (job_id, dimension),
        ).fetchone()

        if cached:
            print(f"Reuse: {dimension}")
            return validate(
                json.loads(cached["evidence"]),
                topic,
                dimension,
            )

        print(f"Research: {dimension}")

        item = await asyncio.wait_for(
            research(topic, dimension, semaphore),
            timeout=5,
        )

        validate(item, topic, dimension)

        db.execute(
            """INSERT OR REPLACE INTO results
               VALUES (?, ?, ?)""",
            (job_id, dimension, json.dumps(item)),
        )
        db.commit()
        return item

    try:
        tasks = plan(topic)

        results = await asyncio.gather(
            *(worker(d) for d in tasks),
            return_exceptions=True,
        )

        failures = [
            r for r in results
            if isinstance(r, BaseException)
        ]

        if failures:
            raise RuntimeError(
                f"Research failed: {failures[0]}"
            )

        set_status(db, job_id, "VALIDATING")

        evidence = [
            validate(item, topic, dimension)
            for item, dimension in zip(results, tasks)
        ]

        report = generate_report(topic, evidence)

        db.execute(
            """UPDATE jobs
               SET report=?, status='REVIEW'
               WHERE job_id=?""",
            (report, job_id),
        )
        db.commit()

        return report

    except Exception:
        set_status(db, job_id, "FAILED")
        raise

def approve(db, job_id):
    cursor = db.execute(
        """UPDATE jobs SET status='COMPLETED'
           WHERE job_id=? AND status='REVIEW'""",
        (job_id,),
    )

    if cursor.rowcount != 1:
        db.rollback()
        raise ValueError("Job is not ready for review")

    db.commit()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "action",
        choices=["new", "resume", "approve", "status"],
    )
    parser.add_argument("value")
    args = parser.parse_args()

    db = connect()

    try:
        init_db(db)

        if args.action == "new":
            plan(args.value)
            job_id = create_job(db, args.value)
            print("Job ID:", job_id)
            print(asyncio.run(run_workflow(db, job_id)))

        elif args.action == "resume":
            print(asyncio.run(
                run_workflow(db, args.value)
            ))

        elif args.action == "approve":
            approve(db, args.value)
            print("Approved")

        else:
            print(dict(load_job(db, args.value)))

    finally:
        db.close()

if __name__ == "__main__":
    main()
```

## 十一、关键源码解析

### 11.1 使用接口隔离数据源

```text
async def research(topic, dimension, semaphore):
    ...
```

目前这个函数读取模拟数据。

未来可以替换成 GitHub API、企业知识库、MCP Client 或其他数据源，而不必重写整个工作流。

这就是依赖隔离的价值。

### 11.2 并发控制

```python
semaphore = asyncio.Semaphore(2)
```

即使一次创建三个研究任务，同时进入资料收集临界区的任务也不会超过两个。

生产环境可以根据不同数据源设置不同的并发限制。

### 11.3 子任务级持久化

```python
db.execute(
    """INSERT OR REPLACE INTO results
       VALUES (?, ?, ?)""",
    (job_id, dimension, json.dumps(item)),
)
db.commit()
```

每个研究任务完成后立即保存结果，而不是等待所有任务完成后统一保存。

这样，即使后续任务失败，已经成功收集的资料仍然存在。

### 11.4 为什么使用 `return_exceptions=True`？

```python
results = await asyncio.gather(
    *(worker(d) for d in tasks),
    return_exceptions=True,
)
```

这样可以等待各个子任务分别完成，并收集它们的成功结果或异常。

如果其中一个任务失败，其他已经成功的任务仍然可以保存结果。

不过，实际项目需要进一步区分可重试错误、永久性错误和任务取消。

### 11.5 人工审核必须由程序控制

```sql
UPDATE jobs SET status='COMPLETED'
WHERE job_id=? AND status='REVIEW'
```

只有已经进入审核状态的任务才能被批准。

不能因为模型在报告中生成了“审核通过”四个字，就自动将数据库中的任务状态修改为完成。

本实验的 CLI 批准操作只模拟审核流程，没有实现真实用户身份认证。

## 十二、运行与测试

### 12.1 创建研究任务

```bash
python3 day49.py new "Project A"
```

预期输出类似：

```text
Job ID: <实际生成的任务ID>

Research: architecture
Research: maintenance
Research: license

# Research report: Project A

MOCK DATA — NOT FOR BUSINESS DECISIONS

## architecture
Python modular architecture

## maintenance
Active in mock dataset

## license
MIT
```

实际报告还会包含来源标识和获取时间。

### 12.2 查询任务状态

```bash
python3 day49.py status JOB_ID
```

将 `JOB_ID` 替换为实际任务 ID。

预期状态为 `REVIEW`，表示报告已经生成，但还没有经过人工批准。

### 12.3 批准报告

```bash
python3 day49.py approve JOB_ID
```

再次查询状态，预期变为 `COMPLETED`。

### 12.4 测试断点恢复

为了模拟研究失败，可以临时在 `research()` 函数中加入：

```python
if dimension == "license":
    raise RuntimeError("Simulated network error")
```

重新创建研究任务，预期许可证研究失败，但其他成功的子任务仍然保存在 SQLite 中。

删除上述故障模拟代码，然后执行：

```bash
python3 day49.py resume JOB_ID
```

预期观察到：

```text
Reuse: architecture
Reuse: maintenance
Research: license
```

这样就实现了最小的子任务级恢复机制。

## 十三、交互实验：模拟研究工作流

工作流故障恢复模拟器
选择首次运行时的故障

- 正常运行

- 技术架构查询失败

- 维护情况查询失败

- 许可证查询失败

---

---

工作流状态

****

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">累计模拟工具调用</div>
      <div class="d-title" style="font-size:1.28em"> 次</div>
    </div><div class="d-grid-item">
      <div class="d-caption">已保存研究结果</div>
      <div class="d-title" style="font-size:1.28em"> / 3</div>
    </div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><p class="d-p"><strong>研究任务已完成</strong></p></div>
```

重置实验
教学模拟，不连接实际数据库或模型服务。恢复操作只重新执行失败的研究任务。

## 十四、如何扩展成真正的企业 Research Agent？

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:#0d9488;width:30px;height:30px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span style="color:#ffffff;font-weight:600;">1</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>阶段一：最小工作流</strong></p><div class="d-caption">Mock 数据、SQLite、异步任务、人工审核</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:#3b82f6;width:30px;height:30px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span style="color:#ffffff;font-weight:600;">2</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>阶段二：真实工具接入</strong></p><div class="d-caption">GitHub API、网页检索、MCP Client</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:#8b5cf6;width:30px;height:30px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span style="color:#ffffff;font-weight:600;">3</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>阶段三：引入模型能力</strong></p><div class="d-caption">动态规划、资料理解、报告生成</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:#d97706;width:30px;height:30px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span style="color:#ffffff;font-weight:600;">4</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>阶段四：研究质量保障</strong></p><div class="d-caption">来源验证、事实核查、冲突检测、评测</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:#64748b;width:30px;height:30px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span style="color:#ffffff;font-weight:600;">5</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>阶段五：企业服务化</strong></p><div class="d-caption">FastAPI、任务队列、RBAC、审计、监控</div></div></div></div>
```

不要一开始就搭建多个 Agent、引入多个框架和几十个工具。

先验证最小工作流能够正确执行、保存状态、处理异常，然后再增加智能能力。

当前示例的 Worker 是普通异步函数，并不是真正具有自主决策能力的独立 Agent。后续可以按需要将其中的研究模块升级为 Agent，而不是为了多 Agent 架构而使用多 Agent。

## 十五、生产环境还缺少哪些能力？

| 能力 | 当前教学实现 | 生产环境要求 |
|---|---|---|
| 任务调度 | asyncio | 持久化队列、任务租约 |
| 状态存储 | SQLite | 事务、并发控制 |
| 数据来源 | Mock | 真实 API、MCP |
| 证据校验 | 字段检查 | 来源与语义验证 |
| 报告生成 | 固定模板 | 可替换模型、事实约束 |
| 故障恢复 | 手动 resume | 自动重试、退避策略 |
| 人工审核 | CLI | 身份认证、审批记录 |
| 可观测性 | print | Trace、结构化日志 |
| 成本控制 | 未实现 | Token、调用次数、预算 |
| 数据安全 | 本地模拟数据 | 租户隔离、最小权限 |

特别需要注意，当前示例没有防止两个进程同时恢复同一个任务。生产环境应使用任务锁、租约或数据库原子状态转换来解决这个问题。

## 十六、第7周知识复盘

```svg
<svg viewBox="0 0 350 370" width="100%">
    <rect x="80" y="5" width="190" height="38" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".1"></rect>
    <text x="175" y="28" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Agent 工作流工程</text>
    <path d="M175 43 V58 H85 V70 M175 58 H265 V70" stroke="#64748b" fill="none"></path>

      <rect x="5" y="70" width="165" height="96" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".05"></rect>
      <text x="87.5" y="90" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">执行控制</text>

        <rect x="13" y="100" width="149" height="24" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="116" font-size="10" text-anchor="middle" fill="currentColor">Day43 工作流编排</text>

        <rect x="13" y="129" width="149" height="24" rx="4" fill="#3b82f6" fill-opacity=".09"></rect>
        <text x="87.5" y="145" font-size="10" text-anchor="middle" fill="currentColor">Day44 并发与异步</text>

      <rect x="180" y="70" width="165" height="96" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".05"></rect>
      <text x="262.5" y="90" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">工程基础</text>

        <rect x="188" y="100" width="149" height="24" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="262.5" y="116" font-size="10" text-anchor="middle" fill="currentColor">Day45 框架与无框架</text>

        <rect x="188" y="129" width="149" height="24" rx="4" fill="#8b5cf6" fill-opacity=".09"></rect>
        <text x="262.5" y="145" font-size="10" text-anchor="middle" fill="currentColor">Day46 状态持久化</text>

      <rect x="5" y="185" width="165" height="96" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".05"></rect>
      <text x="87.5" y="205" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">能力扩展</text>

        <rect x="13" y="215" width="149" height="24" rx="4" fill="#0d9488" fill-opacity=".09"></rect>
        <text x="87.5" y="231" font-size="10" text-anchor="middle" fill="currentColor">Day47 多 Agent 协作</text>

        <rect x="13" y="244" width="149" height="24" rx="4" fill="#0d9488" fill-opacity=".09"></rect>
        <text x="87.5" y="260" font-size="10" text-anchor="middle" fill="currentColor">Day48 MCP 协议</text>

      <rect x="180" y="185" width="165" height="96" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".05"></rect>
      <text x="262.5" y="205" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">综合应用</text>

        <rect x="188" y="215" width="149" height="24" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="231" font-size="10" text-anchor="middle" fill="currentColor">Day49 研究工作流</text>

        <rect x="188" y="244" width="149" height="24" rx="4" fill="#d97706" fill-opacity=".09"></rect>
        <text x="262.5" y="260" font-size="10" text-anchor="middle" fill="currentColor">证据、恢复、人工审核</text>

    <path d="M85 281 V300 H175 M265 281 V300 H175 V315" stroke="#64748b" fill="none"></path>
    <rect x="40" y="315" width="270" height="45" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".1"></rect>
    <text x="175" y="334" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">可控制、可恢复的 Agent 系统</text>
    <text x="175" y="350" font-size="10" text-anchor="middle" fill="currentColor">下一阶段：企业业务系统集成</text>
  </svg>
```

经过前7周的学习，你应该逐步建立起这样的工程认知：

大模型是 Agent 的智能能力来源，但一个可靠的 Agent 系统还需要控制循环、工具执行、状态管理、任务调度、安全控制和质量保障。

这些传统软件工程能力并没有因为 AI 的出现而失去价值，反而变得更加重要。

## 十七、课后作业

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">第49课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/6</div></div>
```

提交作业自查记录

## 十八、课后自测

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">第7周综合知识测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5 已答</div></div>
```

提交并查看答案

## 十九、参考资料

本节课采用 Python 标准库及稳定的 SQLite 基础机制，没有依赖版本变化频繁的第三方 Agent SDK。

| 参考资料 | 阅读重点 |
|---|---|
| [Python asyncio 官方文档](https://docs.python.org/3.11/library/asyncio.html) | 异步执行机制 |
| [Python Coroutines and Tasks](https://docs.python.org/3.11/library/asyncio-task.html) | gather、wait_for |
| [Python sqlite3 官方文档](https://docs.python.org/3.11/library/sqlite3.html) | 数据持久化与事务 |
| [SQLite UPSERT](https://www.sqlite.org/lang_upsert.html) | 数据冲突处理 |
| [MCP 官方规范](https://modelcontextprotocol.io/specification/2025-11-25) | 后续工具接入 |

上述资料作为延伸阅读来源，本次未逐页进行实时网络核验。代码也未完成实际运行测试，因此运行结果均标注为预期结果，而非实测结果。
