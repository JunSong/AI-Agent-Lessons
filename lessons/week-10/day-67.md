---
lesson: 67
week: 10
day: 4
title: "可观测性：如何看清 Agent 的内部运行过程？"
license: CC-BY-NC-SA-4.0
---
# 第 67 课：可观测性：如何看清 Agent 的内部运行过程？
上一课，我们学习了如何通过回归评测判断 Agent 的新版本是否出现能力退化。

但是，当评测发现某个任务失败时，我们又该如何定位问题？究竟是大模型理解错误、知识库检索失败、工具调用异常，还是 Agent 控制逻辑存在缺陷？

这就是今天要学习的可观测性（Observability）。

**课程资料：本课源码（见上文代码块） · 本课源码（见上文代码块）**

## 一、学习目标

| 学习目标 | 时间 |
|---|---|
| 理解 Logs、Metrics、Traces 的区别与联系 | 20分钟 |
| 掌握 Trace ID、Span ID 和故障定位方法 | 20分钟 |
| 使用 Python 实现一个最小追踪系统 | 20分钟 |

## 二、为什么 Agent 需要可观测性？

假设我们开发了一个企业 IT 工单助手，员工向它提出请求：

> 帮我查询一下之前提交的 VPN 故障工单。

Agent 返回：

> 暂未查询到相关工单，请稍后重试。

从用户的角度来看，只知道任务没有完成。

但从开发者的角度来看，失败可能发生在多个环节。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 365" width="100%">

      <rect x="35" y="5" width="270" height="46" rx="6" fill="#64748b" fill-opacity=".07" stroke="#64748b"></rect>
      <text x="170" y="23" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">用户请求</text>
      <text x="170" y="39" text-anchor="middle" font-size="10" fill="currentColor">查询 VPN 工单</text>
      <path d="M170 51 V63 l-4 -4 m4 4 l4 -4" stroke="#94a3b8" fill="none"></path>

      <rect x="35" y="65" width="270" height="46" rx="6" fill="#2563eb" fill-opacity=".07" stroke="#2563eb"></rect>
      <text x="170" y="83" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">LLM 理解与规划</text>
      <text x="170" y="99" text-anchor="middle" font-size="10" fill="currentColor">可能错误理解用户意图</text>
      <path d="M170 111 V123 l-4 -4 m4 4 l4 -4" stroke="#94a3b8" fill="none"></path>

      <rect x="35" y="125" width="270" height="46" rx="6" fill="#2563eb" fill-opacity=".07" stroke="#2563eb"></rect>
      <text x="170" y="143" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">工具选择与参数生成</text>
      <text x="170" y="159" text-anchor="middle" font-size="10" fill="currentColor">可能选择错误的工具</text>
      <path d="M170 171 V183 l-4 -4 m4 4 l4 -4" stroke="#94a3b8" fill="none"></path>

      <rect x="35" y="185" width="270" height="46" rx="6" fill="#d97706" fill-opacity=".07" stroke="#d97706"></rect>
      <text x="170" y="203" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">权限校验</text>
      <text x="170" y="219" text-anchor="middle" font-size="10" fill="currentColor">可能缺少访问权限</text>
      <path d="M170 231 V243 l-4 -4 m4 4 l4 -4" stroke="#94a3b8" fill="none"></path>

      <rect x="35" y="245" width="270" height="46" rx="6" fill="#dc2626" fill-opacity=".07" stroke="#dc2626"></rect>
      <text x="170" y="263" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">数据库查询</text>
      <text x="170" y="279" text-anchor="middle" font-size="10" fill="currentColor">可能超时或连接失败</text>
      <path d="M170 291 V303 l-4 -4 m4 4 l4 -4" stroke="#94a3b8" fill="none"></path>

      <rect x="35" y="305" width="270" height="46" rx="6" fill="#2563eb" fill-opacity=".07" stroke="#2563eb"></rect>
      <text x="170" y="323" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">LLM 生成最终回答</text>
      <text x="170" y="339" text-anchor="middle" font-size="10" fill="currentColor">可能错误解释查询结果</text>

  </svg><div class="d-caption">一次简单的 Agent 请求，可能涉及多个独立的故障点。</div></div>
```

如果系统只记录用户输入和最终输出，我们就很难判断问题发生在哪里。

**可观测性的核心价值，是让开发者能够根据系统产生的外部信号，推断系统内部发生了什么。**

### 2.1 监控与可观测性的区别

| 对比维度 | Monitoring 监控 | Observability 可观测性 |
|---|---|---|
| 主要目的 | 发现异常 | 理解异常及其原因 |
| 典型问题 | 系统是否出问题了？ | 系统为什么出问题？ |
| 常见方式 | 阈值、仪表盘、告警 | 日志关联、调用链分析 |
| 问题范围 | 通常针对已知问题 | 帮助调查未知问题 |

两者不是替代关系，而是相互补充。

例如，监控告诉你 Agent 的任务成功率从95%下降到了70%；可观测性帮助你发现，下降是因为知识库服务升级后出现大量检索超时。

## 三、可观测性的三类核心信号

```svg
<svg viewBox="0 0 330 205" width="100%">
    <rect x="95" y="5" width="140" height="40" rx="7" fill="#64748b" fill-opacity=".1" stroke="#64748b"></rect>
    <text x="165" y="30" text-anchor="middle" font-size="14" font-weight="600" fill="currentColor">Agent 系统</text>
    <path d="M165 45 V65 H55 V85 M165 65 V85 M165 65 H275 V85" stroke="#94a3b8" fill="none"></path>

      <rect x="5" y="85" width="100" height="105" rx="7" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="55" y="107" font-size="13" font-weight="600" text-anchor="middle" fill="#2563eb">Logs</text>
      <text x="55" y="124" font-size="11" text-anchor="middle" fill="currentColor">日志</text>

        <rect x="20" y="139" width="70" height="4" rx="2" fill="#2563eb" opacity=".5"></rect><rect x="20" y="149" width="52" height="4" rx="2" fill="#2563eb" opacity=".5"></rect><rect x="20" y="159" width="70" height="4" rx="2" fill="#2563eb" opacity=".5"></rect><rect x="20" y="169" width="52" height="4" rx="2" fill="#2563eb" opacity=".5"></rect>

        <path d="M17 174 l15 -20 14 8 14 -25 13 16 19 -20" stroke="#2563eb" stroke-width="2" fill="none"></path>

      <rect x="115" y="85" width="100" height="105" rx="7" stroke="#0d9488" fill="#0d9488" fill-opacity=".07"></rect>
      <text x="165" y="107" font-size="13" font-weight="600" text-anchor="middle" fill="#0d9488">Metrics</text>
      <text x="165" y="124" font-size="11" text-anchor="middle" fill="currentColor">指标</text>

        <rect x="125" y="137" width="80" height="7" rx="2" fill="#0d9488"></rect>
        <rect x="133" y="149" width="30" height="7" rx="2" fill="#0d9488" opacity=".65"></rect>
        <rect x="158" y="161" width="40" height="7" rx="2" fill="#0d9488" opacity=".65"></rect>
        <rect x="170" y="173" width="22" height="7" rx="2" fill="#0d9488" opacity=".4"></rect>

      <rect x="225" y="85" width="100" height="105" rx="7" stroke="#9333ea" fill="#9333ea" fill-opacity=".07"></rect>
      <text x="275" y="107" font-size="13" font-weight="600" text-anchor="middle" fill="#9333ea">Traces</text>
      <text x="275" y="124" font-size="11" text-anchor="middle" fill="currentColor">追踪</text>

        <rect x="235" y="137" width="80" height="7" rx="2" fill="#9333ea"></rect>
        <rect x="243" y="149" width="30" height="7" rx="2" fill="#9333ea" opacity=".65"></rect>
        <rect x="268" y="161" width="40" height="7" rx="2" fill="#9333ea" opacity=".65"></rect>
        <rect x="280" y="173" width="22" height="7" rx="2" fill="#9333ea" opacity=".4"></rect>

  </svg>
```

```widget
<div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item"><span style="font-size:.86em;">发生了什么？</span></div><div class="d-grid-item"><span style="font-size:.86em;">整体表现如何？</span></div><div class="d-grid-item"><span style="font-size:.86em;">请求经历了什么？</span></div></div>
```

### 3.1 Logs：日志

日志用于记录系统中发生的离散事件。

传统日志可能是这样的：

```text
ERROR Database query timeout
```

但是，在企业 Agent 系统中，这条日志提供的信息明显不够。

更好的方式是结构化日志（Structured Logging）。

```json
{
  "level": "ERROR",
  "event": "tool_execution_failed",
  "trace_id": "trace_001",
  "tool": "query_ticket",
  "error_type": "TimeoutError",
  "duration_ms": 3000
}
```

结构化日志可以被程序解析、过滤、检索和聚合。

对于 Agent 开发，日志通常应该覆盖任务开始与结束、工具选择、权限校验、执行异常、重试和业务结果。

但不能为了方便排查问题，就默认记录完整 Prompt、API Key、客户隐私数据或数据库连接凭证。

### 3.2 Metrics：指标

指标是对系统运行状态的数值化描述。

例如：

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-card" style="">
      <div class="d-caption">任务成功率</div>
      <div class="d-title" style="font-size:1.55em">94.2%</div>
      <div class="d-caption">业务质量指标</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-card" style="">
      <div class="d-caption">P95 响应延迟</div>
      <div class="d-title" style="font-size:1.55em">3.8 s</div>
      <div class="d-caption">性能指标</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-card" style="">
      <div class="d-caption">工具调用失败率</div>
      <div class="d-title" style="font-size:1.55em">2.1%</div>
      <div class="d-caption">可靠性指标</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-card" style="">
      <div class="d-caption">平均任务 Token 消耗</div>
      <div class="d-title" style="font-size:1.55em">2,450</div>
      <div class="d-caption">资源消耗指标</div>
    </div>
  </div></div>
```

以上为教学模拟数据，并非实际生产系统统计。

指标通常可以分为以下类型：

| 类型 | 含义 | Agent 应用 |
|---|---|---|
| Counter | 累计计数 | 请求数、工具调用次数 |
| Gauge | 可升可降的当前值 | 正在运行的任务数 |
| Histogram | 数值分布 | 请求延迟、Token 消耗分布 |

需要注意的是，Counter 本身通常累计增长，而错误率、请求速率等指标可以通过一段时间内的计数变化计算得到。

### 3.3 Traces：分布式追踪

Trace 用于记录一次请求在系统内部的执行过程及各操作之间的关系。

这是今天最重要的知识点。

假设一次 Agent 请求耗时2000毫秒。

仅仅知道总耗时，并不能告诉我们应该优化哪个模块。

Agent 请求调用链
模拟 Trace · 总耗时 2,000 ms

```svg
<svg viewBox="0 0 350 250" width="100%">

      <line x1="125" x2="125" y1="22" y2="226" stroke="currentColor" stroke-opacity=".1"></line>
      <text x="125" y="13" font-size="9" text-anchor="middle" fill="currentColor">0</text>

      <line x1="177" x2="177" y1="22" y2="226" stroke="currentColor" stroke-opacity=".1"></line>
      <text x="177" y="13" font-size="9" text-anchor="middle" fill="currentColor">500</text>

      <line x1="229" x2="229" y1="22" y2="226" stroke="currentColor" stroke-opacity=".1"></line>
      <text x="229" y="13" font-size="9" text-anchor="middle" fill="currentColor">1000</text>

      <line x1="281" x2="281" y1="22" y2="226" stroke="currentColor" stroke-opacity=".1"></line>
      <text x="281" y="13" font-size="9" text-anchor="middle" fill="currentColor">1500</text>

      <line x1="333" x2="333" y1="22" y2="226" stroke="currentColor" stroke-opacity=".1"></line>
      <text x="333" y="13" font-size="9" text-anchor="middle" fill="currentColor">2000</text>

      <text x="4" y="45" font-size="10" fill="currentColor">Agent 请求</text>
      <rect x="125" y="31" width="208" height="18" rx="3" fill="#64748b" opacity=".85"></rect>

      <text x="14" y="77" font-size="10" fill="currentColor">模型规划</text>
      <rect x="125" y="63" width="52" height="18" rx="3" fill="#2563eb" opacity=".85"></rect>

      <text x="14" y="109" font-size="10" fill="currentColor">权限校验</text>
      <rect x="177" y="95" width="5.2" height="18" rx="3" fill="#0d9488" opacity=".85"></rect>

      <text x="14" y="141" font-size="10" fill="currentColor">工具调用</text>
      <rect x="182.2" y="127" width="104" height="18" rx="3" fill="#d97706" opacity=".85"></rect>

      <text x="24" y="173" font-size="10" fill="currentColor">数据库查询</text>
      <rect x="187.4" y="159" width="93.6" height="18" rx="3" fill="#dc2626" opacity=".85"></rect>

      <text x="14" y="205" font-size="10" fill="currentColor">生成回答</text>
      <rect x="286.2" y="191" width="46.8" height="18" rx="3" fill="#2563eb" opacity=".85"></rect>

    <text x="333" y="244" text-anchor="end" font-size="9" fill="currentColor">ms</text>
  </svg>
```

通过瀑布图可以发现，数据库查询是本次请求中耗时较长的操作。

这种图称为 Trace Waterfall，即调用链瀑布图。

它不仅告诉我们每个操作耗时多久，还可以展示执行顺序、嵌套关系和并行关系。

## 四、理解 Trace 与 Span

### 4.1 什么是 Trace？

Trace 表示一次完整的追踪过程。

例如，从用户发起 Agent 请求，到 Agent 返回最终结果，可以构成一个 Trace。

Trace ID 是这次追踪的唯一标识。

### 4.2 什么是 Span？

Span 表示追踪过程中的一个具体操作。

例如调用大模型、检索知识库、执行 SQL、调用工具或生成最终回答，都可以分别创建 Span。

一个 Trace 通常包含多个 Span。

```svg
<svg viewBox="0 0 340 285" width="100%">
    <rect x="5" y="5" width="330" height="275" rx="9" stroke="#94a3b8" stroke-dasharray="5 4" fill="none"></rect>
    <text x="18" y="25" font-size="11" fill="currentColor">Trace ID: abc123</text>
    <rect x="85" y="40" width="170" height="48" rx="6" fill="#2563eb" fill-opacity=".09" stroke="#2563eb"></rect>
    <text x="170" y="59" text-anchor="middle" font-size="12" font-weight="600" fill="currentColor">Agent 请求</text>
    <text x="170" y="76" text-anchor="middle" font-size="10" fill="currentColor">Span ID: S1</text>
    <path d="M170 88 V110 H60 V130 M170 110 V130 M170 110 H280 V130" stroke="#94a3b8" fill="none"></path>

      <rect x="12" y="130" width="96" height="65" rx="6" fill="#0d9488" fill-opacity=".07" stroke="#0d9488"></rect>
      <text x="60" y="148" text-anchor="middle" font-size="11" fill="currentColor">模型规划</text>
      <text x="60" y="165" text-anchor="middle" font-size="10" fill="currentColor">ID: S2</text>
      <text x="60" y="181" text-anchor="middle" font-size="9" fill="currentColor">Parent: S1</text>

      <rect x="122" y="130" width="96" height="65" rx="6" fill="#0d9488" fill-opacity=".07" stroke="#0d9488"></rect>
      <text x="170" y="148" text-anchor="middle" font-size="11" fill="currentColor">权限校验</text>
      <text x="170" y="165" text-anchor="middle" font-size="10" fill="currentColor">ID: S3</text>
      <text x="170" y="181" text-anchor="middle" font-size="9" fill="currentColor">Parent: S1</text>

      <rect x="232" y="130" width="96" height="65" rx="6" fill="#0d9488" fill-opacity=".07" stroke="#0d9488"></rect>
      <text x="280" y="148" text-anchor="middle" font-size="11" fill="currentColor">工具调用</text>
      <text x="280" y="165" text-anchor="middle" font-size="10" fill="currentColor">ID: S4</text>
      <text x="280" y="181" text-anchor="middle" font-size="9" fill="currentColor">Parent: S1</text>

    <path d="M280 195 V215" stroke="#94a3b8"></path>
    <rect x="232" y="215" width="96" height="54" rx="6" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
    <text x="280" y="231" font-size="11" text-anchor="middle" fill="currentColor">数据库查询</text>
    <text x="280" y="246" font-size="10" text-anchor="middle" fill="currentColor">ID: S5</text>
    <text x="280" y="260" font-size="9" text-anchor="middle" fill="currentColor">Parent: S4</text>
  </svg>
```

| 字段 | 作用 |
|---|---|
| trace_id | 标识整次追踪 |
| span_id | 标识当前操作 |
| parent_span_id | 标识父操作 |
| name | 操作名称 |
| start_time | 开始时间 |
| end_time | 结束时间 |
| status | 操作状态 |
| attributes | 操作相关属性 |

通过这些字段，即使日志分散在不同服务中，也可以重建完整的调用链。

### 4.3 Trace ID 如何跨服务传递？

假设 Agent 系统采用微服务架构。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Agent Gateway</strong></p><div class="d-caption">创建或接收追踪上下文</div><span style="color:var(--d-t2);font-size:.86em;">Trace: abc123 · Span: S1</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span><div class="d-caption">传播上下文</div></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Agent Runtime</strong></p><div class="d-caption">继承 Trace ID，创建新的 Span</div><span style="color:var(--d-t2);font-size:.86em;">Trace: abc123 · Span: S2</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span><div class="d-caption">传播上下文</div></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Tool Service</strong></p><div class="d-caption">继续传播追踪上下文</div><span style="color:var(--d-t2);font-size:.86em;">Trace: abc123 · Span: S3</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span><div class="d-caption">传播上下文</div></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Database Client</strong></p><div class="d-caption">记录数据库操作 Span</div><span style="color:var(--d-t2);font-size:.86em;">Trace: abc123 · Span: S4</span></div></div>
```

如果每个服务都独立生成新的 Trace ID，那么一次完整请求就会被拆成多个无法直接关联的追踪。

生产系统可以使用 W3C Trace Context 标准传播追踪上下文，例如通过 HTTP 的 `traceparent` 请求头。

## 五、Agent 应该追踪哪些内容？

传统 Web 服务通常关注 HTTP 请求、数据库访问和外部接口。

Agent 系统还需要关注模型与业务行为。

| 追踪模块 | 建议记录 |
|---|---|
| LLM | 模型标识、耗时、Token 用量、调用状态 |
| Prompt | 模板版本、配置版本 |
| RAG | 检索耗时、召回数量、索引版本 |
| Tool Calling | 工具名称、执行状态、耗时 |
| Agent Loop | 迭代次数、终止原因 |
| Memory | 读取状态、写入状态 |
| Security | 权限校验结果 |
| Human-in-the-loop | 审批状态、等待时间 |
| Evaluation | 任务评分、业务验收结果 |

这里需要特别区分两个概念：

**Agent 的执行轨迹不等于大模型的内部思维过程。**

可观测性关注实际发生的操作、输入输出边界、工具调用、状态变化和业务结果，而不是要求模型暴露隐藏的内部思维。

## 六、企业案例：定位 IT 工单 Agent 的失败原因

假设我们收集到了以下调用链。

Agent 故障定位模拟器
切换不同故障场景，观察调用链变化。

- 数据库超时

- 大模型调用失败

- 权限校验拒绝

- 正常执行

---

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">○</span><div class="d-box d-col" style="flex:1 1 0%;"></div><div class="d-caption"></div></div>
```

```widget
<div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">○</span><div class="d-box d-col" style="flex:1 1 0%;"></div><div class="d-caption"></div></div>
```

```widget
<div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">○</span><div class="d-box d-col" style="flex:1 1 0%;"></div><div class="d-caption"></div></div>
```

```widget
<div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">○</span><div class="d-box d-col" style="flex:1 1 0%;"></div><div class="d-caption"></div></div>
```

```widget
<div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon">○</span><div class="d-box d-col" style="flex:1 1 0%;"></div><div class="d-caption"></div></div>
```

---

**定位结果：**

企业 Agent 的故障不能全部归类为“大模型不够聪明”。

如果问题出在数据库连接池，那么更换模型、修改 Prompt 都无法从根本上解决问题。

此外，HTTP 200 也不代表 Agent 已经完成任务。接口返回成功、模型生成成功和业务任务成功，是三个不同的概念。

## 七、代码实践：从零实现最小 Trace 系统

```widget
<div class="d-row" style="flex-wrap:wrap;"><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">💻</span> Python 3.11+</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">📦</span> 无第三方依赖</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🔑</span> 无需 API Key</span></div>
```

本课暂时不引入 OpenTelemetry SDK，而是先用 Python 标准库实现追踪的核心机制。

### 7.1 项目结构

```text
day67/
└── trace_demo.py
```

### 7.2 实现 Span 上下文管理器

创建 `trace_demo.py`：

```python
import json
import time
import uuid
from contextlib import contextmanager

def span(trace_id, name, parent=None):
    return _span(trace_id, name, parent)

@contextmanager
def _span(trace_id, name, parent):
    sid = uuid.uuid4().hex[:16]
    start = time.perf_counter()

    status = "ok"
    error = None

    try:
        yield sid

    except Exception as exc:
        status = "error"
        error = type(exc).__name__
        raise

    finally:
        print(json.dumps(dict(
            trace_id=trace_id,
            span_id=sid,
            parent_span_id=parent,
            name=name,
            status=status,
            error=error,
            duration_ms=round(
                (time.perf_counter() - start)
                * 1000, 2
            ),
            timestamp=time.time()
        )))
```

这段代码涉及三个重要的工程设计。

第一，使用 `contextmanager` 管理 Span 的生命周期，让业务代码不需要手动调用开始和结束方法。

第二，使用 `time.perf_counter()` 测量耗时。它是单调时钟，适合计算时间间隔，避免系统时间调整影响耗时统计。

第三，使用 `finally` 确保发生异常时仍然能够输出追踪记录，同时继续向上抛出异常，不掩盖业务失败。

### 7.3 模拟 Agent 执行过程

继续添加：

```python
def run(fail=False):
    tid = uuid.uuid4().hex

    with span(tid, "agent") as root:

        with span(tid, "model.plan", root):
            time.sleep(0.01)

        with span(tid, "auth.check", root):
            pass  # Mock，不是真实权限校验

        with span(tid, "tool.query", root) as tool:

            with span(tid, "db.query", tool):
                time.sleep(0.02)

                if fail:
                    raise TimeoutError("mock timeout")

        with span(tid, "answer", root):
            pass

if __name__ == "__main__":
    import sys

    run("--fail" in sys.argv)
```

在这里，Agent 根 Span 包含模型规划、权限校验、工具调用和最终回答。

数据库查询又属于工具调用的子 Span。

### 7.4 运行实验

正常场景：

```bash
python3 trace_demo.py > ok.jsonl
```

故障场景：

```bash
python3 trace_demo.py --fail > fail.jsonl
```

查看日志：

```bash
cat ok.jsonl
cat fail.jsonl
```

故障场景出现 Python 异常信息是预期行为。

### 7.5 实际运行验证结果

本次课程源码已经在执行环境中实际运行，并检查了 Trace ID 一致性、父 Span 引用及进程退出码。

```widget
<div class="d-row" style=""><p class="d-p"><strong>正常场景</strong></p><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;"><span class="d-icon">✅</span> 验证通过</span></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✅</span></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✅</span></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✅</span></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✅</span></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✅</span></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✅</span></div>
```

6条 Span 记录，进程退出码为0。

---

```widget
<div class="d-row" style=""><p class="d-p"><strong>数据库超时场景</strong></p><div style="flex:1;min-width:4px"></div><span style="color:#16a34a;font-size:.86em;"><span class="d-icon">✅</span> 符合预期</span></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;">○</span></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;">○</span></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;">○</span></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;">○</span></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><span class="d-icon" style="font-size:0.9em;">○</span></div>
```

5条 Span 记录，异常向父操作传播，进程退出码为1，最终回答操作未执行。

为什么日志中的 `db.query` 会出现在 `tool.query` 前面？

因为本课的实现是在 Span 结束时输出记录。子操作先结束，父操作后结束。日志输出顺序不一定等于操作开始顺序。

## 八、为什么不能简单地把所有 Span 耗时相加？

这是开发可观测性系统时很容易犯的错误。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">串行与并行调用耗时实验</div><div class="d-seg" data-sid="c1"><button class="d-seg-btn" type="button" data-sid="c1" data-val="serial">串行执行</button><button class="d-seg-btn sel" type="button" data-sid="c1" data-val="parallel">并行执行</button></div><svg viewBox="0 0 320 140" width="100%">

      <line x1="80" x2="80" y1="22" y2="122" stroke="currentColor" stroke-opacity=".12"></line>
      <text x="80" y="13" font-size="10" text-anchor="middle" fill="currentColor">0</text>

      <line x1="135" x2="135" y1="22" y2="122" stroke="currentColor" stroke-opacity=".12"></line>
      <text x="135" y="13" font-size="10" text-anchor="middle" fill="currentColor">50</text>

      <line x1="190" x2="190" y1="22" y2="122" stroke="currentColor" stroke-opacity=".12"></line>
      <text x="190" y="13" font-size="10" text-anchor="middle" fill="currentColor">100</text>

      <line x1="245" x2="245" y1="22" y2="122" stroke="currentColor" stroke-opacity=".12"></line>
      <text x="245" y="13" font-size="10" text-anchor="middle" fill="currentColor">150</text>

      <line x1="300" x2="300" y1="22" y2="122" stroke="currentColor" stroke-opacity=".12"></line>
      <text x="300" y="13" font-size="10" text-anchor="middle" fill="currentColor">200</text>

    <text x="5" y="44" font-size="11" fill="currentColor">根任务</text>
    <rect x="80" y="29" width="110" height="22" rx="4" fill="#64748b"></rect>
    <text x="5" y="79" font-size="11" fill="currentColor">工具 A</text>
    <rect x="80" y="64" width="110" height="22" rx="4" fill="#2563eb"></rect>
    <text x="5" y="114" font-size="11" fill="currentColor">工具 B</text>
    <rect x="80" y="99" width="110" height="22" rx="4" fill="#0d9488"></rect>
  </svg><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item"><div class="d-caption">子操作耗时之和</div><div class="d-title" style="font-size:1.28em">200 ms</div></div><div class="d-grid-item"><div class="d-caption">理想端到端耗时</div><div class="d-title" style="font-size:1.28em">100 ms</div></div></div><div class="d-caption">假设两个工具各耗时100ms，忽略调度和其他额外开销。</div></div>
```

并行操作的时间可能发生重叠，父 Span 的时间也已经包含子 Span 的执行时间。

因此，分析 Agent 延迟时，需要关注端到端耗时、独占耗时以及关键执行路径，而不是简单累加所有 Span。

## 九、生产级可观测性架构

当 Agent 系统逐渐复杂之后，我们不应该继续自行维护整套追踪基础设施。

可以考虑使用 OpenTelemetry 等标准化方案。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 330" width="100%">

      <rect x="5" y="8" width="102" height="48" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="56" y="27" font-size="11" text-anchor="middle" fill="currentColor">Agent 服务</text>
      <text x="56" y="43" font-size="9" text-anchor="middle" fill="currentColor">Instrumentation</text>

      <rect x="119" y="8" width="102" height="48" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="27" font-size="11" text-anchor="middle" fill="currentColor">模型网关</text>
      <text x="170" y="43" font-size="9" text-anchor="middle" fill="currentColor">Instrumentation</text>

      <rect x="233" y="8" width="102" height="48" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="284" y="27" font-size="11" text-anchor="middle" fill="currentColor">工具服务</text>
      <text x="284" y="43" font-size="9" text-anchor="middle" fill="currentColor">Instrumentation</text>

    <path d="M56 56 V77 H170 V95 M170 56 V95 M284 56 V77 H170" fill="none" stroke="#94a3b8"></path>
    <rect x="50" y="95" width="240" height="60" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
    <text x="170" y="119" font-size="13" font-weight="600" text-anchor="middle" fill="currentColor">OpenTelemetry Collector</text>
    <text x="170" y="138" font-size="10" text-anchor="middle" fill="currentColor">接收 · 处理 · 采样 · 导出</text>
    <path d="M170 155 V177 H56 V195 M170 177 V195 M170 177 H284 V195" fill="none" stroke="#94a3b8"></path>

      <rect x="5" y="195" width="102" height="52" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="56" y="215" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">Loki</text>
      <text x="56" y="232" font-size="10" text-anchor="middle" fill="currentColor">日志存储</text>

      <rect x="119" y="195" width="102" height="52" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="170" y="215" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">Prometheus</text>
      <text x="170" y="232" font-size="10" text-anchor="middle" fill="currentColor">指标存储</text>

      <rect x="233" y="195" width="102" height="52" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="284" y="215" font-size="11" font-weight="600" text-anchor="middle" fill="currentColor">Tempo</text>
      <text x="284" y="232" font-size="10" text-anchor="middle" fill="currentColor">追踪存储</text>

    <path d="M56 247 V262 H170 V280 M170 247 V280 M284 247 V262 H170" stroke="#94a3b8" fill="none"></path>
    <rect x="70" y="280" width="200" height="40" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="170" y="305" font-size="12" text-anchor="middle" fill="currentColor">Grafana 可视化与分析</text>
  </svg><div class="d-caption">一种可选的生产级架构示例，具体接入方式取决于组件版本和部署配置。</div></div>
```

| 开源项目 | 主要职责 |
|---|---|
| [OpenTelemetry](https://github.com/open-telemetry/opentelemetry-specification) | 可观测性标准及数据采集生态 |
| [Prometheus](https://github.com/prometheus/prometheus) | 指标采集、存储和查询 |
| [Grafana Loki](https://github.com/grafana/loki) | 日志聚合 |
| [Grafana Tempo](https://github.com/grafana/tempo) | 分布式追踪存储 |
| [Grafana](https://github.com/grafana/grafana) | 可视化与分析 |
| [Langfuse](https://github.com/langfuse/langfuse) | LLM 应用追踪与评测 |
| [Phoenix](https://github.com/Arize-ai/phoenix) | AI 应用可观测性与评测 |

OpenTelemetry 本身并不是一个完整的日志存储系统或可视化平台。它主要解决可观测性数据如何标准化产生、处理和传输的问题。

本课不要求安装这些组件，后续企业 Agent 部署阶段再进一步学习。

## 十、企业级可观测性的常见误区

| 错误做法 | 正确做法 |
|---|---|
| 记录完整 Prompt 和用户隐私 | 按需采集、脱敏、访问控制 |
| 每个服务生成独立 Trace ID | 跨服务传播追踪上下文 |
| 将用户 ID 作为指标标签 | 使用低基数标签 |
| 只记录成功请求 | 保留必要的失败诊断信息 |
| 将权限拒绝全部视为系统故障 | 区分业务拒绝与技术异常 |
| 将所有 Span 耗时相加 | 分析关键路径及时间重叠 |
| 使用抽样 Trace 代替审计日志 | 独立建设安全审计机制 |

其中，高基数（High Cardinality）是需要特别理解的概念。

假设企业有100万用户。如果将每个用户 ID 都作为 Prometheus 指标标签，就可能产生大量独立时间序列，显著增加存储、内存和查询负担。

因此，模型名称、工具名称、状态等有限取值字段通常适合作为指标标签；用户 ID、订单 ID、Trace ID 等高基数字段则更适合在满足隐私和访问控制要求的前提下用于日志或追踪关联。

## 十一、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">实践作业清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#0d9488;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **运行正常请求实验**

      <div class="d-caption">生成 ok.jsonl，检查6条 Span。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **运行故障请求实验**

      <div class="d-caption">确认数据库、工具及根 Span 的异常状态。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **验证父子关系**

      <div class="d-caption">确认每个非根 Span 的父 ID 均存在。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **实现工具重试追踪**

      <div class="d-caption">最多尝试两次，每次尝试创建独立 Span。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **检查敏感数据**

      <div class="d-caption">追踪记录不得包含密钥或真实客户隐私。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：统计延迟指标**

      <div class="d-caption">至少运行20次，计算错误率及延迟分位数。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项 | 通过条件 |
|---|---|
| Trace 一致性 | 同一次请求使用相同 Trace ID |
| Span 父子关系 | 所有非根 Span 均可找到父操作 |
| 异常追踪 | 可以定位到数据库查询失败 |
| 重试控制 | 尝试次数有明确上限 |
| 安全性 | 不记录密钥及真实客户隐私 |
| 业务判断 | 能区分业务失败与技术异常 |

当前作业状态：待提交，尚未批改。

## 十二、课后自测

提交自测答案

## 十三、参考资料

| 资料 | 学习重点 |
|---|---|
| [OpenTelemetry Concepts](https://opentelemetry.io/docs/concepts/) | 可观测性核心概念 |
| [W3C Trace Context](https://www.w3.org/TR/trace-context/) | 跨服务追踪上下文传播标准 |
| [Python 3.11 contextlib](https://docs.python.org/3.11/library/contextlib.html) | 上下文管理器 |
| [Python 3.11 time](https://docs.python.org/3.11/library/time.html) | 时钟及耗时测量 |

本课实践使用 Python 标准库，不依赖频繁变化的模型 SDK。参考资料本次未进行在线核验。
