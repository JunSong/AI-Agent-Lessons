---
lesson: 26
week: 4
day: 5
title: "Agent 日志与 Trace"
duration: "65分钟"
license: CC-BY-NC-SA-4.0
---
# 第 26 课：Agent 日志与 Trace
```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">W4 · Day5｜Agent 工程开发</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计学习时间：65分钟</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>26 / 84</strong></p></div>
```

31.0% · 从能够运行的 Agent 走向可观测的 Agent

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📄</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>本课 Markdown 文档</strong></p><div class="d-caption">包含 YAML 元数据、Mermaid 图示、理论、源码、作业及答案</div><p class="d-p"><a href="sandbox:/mnt/data/Day26-Agent日志与Trace.md" target="_blank" rel="noopener">下载 Day26-Agent日志与Trace.md</a></p></div></div>
```

上一节课，我们学习了文件与网页检索工具，让 Agent 具备了获取外部知识的能力。

但随着 Agent 能够调用的工具越来越多，系统也会变得越来越复杂。

假设企业员工向 Agent 提出一个问题，30秒后，Agent 返回了一个错误答案。作为开发者，你怎么判断究竟是模型理解错误、工具调用失败、检索结果不准确，还是上下文处理出了问题？

今天，我们要学习企业级 Agent 的一项基础工程能力：**可观测性（Observability）。**

---

## 一、学习目标

- 理解 Log、Metrics、Trace、Span 的概念、区别与联系。
- 掌握 Agent 调用链追踪、异常定位以及日志安全设计。
- 使用 Python 实现一个可运行、可测试的 Agent 结构化追踪模块。

| 学习环节 | 时间 |
|---|---|
| 基础理论 | 20分钟 |
| 企业案例与工程设计 | 20分钟 |
| 编码实践 | 15分钟 |
| 测试与作业 | 10分钟 |

## 二、为什么 Agent 比传统应用更需要可观测性？

### 2.1 传统应用与 Agent 的执行路径

传统软件的业务流程通常由开发者提前编写。

例如，一个查询订单详情的接口，通常有相对明确的执行路径。

Agent 则可能根据用户问题、模型判断以及工具返回结果，动态选择下一步操作。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-box" style="">
        <div class="d-title" style="font-size:1.14em">传统应用</div>
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">用户请求</div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">Controller</div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">Service</div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">Database</div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">返回结果</div>
        <div class="d-caption">相对明确的执行路径</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box" style="">
        <div class="d-title" style="font-size:1.14em">Agent 应用</div>
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">用户请求</div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-center" style="background:#0d948815;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">LLM 判断</div>
        <svg viewBox="0 0 150 25" width="100%">
          <path d="M75 0 V12 H25 V25 M75 12 H125 V25 M75 12 V25" stroke="currentColor" fill="none" opacity=".6"></path>
        </svg>
        <div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);">

            <div class="d-grid-item">
              <div class="d-box d-center" style="background:var(--d-panel2);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">检索</span></div>
            </div>

            <div class="d-grid-item">
              <div class="d-box d-center" style="background:var(--d-panel2);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">API</span></div>
            </div>

            <div class="d-grid-item">
              <div class="d-box d-center" style="background:var(--d-panel2);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">计算</span></div>
            </div>

        </div>
        <svg viewBox="0 0 150 25" width="100%">
          <path d="M25 0 V12 H125 V0 M75 0 V25" stroke="currentColor" fill="none" opacity=".6"></path>
        </svg>
        <div class="d-box d-center" style="background:#0d948815;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">LLM 再次判断</div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">继续调用或结束</div>
        <div class="d-caption">动态执行路径与循环</div>
      </div>
    </div></div></div>
```

同样一个用户问题，Agent 可能只调用一次模型，也可能调用多次模型和多个工具。

因此，只记录请求参数和最终返回结果是不够的。

我们需要知道整个执行过程中发生了什么。

### 2.2 什么是可观测性？

可观测性是指通过系统产生的外部信号，理解系统内部运行状态的能力。

它不仅仅是打印日志，而是帮助开发人员回答：

| 问题 | 需要观察的信息 |
|---|---|
| Agent 为什么执行失败？ | 异常类型、执行链路 |
| 为什么响应这么慢？ | 各阶段耗时 |
| 为什么成本突然增加？ | 模型调用次数、Token 用量 |
| 为什么调用了这个工具？ | 工具选择结果、执行记录 |
| 为什么答案不正确？ | 检索证据、生成结果及评测 |
| 是否发生了越权访问？ | 权限检查与审计记录 |

对于企业 Agent，可观测性不是锦上添花的功能，而是故障排查、质量评估、安全治理和成本管理的基础。

---

## 三、可观测性的三类核心信号

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Observability</div><svg viewBox="0 0 320 30" width="100%">
    <path d="M160 0 V12 H53 V30 M160 12 V30 M160 12 H267 V30" fill="none" stroke="currentColor" opacity=".5"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-center" style="background:#2563eb10;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">📄</span>
        <strong>Logs</strong>
        <div class="d-caption">日志</div>
        <hr class="d-divider"/>
        <span style="font-size:.86em;">发生了什么？</span>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="background:#0d948810;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">📊</span>
        <strong>Metrics</strong>
        <div class="d-caption">指标</div>
        <hr class="d-divider"/>
        <span style="font-size:.86em;">整体运行得怎样？</span>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="background:#9333ea10;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">🔀</span>
        <strong>Traces</strong>
        <div class="d-caption">链路追踪</div>
        <hr class="d-divider"/>
        <span style="font-size:.86em;">请求经历了什么？</span>
      </div>
    </div></div></div>
```

### 3.1 Logs：日志

日志用于记录某个时间点发生的事件。

例如：

```text
13:00:01 Agent received request
13:00:02 Model selected file_tool
13:00:03 File not found
13:00:04 Agent returned fallback
```

这些日志可以帮助我们理解发生了什么。

但如果系统同时处理1000个用户请求，不同请求产生的日志就可能交错在一起。没有关联标识时，很难确定哪些日志属于同一次请求。

### 3.2 Metrics：指标

指标用于观察系统的整体运行情况，例如请求量、成功率、平均耗时、P95 延迟和 Token 消耗。

下面是一组模拟的企业 Agent 运行数据。

企业 Agent 监控面板 · 模拟数据

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-caption">今日请求量</div>
      <div class="d-title" style="font-size:1.55em">12,580</div>
    </div><div class="d-grid-item">
      <div class="d-caption">请求成功率</div>
      <div class="d-title" style="font-size:1.55em">98.6%</div>
    </div><div class="d-grid-item">
      <div class="d-caption">P95 响应延迟</div>
      <div class="d-title" style="font-size:1.55em">4.8s</div>
    </div><div class="d-grid-item">
      <div class="d-caption">Token 总消耗</div>
      <div class="d-title" style="font-size:1.55em">8.42M</div>
    </div></div>
```

---

**请求延迟变化**

```chart
{"chartType":"line","xKey":"time","series":[{"dataKey":"latency","label":"P95 延迟","axisLabel":"秒","valueSuffix":"s"}],"data":[{"time":"08:00","latency":2.1},{"time":"09:00","latency":2.5},{"time":"10:00","latency":2.3},{"time":"11:00","latency":3.2},{"time":"12:00","latency":5.6},{"time":"13:00","latency":4.8},{"time":"14:00","latency":3.1},{"time":"15:00","latency":2.7}]}
```

P95 延迟表示约95%的请求耗时不超过该数值。

指标适合发现系统整体是否出现异常，但通常无法单独解释某一次具体请求为什么失败。

### 3.3 Trace：链路追踪

Trace 用于记录一次逻辑请求的完整执行过程。

它可以将模型调用、工具调用、数据库查询、文件读取等操作关联起来。

这是本节课的重点。

---

## 四、理解 Trace 与 Span

### 4.1 什么是 Trace？

假设员工向 Agent 提问：

> 公司出差住宿报销标准是多少？

Agent 依次执行模型判断、文件检索和答案生成。

整个请求的执行过程可以构成一条 Trace。

### 4.2 什么是 Span？

Span 表示 Trace 中一个具有开始时间和结束时间的操作。

一次模型调用可以是一个 Span，一次工具调用也可以是一个 Span。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#2563eb12;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Trace：一次 Agent 请求</strong></p><div class="d-caption">trace_id = T001</div></div><svg viewBox="0 0 320 35" width="100%">
    <path d="M160 0 V15 H53 V35 M160 15 V35 M160 15 H267 V35" stroke="currentColor" fill="none" opacity=".5"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;font-weight:600;">模型判断</span>
          <div class="d-caption">S002</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;font-weight:600;">检索工具</span>
          <div class="d-caption">S003</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;font-weight:600;">模型生成</span>
          <div class="d-caption">S004</div>
        </div>
      </div></div><svg viewBox="0 0 320 30" width="100%">
    <path d="M160 0 V30" stroke="currentColor" opacity=".5"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item"><div class="d-box" style=""></div></div><div class="d-grid-item">
      <div class="d-box d-center" style="background:#0d948815;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
        <span style="font-size:.86em;">文件读取</span>
        <div class="d-caption">S005</div>
      </div>
    </div><div class="d-grid-item"><div class="d-box" style=""></div></div></div><div class="d-caption">一条 Trace 可以包含多个 Span，Span 之间可以存在父子关系。</div></div>
```

### 4.3 三种重要的标识符

| 字段 | 用途 |
|---|---|
| trace_id | 标识整条执行链路 |
| span_id | 标识某个具体操作 |
| parent_span_id | 标识该操作的父操作 |

例如：

```json
{
  "trace_id": "T001",
  "span_id": "S003",
  "parent_span_id": "S001",
  "operation": "tool.read_policy",
  "duration_ms": 120,
  "status": "ok"
}
```

通过这些字段，即使不同用户的日志交错出现，我们也可以重新构建每次请求的执行链路。

### 4.4 Session ID、Trace ID、Span ID 的区别

这是开发 Agent 系统时容易混淆的地方。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Session：会话 S001</strong></p><div class="d-caption">用户与 Agent 的多轮交互</div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><p class="d-p"><strong>Trace T001</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">查询报销标准</div></div><div class="d-row" style="flex-wrap:wrap;gap:calc(var(--d-unit)*1);"><div class="d-box d-border" style="background:var(--d-panel);border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">模型判断</span></div><div class="d-box d-border" style="background:var(--d-panel);border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">文件检索</span></div><div class="d-box d-border" style="background:var(--d-panel);border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">生成答案</span></div></div></div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><p class="d-p"><strong>Trace T002</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">查询年假制度</div></div><div class="d-row" style="flex-wrap:wrap;gap:calc(var(--d-unit)*1);"><div class="d-box d-border" style="background:var(--d-panel);border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">模型判断</span></div><div class="d-box d-border" style="background:var(--d-panel);border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">制度检索</span></div><div class="d-box d-border" style="background:var(--d-panel);border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">生成答案</span></div></div></div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><p class="d-p"><strong>Trace T003</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">总结两项制度</div></div><div class="d-row" style="flex-wrap:wrap;gap:calc(var(--d-unit)*1);"><div class="d-box d-border" style="background:var(--d-panel);border-radius:4px;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">模型生成</span></div></div></div></div></div>
```

一个会话可以包含多次请求，每次请求可以包含多个操作。

因此，不应该直接使用 Session ID 替代 Trace ID，否则无法清晰地区分同一个会话中的不同执行任务。

同样，工具重试时也应该创建独立的 Span，以便观察每一次尝试。

---

## 五、交互实验：观察 Agent 调用链

下面模拟一个企业财务助手的运行过程。

你可以调整模型和工具的耗时，也可以模拟不同类型的异常，观察 Trace 如何变化。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Agent Trace Playground</div><div class="d-seg" data-sid="c1"><button class="d-seg-btn sel" type="button" data-sid="c1" data-val="normal">正常执行</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="tool">工具失败</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="model">模型失败</button></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">模型判断耗时</span><div style="flex:1;min-width:4px"></div><span style="font-weight:600;font-variant-numeric:tabular-nums;">600 ms</span></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">600</span></div><input type="range" class="d-slider-input" min="100" max="3000" step="100" value="600" style="--fill:17.24%" data-sid="c2" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">工具执行耗时</span><div style="flex:1;min-width:4px"></div><span style="font-weight:600;font-variant-numeric:tabular-nums;">300 ms</span></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">300</span></div><input type="range" class="d-slider-input" min="100" max="3000" step="100" value="300" style="--fill:6.90%" data-sid="c3" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">答案生成耗时</span><div style="flex:1;min-width:4px"></div><span style="font-weight:600;font-variant-numeric:tabular-nums;">1200 ms</span></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">1200</span></div><input type="range" class="d-slider-input" min="100" max="3000" step="100" value="1200" style="--fill:37.93%" data-sid="c4" aria-label="滑块"/></div></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">请求总耗时</div>
      <div class="d-title" style="font-size:1.55em">2.10s</div>
    </div><div class="d-grid-item">
      <div class="d-caption">Trace 状态</div>
      <div class="d-title" style="font-size:1.28em">SUCCESS</div>
    </div></div><svg viewBox="0 0 340 160" width="100%">

      <line x1="95" x2="95" y1="24" y2="132" stroke="currentColor" opacity=".1"></line>
      <text x="95" y="149" text-anchor="middle" font-size="9" fill="currentColor">0ms</text>

      <line x1="153" x2="153" y1="24" y2="132" stroke="currentColor" opacity=".1"></line>
      <text x="153" y="149" text-anchor="middle" font-size="9" fill="currentColor">525ms</text>

      <line x1="211" x2="211" y1="24" y2="132" stroke="currentColor" opacity=".1"></line>
      <text x="211" y="149" text-anchor="middle" font-size="9" fill="currentColor">1050ms</text>

      <line x1="269" x2="269" y1="24" y2="132" stroke="currentColor" opacity=".1"></line>
      <text x="269" y="149" text-anchor="middle" font-size="9" fill="currentColor">1575ms</text>

      <line x1="327" x2="327" y1="24" y2="132" stroke="currentColor" opacity=".1"></line>
      <text x="327" y="149" text-anchor="middle" font-size="9" fill="currentColor">2100ms</text>

    <text x="3" y="17" font-size="11" fill="currentColor">Agent 请求</text>
    <rect x="95" y="5" width="232" height="16" rx="3" fill="#64748b"></rect>

      <text x="3" y="48" font-size="11" fill="currentColor">模型判断</text>
      <rect x="95" y="35" width="66.28571428571428" height="19" rx="4" fill="#2563eb"></rect>

      <text x="3" y="80" font-size="11" fill="currentColor">文件检索</text>
      <rect x="161.28571428571428" y="67" width="33.14285714285714" height="19" rx="4" fill="#0d9488"></rect>

      <text x="3" y="112" font-size="11" fill="currentColor">模型生成</text>
      <rect x="194.42857142857142" y="99" width="132.57142857142856" height="19" rx="4" fill="#2563eb"></rect>

  </svg><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>执行诊断</strong></p><span style="font-size:.86em;">模型生成是当前耗时最大的子操作，占请求耗时约57%。</span></div><div class="d-caption">教学模拟：采用串行执行，不包含网络开销、并发和其他运行时耗时。</div></div>
```

### 一个非常重要的耗时计算问题

如果根 Span 耗时2100ms，三个子 Span 分别耗时600ms、300ms和1200ms，那么整个请求耗时是多少？

答案是2100ms，而不是4200ms。

因为根 Span 的耗时已经包含了子操作的耗时。

如果多个子操作并行执行，它们的耗时之和甚至可能大于整个请求的耗时。

因此，不能简单地将所有 Span 的耗时累加作为请求延迟。

---

## 六、结构化日志

### 6.1 普通文本日志的问题

传统的日志可能这样编写：

```python
print("模型调用失败")
```

这条日志对于开发阶段的简单调试可能有帮助，但对于企业系统，它缺少大量重要信息。

例如：

- 哪个请求失败了？
- 哪个操作失败了？
- 执行了多久？
- 异常类型是什么？
- 是否属于某次重试？

### 6.2 使用 JSON 结构化日志

推荐使用具有稳定字段定义的结构化日志。

```json
{
  "timestamp": "2026-12-13T05:55:00Z",
  "trace_id": "T001",
  "span_id": "S003",
  "parent_span_id": "S001",
  "operation": "tool.read_policy",
  "duration_ms": 120,
  "status": "error",
  "error_type": "FileNotFoundError"
}
```

以上是示例数据。

结构化日志可以被程序直接解析、过滤、聚合，并进一步接入日志平台。

| 字段 | 工程价值 |
|---|---|
| timestamp | 确定事件发生时间 |
| trace_id | 关联整个请求 |
| span_id | 定位具体操作 |
| operation | 区分操作类型 |
| duration_ms | 性能分析 |
| status | 成功或失败判断 |
| error_type | 异常分类 |
| attempt | 重试次数 |
| model | 模型使用统计 |
| input_tokens | 输入 Token 消耗 |
| output_tokens | 输出 Token 消耗 |

不是每种操作都需要全部字段。例如文件读取工具不一定存在 Token 用量。

实际记录模型 Token 时，应优先使用模型服务返回的用量信息，并区分真实用量与估算值。

### 6.3 为什么需要两种时钟？

记录日志时间时，我们希望知道事件发生在什么时候。

计算执行耗时时，我们希望准确知道操作经过了多长时间。

Python 可以分别使用：

```python
datetime.now(timezone.utc)
```

以及：

```python
time.perf_counter()
```

前者用于记录 UTC 时间，后者用于计算耗时。

`perf_counter()` 使用适合测量时间间隔的单调时钟，不容易受到系统时间调整的影响。

---

## 七、企业案例：财务知识库 Agent

假设企业内部财务助手收到如下请求：

> 上海出差，每晚住宿550元，可以全额报销吗？

系统运行过程中发生了文件读取失败。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">失败请求的执行链路</div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:36px;height:36px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span class="d-icon" style="font-size:1.5em;color:#16a34a;">✅</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Agent 接收请求</strong></p><div class="d-caption">创建 Trace ID</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:36px;height:36px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span class="d-icon" style="font-size:1.5em;color:#16a34a;">✅</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>模型判断</strong></p><div class="d-caption">决定查询差旅制度</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:#dc262612;width:36px;height:36px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span class="d-icon" style="font-size:1.5em;color:#dc2626;">❌</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>文件读取工具</strong></p><div class="d-caption">FileNotFoundError</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:36px;height:36px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span class="d-icon" style="font-size:1.5em;color:var(--d-t2);">➖</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>模型生成答案</strong></p><div class="d-caption">未执行</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:36px;height:36px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span class="d-icon" style="font-size:1.5em;color:#16a34a;">✅</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>返回降级结果</strong></p><div class="d-caption">当前证据不足，无法确认报销标准</div></div></div></div>
```

通过 Trace，开发者可以快速判断：

这次问题并不是模型不会理解报销制度，而是系统没有成功获取制度文件。

如果没有 Trace，开发人员可能错误地尝试更换模型、修改提示词，甚至增加模型参数规模，结果依然无法解决问题。

### Agent 的业务边界

| Agent 可以做什么 | Agent 不应该做什么 |
|---|---|
| 查询授权范围内的制度 | 擅自访问其他部门文件 |
| 根据证据解释报销标准 | 编造缺失的制度 |
| 记录工具执行状态 | 将敏感数据写入普通日志 |
| 在失败时返回降级结果 | 自动批准报销申请 |

**Trace 能帮助定位问题，但不能证明模型答案一定正确。**

即使所有工具都执行成功，模型仍然可能错误理解制度内容。因此，后续还需要独立的质量评测体系。

---

## 八、Agent 日志的安全设计

Agent 的日志与传统应用日志相比，可能包含更多敏感信息。

例如完整 Prompt、客户合同、企业制度、API Key、数据库查询结果以及用户身份信息。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-box" style="">
        <div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span> <strong>建议记录</strong></div>

          <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Trace ID</span></div>

          <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Span ID</span></div>

          <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">操作名称</span></div>

          <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">执行耗时</span></div>

          <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">状态与错误类型</span></div>

          <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Token 用量</span></div>

      </div>
    </div><div class="d-grid-item">
      <div class="d-box" style="">
        <div class="d-row" style=""><span class="d-icon" style="color:#dc2626;">⚠️</span> <strong>不应默认记录</strong></div>

          <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">API Key</span></div>

          <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">访问令牌</span></div>

          <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">完整用户 Prompt</span></div>

          <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">客户隐私信息</span></div>

          <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">企业文件正文</span></div>

          <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">未脱敏的异常原文</span></div>

      </div>
    </div></div></div>
```

更安全的做法是采用字段允许列表，只记录明确允许的字段，而不是将所有数据记录下来之后再尝试删除敏感内容。

生产环境还需要考虑日志访问权限、数据保留期限、租户隔离、日志采样以及独立的日志存储。

另外，普通 Trace 不等同于审计日志。审计日志通常还需要记录业务主体、授权依据、业务变更及结果，并具有更严格的完整性保护。

---

## 九、动手实践：实现最小 Agent Trace 模块

### 9.1 项目结构

```text
day26-trace/
├── trace_demo.py
├── test_trace.py
├── success.jsonl
└── failure.jsonl
```

运行环境为 Python 3.11+，仅使用标准库。

本课不需要安装第三方依赖，不需要 API Key，也不需要连接真实模型。模型与检索操作均使用 Mock 实现。

这样可以让你先掌握 Trace 的底层原理，再学习 OpenTelemetry 等成熟工具。

### 9.2 实现 Span 上下文管理器

创建 `trace_demo.py`。

```python
import json
import time
import uuid

from datetime import datetime, timezone
from contextlib import contextmanager

@contextmanager
def span(name, trace_id, parent=None):

    sid = uuid.uuid4().hex
    start = time.perf_counter()

    status, error = "ok", None

    try:
        yield sid

    except Exception as exc:
        status = "error"
        error = type(exc).__name__
        raise

    finally:
        print(json.dumps(dict(
            timestamp=datetime.now(
                timezone.utc
            ).isoformat(),

            trace_id=trace_id,
            span_id=sid,
            parent_span_id=parent,
            operation=name,

            duration_ms=round(
                (time.perf_counter() - start)
                * 1000, 3
            ),

            status=status,
            error_type=error

        ), ensure_ascii=False))
```

这里使用了 Python 的上下文管理器。

使用时只需要：

```python
with span("model.call", trace_id):
    # 执行模型调用
    pass
```

进入 `with` 代码块时开始计时，退出时自动记录日志。

即使代码执行过程中出现异常，`finally` 仍然会执行，从而记录失败操作的状态和耗时。

注意，代码只记录异常类型，不记录可能包含敏感信息的异常原文。

### 9.3 实现 Agent 执行链路

继续在 `trace_demo.py` 中添加：

```python
def run(fail=False):

    tid = uuid.uuid4().hex

    try:
        with span("agent", tid) as root:

            with span("model.plan", tid, root):
                action = "read_policy"

            with span("tool." + action, tid, root):

                if fail:
                    raise FileNotFoundError(
                        "private/path"
                    )

                evidence = "住宿上限500元"

            with span("model.answer", tid, root):
                answer = evidence

        return answer

    except FileNotFoundError:
        return "证据不足"

if __name__ == "__main__":

    import sys

    print(
        run("--fail" in sys.argv),
        file=sys.stderr
    )
```

这个最小 Agent 包含三个子操作：模型判断、工具执行、模型生成。

它还包含一个根 Span，用于记录整个 Agent 请求。

### 9.4 理解父子 Span 的生命周期

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 280" width="100%">

      <rect x="8" y="5" width="74" height="28" rx="5" fill="#64748b15" stroke="#64748b"></rect>
      <text x="45" y="23" font-size="11" text-anchor="middle" fill="currentColor">调用方</text>
      <line x1="45" x2="45" y1="33" y2="267" stroke="currentColor" opacity=".3" stroke-dasharray="4 4"></line>

      <rect x="128" y="5" width="74" height="28" rx="5" fill="#64748b15" stroke="#64748b"></rect>
      <text x="165" y="23" font-size="11" text-anchor="middle" fill="currentColor">Agent</text>
      <line x1="165" x2="165" y1="33" y2="267" stroke="currentColor" opacity=".3" stroke-dasharray="4 4"></line>

      <rect x="253" y="5" width="74" height="28" rx="5" fill="#64748b15" stroke="#64748b"></rect>
      <text x="290" y="23" font-size="11" text-anchor="middle" fill="currentColor">工具</text>
      <line x1="290" x2="290" y1="33" y2="267" stroke="currentColor" opacity=".3" stroke-dasharray="4 4"></line>

    <rect x="155" y="52" width="20" height="190" rx="3" fill="#2563eb20" stroke="#2563eb"></rect>
    <rect x="280" y="112" width="20" height="55" rx="3" fill="#0d948820" stroke="#0d9488"></rect>
    <path d="M45 52 H155 L149 48 M155 52 L149 56" stroke="currentColor" fill="none"></path>
    <text x="100" y="46" text-anchor="middle" font-size="10" fill="currentColor">开始请求</text>
    <text x="183" y="77" font-size="10" fill="#2563eb">根 Span 开始</text>
    <path d="M175 112 H280 L274 108 M280 112 L274 116" stroke="currentColor" fill="none"></path>
    <text x="226" y="104" text-anchor="middle" font-size="10" fill="currentColor">调用工具</text>
    <text x="274" y="140" text-anchor="end" font-size="10" fill="#0d9488">子 Span</text>
    <path d="M280 167 H175 L181 163 M175 167 L181 171" stroke="currentColor" stroke-dasharray="4 3" fill="none"></path>
    <text x="226" y="160" text-anchor="middle" font-size="10" fill="currentColor">工具结果</text>
    <text x="183" y="189" font-size="10" fill="#0d9488">子 Span 结束</text>
    <text x="183" y="227" font-size="10" fill="#2563eb">根 Span 结束</text>
    <path d="M155 242 H45 L51 238 M45 242 L51 246" stroke="currentColor" fill="none"></path>
    <text x="100" y="234" text-anchor="middle" font-size="10" fill="currentColor">返回结果</text>
  </svg><div class="d-caption">简化时序图：根 Span 包含子 Span 的执行过程。</div></div>
```

在本课的实现中，Span 在操作结束时输出日志，所以子 Span 的日志通常先于根 Span 出现。

这不是错误。只要保留正确的父子标识，就能够重新构建执行链路。

### 9.5 启动与测试

按上文步骤创建代码文件后。

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.5em;">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="sandbox:/mnt/data/trace_demo.py" target="_blank" rel="noopener">trace_demo.py</a></strong></p><div class="d-caption">Agent 与 Span 追踪模块</div></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.5em;">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="sandbox:/mnt/data/test_trace.py" target="_blank" rel="noopener">test_trace.py</a></strong></p><div class="d-caption">自动化测试源码</div></div></div>
```

将两个文件放在同一个目录下，执行：

```bash
python3 --version

python3 trace_demo.py > success.jsonl

python3 trace_demo.py --fail > failure.jsonl
```

查看日志：

```bash
cat success.jsonl

cat failure.jsonl
```

正常执行时，预期产生4条 Span 完成记录。

| 操作 | 状态 |
|---|---|
| model.plan | ok |
| tool.read_policy | ok |
| model.answer | ok |
| agent | ok |

模拟失败时，产生3条记录。

| 操作 | 状态 |
|---|---|
| model.plan | ok |
| tool.read_policy | error |
| agent | error |

由于工具执行失败，`model.answer` 不会被执行。

这里特意将最终答案写入标准错误输出 `stderr`，将 JSON 日志写入标准输出 `stdout`，避免普通文本污染 JSONL 文件。

---

## 十、编写自动化测试

创建 `test_trace.py`。

```python
import unittest
import io
import json

from contextlib import redirect_stdout
from trace_demo import run

class Tests(unittest.TestCase):

    def capture(self, fail):

        buf = io.StringIO()

        with redirect_stdout(buf):
            answer = run(fail)

        rows = [
            json.loads(x)
            for x in buf.getvalue().splitlines()
        ]

        return answer, rows

    def test_success(self):

        answer, rows = self.capture(False)

        self.assertEqual(
            answer, "住宿上限500元"
        )

        self.assertEqual(len(rows), 4)

        self.assertEqual(
            len({r["trace_id"] for r in rows}),
            1
        )

        root = rows[-1]

        self.assertIsNone(
            root["parent_span_id"]
        )

        self.assertTrue(all(
            r["parent_span_id"] == root["span_id"]
            for r in rows[:-1]
        ))

        self.assertTrue(all(
            r["status"] == "ok"
            for r in rows
        ))

    def test_failure(self):

        answer, rows = self.capture(True)

        self.assertEqual(answer, "证据不足")
        self.assertEqual(len(rows), 3)

        self.assertEqual(
            rows[-2]["error_type"],
            "FileNotFoundError"
        )

        self.assertEqual(
            rows[-1]["status"], "error"
        )

        self.assertNotIn(
            "private/path", json.dumps(rows)
        )

        self.assertNotIn(
            "model.answer",
            [r["operation"] for r in rows]
        )
```

运行测试：

```bash
python3 -m unittest -v
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-title" style="font-size:1.14em">源码实际测试通过</div><div class="d-caption">本次课程生成环境中已执行测试</div></div><div class="d-title" style="font-size:1.55em">2/2</div></div>
```

---

```widget
<div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><div class="d-caption">PASS</div></div>
```

```widget
<div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><div class="d-caption">PASS</div></div>
```

```widget
<div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><div class="d-caption">PASS</div></div>
```

```widget
<div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><div class="d-caption">PASS</div></div>
```

```widget
<div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><div class="d-caption">PASS</div></div>
```

```widget
<div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><span style="font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><div class="d-caption">PASS</div></div>
```

2个测试方法包含上述多项断言。测试耗时约0.002秒。

本次已经实际执行了提供的 Python 源码测试，而不是仅给出预期结果。

不过，这些测试只能证明当前教学模块满足已编写的断言，不能证明它已经达到生产环境的可靠性要求。

---

## 十一、从教学实现演进到企业级可观测架构

我们的代码目前只实现了最基础的 Span 生命周期、标识关联和 JSON 日志输出。

生产环境通常会采用更加成熟的可观测性基础设施。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box" style="background:#2563eb12;border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Agent 应用层</strong></p><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">LLM调用</span></div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">工具执行</span></div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">业务API</span></div>
        </div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Instrumentation · 埋点层</strong></p><div class="d-caption">生成 Logs、Metrics、Traces</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#0d948815;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>OpenTelemetry Collector</strong></p><div class="d-caption">接收、处理、导出遥测数据</div></div><svg viewBox="0 0 320 35" width="100%">
    <path d="M160 0 V15 H53 V35 M160 15 V35 M160 15 H267 V35" stroke="currentColor" fill="none" opacity=".5"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🗄️</span>
          <span style="font-size:.86em;font-weight:600;">日志存储</span>
          <div class="d-caption">Loki / ELK</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🗄️</span>
          <span style="font-size:.86em;font-weight:600;">指标存储</span>
          <div class="d-caption">Prometheus</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🗄️</span>
          <span style="font-size:.86em;font-weight:600;">链路存储</span>
          <div class="d-caption">Tempo / Jaeger</div>
        </div>
      </div></div><svg viewBox="0 0 320 30" width="100%">
    <path d="M53 0 V15 H267 V0 M160 0 V30" stroke="currentColor" fill="none" opacity=".5"></path>
  </svg><div class="d-box d-center" style="background:var(--d-panel2);border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>可视化、故障排查与告警</strong></p><div class="d-caption">例如 Grafana</div></div></div>
```

### 常见工具及其职责

| 工具 | 主要用途 |
|---|---|
| OpenTelemetry  | 标准化遥测数据采集与传输 |
| Jaeger  | 分布式链路追踪 |
| Prometheus  | 指标采集与查询 |
| Grafana  | 数据可视化与监控 |
| Langfuse  | 面向 LLM 应用的可观测性与评测 |
| Arize Phoenix  | AI 应用追踪与评测 |

目前不需要急着安装这些工具。

如果你还没有理解 Trace ID、Span、父子关系和执行生命周期，直接接入成熟框架，很容易停留在会使用工具却不理解底层原理的阶段。

第10周学习可观测性时，我们会进一步研究这些工具与企业 Agent 的集成。

---

## 十二、每日作业与验收标准

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第26课作业清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/7</div></div><div class="d-box d-bar" style="background:#88888825;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行基础 Trace 模块**
      <div class="d-caption">正常和失败两种路径均能执行，分别产生4条和3条日志。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行自动化测试**
      <div class="d-caption">2个测试方法全部通过，提交终端输出。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证 Trace ID 唯一性**
      <div class="d-caption">新增测试，连续调用两次 run()，确认两次 Trace ID 不同。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：解释 Span 耗时关系**
      <div class="d-caption">说明为什么父子 Span 耗时不能直接相加，并举一个并发执行的例子。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：增加重试链路**
      <div class="d-caption">第一次工具调用失败、第二次成功，每次尝试具有独立 Span 和 attempt 字段。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：增加 Token 用量字段**
      <div class="d-caption">使用明确标记为 Mock 的模型用量数据，统计每次请求的输入与输出 Token。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：接入前几课的 Agent**
      <div class="d-caption">为工具执行器、文件读取和模型适配层增加 Trace 记录。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="第26课作业记录
- [ ] 运行基础 Trace 模块：正常和失败两种路径均能执行，分别产生4条和3条日志。
- [ ] 运行自动化测试：2个测试方法全部通过，提交终端输出。
- [ ] 验证 Trace ID 唯一性：新增测试，连续调用两次 run()，确认两次 Trace ID 不同。
- [ ] 解释 Span 耗时关系：说明为什么父子 Span 耗时不能直接相加，并举一个并发执行的例子。
- [ ] 增加重试链路：第一次工具调用失败、第二次成功，每次尝试具有独立 Span 和 attempt 字段。
- [ ] 增加 Token 用量字段：使用明确标记为 Mock 的模型用量数据，统计每次请求的输入与输出 Token。
- [ ] 接入前几课的 Agent：为工具执行器、文件读取和模型适配层增加 Trace 记录。"><span class="d-icon" style="font-size:0.9em;">⧉</span> 复制作业记录</button></div>
```

提交作业时，建议附上 Python 源码、JSONL 日志、测试结果以及自己的理解。

当前尚未收到本课作业，因此课程状态为待完成作业，而不是已掌握。

---

## 十三、课后自测

提交自测

## 十四、本课知识结构图

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#2563eb12;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Agent 可观测性</div><div class="d-caption">Observability</div></div><svg viewBox="0 0 320 30" width="100%">
    <path d="M160 0 V12 H53 V30 M160 12 V30 M160 12 H267 V30" stroke="currentColor" fill="none" opacity=".5"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **日志**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">结构化JSON</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">事件时间</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">异常类型</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">敏感数据保护</span></div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **链路追踪**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Trace ID</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Span ID</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">父子关系</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">执行耗时</span></div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **运行指标**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">请求成功率</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">P95延迟</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Token消耗</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">工具失败率</span></div>

        </div>
      </div></div><svg viewBox="0 0 320 30" width="100%">
    <path d="M53 0 V15 H267 V0 M160 0 V30" stroke="currentColor" fill="none" opacity=".5"></path>
  </svg><div class="d-box d-center" style="background:#0d948815;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>可定位、可度量、可治理的 Agent</strong></p><div class="d-caption">企业级 Agent 工程基础</div></div></div>
```

本课需要建立的核心认知是：一个 Agent 能够完成任务，只能说明它具备一定的功能；一个 Agent 能够解释其执行过程、定位故障并衡量运行质量，才具备进一步走向企业生产环境的基础。

## 十五、参考资料

```widget
<div class="d-box" style=""><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="https://opentelemetry.io/docs/concepts/signals/traces/" target="_blank" rel="noopener">OpenTelemetry — Traces</a></strong></p><div class="d-caption">Trace、Span 与分布式链路追踪的基础概念。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="https://docs.python.org/3.11/library/contextlib.html" target="_blank" rel="noopener">Python 3.11 — contextlib</a></strong></p><div class="d-caption">上下文管理器与 contextmanager 装饰器。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="https://docs.python.org/3.11/library/time.html#time.perf_counter" target="_blank" rel="noopener">Python 3.11 — time.perf_counter</a></strong></p><div class="d-caption">高精度时间间隔测量。</div></div></div></div>
```

本课采用稳定的 Python 标准库，没有引入变化频繁的第三方 SDK。以上官方资料为理论参考与延伸阅读，本次未实时打开网页逐项核验，不将其描述为最新版本调研结果。

## 参考答案

| 题号 | 答案 | 核心知识 |
|---|---|---|
| 1 | B | Trace 与 Span 的关系 |
| 2 | C | 会话与请求标识隔离 |
| 3 | A | 父子 Span 耗时关系 |
| 4 | D | 结构化日志与安全 |
| 5 | B | 执行成功不等于答案正确 |
