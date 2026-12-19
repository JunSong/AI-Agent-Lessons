---
lesson: 72
week: 11
day: 2
title: "任务队列与 Agent 异步执行机制"
license: CC-BY-NC-SA-4.0
---
# 第 72 课：任务队列与 Agent 异步执行机制
上一课，我们学习了企业 Agent 系统的架构分层。今天，我们进一步解决 Agent 系统从 Demo 走向生产环境时，几乎必然遇到的一个问题：长时间任务的执行与管理。

假设用户要求 Agent 调研10家供应商、读取相关资料、比较产品价格，并生成一份采购分析报告。整个过程可能需要10分钟。

难道我们要让 HTTP 请求一直等待10分钟吗？如果用户关闭浏览器、模型调用超时或者服务器重启，任务又该怎么办？

这就是今天要学习任务队列的原因。

## 一、学习目标

| 学习目标 | 时间 |
|---|---|
| 理解同步、异步、并发和后台任务的区别 | 20分钟 |
| 掌握任务队列、Worker、幂等性及故障恢复机制 | 25分钟 |
| 使用 Python 和 SQLite 实现持久化任务队列 | 25分钟 |

## 二、为什么 Agent 系统需要任务队列？

### 2.1 传统同步请求的问题

在传统业务系统中，一个查询接口可能只需要几十毫秒就能返回结果。

但 Agent 系统的一次请求，可能包含多次模型推理、多次工具调用、网页检索、文件分析，甚至等待人工审批。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 275" width="100%">

      <rect x="3" y="5" width="79" height="29" rx="4" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="42" y="24" font-size="11" text-anchor="middle" fill="currentColor">客户端</text>
      <path d="M42 34 V264" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="88" y="5" width="79" height="29" rx="4" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="127" y="24" font-size="11" text-anchor="middle" fill="currentColor">API Server</text>
      <path d="M127 34 V264" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="173" y="5" width="79" height="29" rx="4" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="212" y="24" font-size="11" text-anchor="middle" fill="currentColor">Agent</text>
      <path d="M212 34 V264" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="258" y="5" width="79" height="29" rx="4" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="297" y="24" font-size="11" text-anchor="middle" fill="currentColor">外部模型</text>
      <path d="M297 34 V264" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <path d="M42 57 H127 l-5 -4 m5 4 l-5 4" stroke="#2563eb" fill="none"></path>
      <text x="84.5" y="50" font-size="10" text-anchor="middle" fill="currentColor">提交任务</text>

      <path d="M127 87 H212 l-5 -4 m5 4 l-5 4" stroke="#2563eb" fill="none"></path>
      <text x="169.5" y="80" font-size="10" text-anchor="middle" fill="currentColor">执行 Agent</text>

      <path d="M212 117 H297 l-5 -4 m5 4 l-5 4" stroke="#2563eb" fill="none"></path>
      <text x="254.5" y="110" font-size="10" text-anchor="middle" fill="currentColor">模型推理</text>

      <path d="M297 167 H212 l5 -4 m-5 4 l5 4" stroke="#2563eb" fill="none"></path>
      <text x="254.5" y="160" font-size="10" text-anchor="middle" fill="currentColor">推理结果</text>

      <path d="M212 217 H127 l5 -4 m-5 4 l5 4" stroke="#2563eb" fill="none"></path>
      <text x="169.5" y="210" font-size="10" text-anchor="middle" fill="currentColor">任务结果</text>

      <path d="M127 250 H42 l5 -4 m-5 4 l5 4" stroke="#2563eb" fill="none"></path>
      <text x="84.5" y="243" font-size="10" text-anchor="middle" fill="currentColor">HTTP 响应</text>

    <rect x="15" y="65" width="13" height="177" rx="4" fill="#dc2626" fill-opacity=".2"></rect>
    <text x="22" y="155" font-size="10" fill="#dc2626" text-anchor="middle" transform="rotate(-90 22 155)">客户端持续等待</text>
  </svg><div class="d-caption">图1：同步 Agent 请求。客户端必须等待整个任务执行结束。</div></div>
```

这种设计会带来几个工程问题：

- HTTP 请求可能超过网关或客户端的超时时间。
- 长时间任务占用连接和执行资源。
- 服务重启后，未持久化的任务可能丢失。
- 用户重新提交请求时，可能重复执行任务。
- 系统难以统一管理任务优先级、取消和重试。

注意，同步接口并不是不能使用。对于耗时短、结果必须立即返回的任务，同步接口仍然是合理的选择。

### 2.2 引入任务队列之后

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 310" width="100%">
    <defs><marker id="a72" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill="#64748b"></path></marker></defs>

      <rect x="5" y="8" width="110" height="32" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="60" y="28" text-anchor="middle" font-size="11" fill="currentColor">客户端</text>

      <rect x="220" y="8" width="115" height="32" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="277.5" y="28" text-anchor="middle" font-size="11" fill="currentColor">API Server</text>

      <rect x="220" y="100" width="115" height="32" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="277.5" y="120" text-anchor="middle" font-size="11" fill="currentColor">持久化任务队列</text>

      <rect x="5" y="100" width="150" height="32" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="80" y="120" text-anchor="middle" font-size="11" fill="currentColor">任务状态存储</text>

      <rect x="220" y="190" width="115" height="32" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="277.5" y="210" text-anchor="middle" font-size="11" fill="currentColor">Worker</text>

      <rect x="220" y="270" width="115" height="32" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="277.5" y="290" text-anchor="middle" font-size="11" fill="currentColor">Agent Runtime</text>

    <g stroke="#64748b" fill="none" marker-end="url(#a72)">
      <path d="M115 18 H218"></path>
      <path d="M220 32 H117"></path>
      <path d="M277 40 V98"></path>
      <path d="M277 132 V188"></path>
      <path d="M277 222 V268"></path>
      <path d="M220 206 H80 V134"></path>
      <path d="M60 40 V98"></path>
    </g>
    <g font-size="10" fill="currentColor">
      <text x="168" y="12" text-anchor="middle">提交任务</text>
      <text x="168" y="48" text-anchor="middle">返回 task_id</text>
      <text x="285" y="75">入队</text>
      <text x="285" y="165">领取任务</text>
      <text x="285" y="249">执行</text>
      <text x="150" y="198" text-anchor="middle">更新状态与结果</text>
      <text x="67" y="75">查询进度</text>
    </g>
  </svg><div class="d-caption">图2：异步任务架构。任务提交与实际执行被解耦。</div></div>
```

客户端提交任务后，服务端只需要确认任务已被可靠接收，并返回任务 ID。后台 Worker 随后执行 Agent，用户可以通过任务 ID 查询进度。

这里最重要的变化不是让模型推理变快，而是让**任务的生命周期不再依附于某一次 HTTP 请求的生命周期**。

## 三、理解四个容易混淆的概念

| 概念 | 核心含义 |
|---|---|
| 同步 | 调用方等待当前操作完成 |
| 异步 | 调用方不必持续等待操作完成 |
| 并发 | 多个任务在重叠的时间段内推进 |
| 并行 | 多个任务在同一时刻实际执行 |
| 后台任务 | 脱离当前请求处理流程执行的任务 |

### 3.1 async/await 不等于任务队列

Python 中，我们可以编写这样的代码：

```python
async def run_agent():
    result = await call_llm()
    return result
```

当模型请求处于等待状态时，事件循环可以调度其他协程。

但这段代码本身并没有解决任务持久化、服务重启恢复、跨进程调度或重复消费的问题。

| 能力 | async/await | 持久化任务队列 |
|---|---|---|
| 减少 I/O 阻塞 | 支持 | 不是主要目的 |
| 脱离 HTTP 请求执行 | 不一定 | 支持 |
| 服务重启后恢复 | 本身不支持 | 可实现 |
| 跨机器执行 | 本身不支持 | 可实现 |
| 失败重试管理 | 需自行实现 | 通常提供机制 |
| 任务积压管理 | 需自行实现 | 核心能力之一 |

两者并不是替代关系。一个后台 Worker 完全可以使用 async/await 并发调用多个模型或外部工具。

## 四、任务队列的核心组成

```svg
<svg viewBox="0 0 340 215" width="100%">
    <rect x="5" y="12" width="100" height="48" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="55" y="32" text-anchor="middle" font-size="12" fill="currentColor">Producer</text>
    <text x="55" y="47" text-anchor="middle" font-size="10" fill="currentColor">生产者</text>
    <path d="M105 36 H129 l-5 -4 m5 4 l-5 4" stroke="#64748b" fill="none"></path>
    <rect x="130" y="5" width="205" height="62" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".06"></rect>
    <text x="232" y="22" font-size="11" text-anchor="middle" fill="currentColor">任务队列</text>

      <rect x="139" y="30" width="33" height="27" rx="3" stroke="#0d9488" fill="#0d9488" fill-opacity=".12"></rect>
      <text x="155" y="47" font-size="10" text-anchor="middle" fill="currentColor">T1</text>

      <rect x="177" y="30" width="33" height="27" rx="3" stroke="#0d9488" fill="#0d9488" fill-opacity=".12"></rect>
      <text x="193" y="47" font-size="10" text-anchor="middle" fill="currentColor">T2</text>

      <rect x="215" y="30" width="33" height="27" rx="3" stroke="#0d9488" fill="#0d9488" fill-opacity=".12"></rect>
      <text x="231" y="47" font-size="10" text-anchor="middle" fill="currentColor">T3</text>

      <rect x="253" y="30" width="33" height="27" rx="3" stroke="#0d9488" fill="#0d9488" fill-opacity=".12"></rect>
      <text x="269" y="47" font-size="10" text-anchor="middle" fill="currentColor">T4</text>

      <rect x="291" y="30" width="33" height="27" rx="3" stroke="#0d9488" fill="#0d9488" fill-opacity=".12"></rect>
      <text x="307" y="47" font-size="10" text-anchor="middle" fill="currentColor">T5</text>

    <path d="M232 67 V90 H55 V110 M232 90 H170 V110 M232 90 H285 V110" stroke="#64748b" fill="none"></path>

      <rect x="5" y="110" width="100" height="44" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="55" y="128" font-size="11" text-anchor="middle" fill="currentColor">Worker 1</text>
      <text x="55" y="143" font-size="10" text-anchor="middle" fill="currentColor">消费任务</text>
      <path d="M55 154 V176" stroke="#64748b"></path>

      <rect x="120" y="110" width="100" height="44" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="170" y="128" font-size="11" text-anchor="middle" fill="currentColor">Worker 2</text>
      <text x="170" y="143" font-size="10" text-anchor="middle" fill="currentColor">消费任务</text>
      <path d="M170 154 V176" stroke="#64748b"></path>

      <rect x="235" y="110" width="100" height="44" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="285" y="128" font-size="11" text-anchor="middle" fill="currentColor">Worker 3</text>
      <text x="285" y="143" font-size="10" text-anchor="middle" fill="currentColor">消费任务</text>
      <path d="M285 154 V176" stroke="#64748b"></path>

    <rect x="5" y="176" width="330" height="34" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
    <text x="170" y="197" text-anchor="middle" font-size="11" fill="currentColor">任务状态、结果、日志与执行记录</text>
  </svg>
```

Producer（生产者）负责创建任务并提交到队列，例如 API Server。

Queue（队列）负责保存等待执行的任务，并提供相应的任务领取机制。

Consumer / Worker（消费者）负责领取任务，执行 Agent，并更新执行结果。

Result Store（结果存储）负责保存任务状态、执行结果、错误信息等内容。

在实际项目中，队列与结果存储可以是不同的系统，也可以像今天的教学实践一样，共用一个数据库。

## 五、任务状态机

任务队列不能只保存一段待执行的 Prompt，还必须记录任务目前处于什么状态。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 240" width="100%">
    <defs><marker id="state72" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill="#94a3b8"></path></marker></defs>

      <rect x="10" y="10" width="90" height="40" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="55" y="26" text-anchor="middle" font-size="10" font-weight="bold" fill="currentColor">PENDING</text>
      <text x="55" y="41" text-anchor="middle" font-size="10" fill="currentColor">等待执行</text>

      <rect x="125" y="10" width="90" height="40" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="170" y="26" text-anchor="middle" font-size="10" font-weight="bold" fill="currentColor">RUNNING</text>
      <text x="170" y="41" text-anchor="middle" font-size="10" fill="currentColor">正在执行</text>

      <rect x="240" y="10" width="90" height="40" rx="5" stroke="#059669" fill="#059669" fill-opacity=".08"></rect>
      <text x="285" y="26" text-anchor="middle" font-size="10" font-weight="bold" fill="currentColor">SUCCEEDED</text>
      <text x="285" y="41" text-anchor="middle" font-size="10" fill="currentColor">执行成功</text>

      <rect x="125" y="100" width="90" height="40" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="170" y="116" text-anchor="middle" font-size="10" font-weight="bold" fill="currentColor">RETRY</text>
      <text x="170" y="131" text-anchor="middle" font-size="10" fill="currentColor">等待重试</text>

      <rect x="240" y="100" width="90" height="40" rx="5" stroke="#dc2626" fill="#dc2626" fill-opacity=".08"></rect>
      <text x="285" y="116" text-anchor="middle" font-size="10" font-weight="bold" fill="currentColor">FAILED</text>
      <text x="285" y="131" text-anchor="middle" font-size="10" fill="currentColor">最终失败</text>

      <rect x="10" y="190" width="90" height="40" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="55" y="206" text-anchor="middle" font-size="10" font-weight="bold" fill="currentColor">CANCELLED</text>
      <text x="55" y="221" text-anchor="middle" font-size="10" fill="currentColor">已取消</text>

      <rect x="125" y="190" width="90" height="40" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
      <text x="170" y="206" text-anchor="middle" font-size="10" font-weight="bold" fill="currentColor">WAITING</text>
      <text x="170" y="221" text-anchor="middle" font-size="10" fill="currentColor">等待审批</text>

    <g stroke="#94a3b8" fill="none" marker-end="url(#state72)">
      <path d="M100 30 H123"></path>
      <path d="M215 30 H238"></path>
      <path d="M150 50 V98"></path>
      <path d="M125 120 H55 V52"></path>
      <path d="M215 120 H238"></path>
      <path d="M35 50 V188"></path>
      <path d="M215 45 H228 V210 H217"></path>
      <path d="M170 190 V142 H190 V52"></path>
    </g>
  </svg><div class="d-caption">图3：企业 Agent 任务状态机示意。今天的代码实现其中的基础状态。</div></div>
```

对于需要人工审批的 Agent，进入 WAITING 状态后，系统应该保存必要的执行上下文，并释放 Worker 资源。

不应该让一个 Worker 进程一直等待审批人员点击同意。审批完成后，再由新的事件触发任务恢复。

这就是状态持久化与任务队列相互配合的价值。

## 六、任务队列最重要的可靠性机制

### 6.1 ACK：消费确认

假设 Worker 从队列领取了一条任务。

什么时候应该告诉队列，这条任务已经处理完成？

如果领取后立即确认，随后 Worker 崩溃，任务可能丢失。如果任务执行完成后再确认，Worker 又可能在执行成功但尚未确认时崩溃，导致任务被重新执行。

```svg
<svg viewBox="0 0 340 155" width="100%">

      <rect x="5" y="15" width="102" height="36" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="56" y="37" font-size="11" text-anchor="middle" fill="currentColor">领取任务</text>

      <rect x="119" y="15" width="102" height="36" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="170" y="37" font-size="11" text-anchor="middle" fill="currentColor">业务执行</text>

      <rect x="233" y="15" width="102" height="36" rx="5" stroke="#94a3b8" fill="#64748b" fill-opacity=".08"></rect>
      <text x="284" y="37" font-size="11" text-anchor="middle" fill="currentColor">ACK 确认</text>

    <path d="M107 33 H119 M221 33 H233" stroke="#64748b"></path>
    <path d="M226 7 V77" stroke="#dc2626" stroke-dasharray="4 3"></path>
    <text x="226" y="90" text-anchor="middle" font-size="11" fill="#dc2626">危险窗口：执行成功后崩溃</text>
    <rect x="35" y="108" width="270" height="36" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="170" y="130" font-size="11" text-anchor="middle" fill="currentColor">任务可能再次投递，业务操作可能重复</text>
  </svg>
```

这就是为什么使用可靠的消息队列，也不能直接保证业务操作只执行一次。

### 6.2 消息投递语义

| 投递语义 | 含义 | 风险 |
|---|---|---|
| At-most-once | 至多投递一次 | 可能丢失 |
| At-least-once | 至少投递一次 | 可能重复 |
| Exactly-once | 在约定的系统边界内恰好一次 | 依赖特定协议和事务条件 |

企业 Agent 尤其需要注意：即使消息系统提供某种 Exactly-once 保证，也不意味着外部支付、邮件发送、采购下单等操作天然具有端到端的恰好一次语义。

### 6.3 幂等性（Idempotency）

幂等性是指重复执行同一个逻辑操作，不会产生额外的业务效果。

例如，Agent 发起退款申请时，系统为这次退款生成唯一的业务操作标识：

```text
refund:order-10086:request-001
```

如果 Worker 因为网络超时重新执行，退款系统应该能够识别该操作已经处理过，而不是再次退款。

需要区分以下几个标识：

| 标识 | 用途 |
|---|---|
| task_id | 标识一个后台任务 |
| idempotency_key | 识别重复提交的逻辑请求 |
| attempt_id | 标识某一次执行尝试 |
| trace_id | 串联完整调用链 |
| turn_id | 标识 Agent 的某轮执行或交互，具体语义由系统定义 |

同一个任务可能有多次执行尝试，也可能包含多个模型调用和工具调用。因此，不能简单地用一个 ID 替代所有标识。

### 6.4 失败重试与指数退避

如果模型供应商暂时不可用，立即连续重试可能进一步加重系统负载。

指数退避的基本思想是：随着失败次数增加，逐渐延长下一次重试的等待时间。

$$
delay=\min(cap,\ base\times 2^{n-1})
$$

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">指数退避模拟器</div><div class="d-row" style=""><span class="d-label">初始等待时间</span><div style="flex:1;min-width:4px"></div><span style="font-weight:600;">2 秒</span></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">2</span></div><input type="range" class="d-slider-input" min="1" max="10" step="1" value="2" style="--fill:11.11%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">最大重试次数</span><div style="flex:1;min-width:4px"></div><p class="d-p">5 次</p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">5</span></div><input type="range" class="d-slider-input" min="1" max="8" step="1" value="5" style="--fill:57.14%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">单次等待上限</span><div style="flex:1;min-width:4px"></div><p class="d-p">60 秒</p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">60</span></div><input type="range" class="d-slider-input" min="10" max="120" step="10" value="60" style="--fill:45.45%" data-sid="c3" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><div class="d-caption">重试 1</div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:6.25%;height:19px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">2s</span></div><div class="d-row" style="align-items:center;"><div class="d-caption">重试 2</div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:12.5%;height:19px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">4s</span></div><div class="d-row" style="align-items:center;"><div class="d-caption">重试 3</div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:25%;height:19px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">8s</span></div><div class="d-row" style="align-items:center;"><div class="d-caption">重试 4</div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:50%;height:19px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">16s</span></div><div class="d-row" style="align-items:center;"><div class="d-caption">重试 5</div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:100%;height:19px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">32s</span></div><hr class="d-divider"/><div class="d-caption">累计等待时间（不包含任务执行耗时）</div><div class="d-title" style="font-size:1.55em">62 秒</div><div class="d-caption">生产环境通常还需要加入随机抖动 Jitter，避免大量任务同时重试。</div></div>
```

并不是所有错误都应该重试。

| 错误类型 | 处理策略 |
|---|---|
| 网络临时中断 | 有限重试 |
| 模型服务暂时过载 | 退避重试 |
| 参数格式错误 | 修正参数或终止 |
| 用户权限不足 | 拒绝执行 |
| 余额或额度耗尽 | 暂停或终止 |
| 外部写操作结果不明确 | 先核实业务状态，再决定是否重试 |

## 七、企业案例：自动生成经营分析报告

假设公司运营人员要求 Agent 生成一份月度经营分析报告。

整个任务包含读取销售数据、计算指标、查询历史数据、生成分析结论和输出报告。

```svg
<svg viewBox="0 0 340 320" width="100%">

      <rect x="30" y="5" width="280" height="42" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="21" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">运营人员提交报告任务</text>
      <text x="170" y="36" text-anchor="middle" font-size="10" fill="currentColor">返回 task_id</text>
      <path d="M170 47 v11 l-4 -5 m4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <rect x="30" y="58" width="280" height="42" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="170" y="74" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">任务进入持久化队列</text>
      <text x="170" y="89" text-anchor="middle" font-size="10" fill="currentColor">PENDING</text>
      <path d="M170 100 v11 l-4 -5 m4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <rect x="30" y="111" width="280" height="42" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="127" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Worker 领取任务</text>
      <text x="170" y="142" text-anchor="middle" font-size="10" fill="currentColor">RUNNING</text>
      <path d="M170 153 v11 l-4 -5 m4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <rect x="30" y="164" width="280" height="42" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".07"></rect>
      <text x="170" y="180" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">读取数据与计算指标</text>
      <text x="170" y="195" text-anchor="middle" font-size="10" fill="currentColor">只读授权 · SQL · 计算工具</text>
      <path d="M170 206 v11 l-4 -5 m4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <rect x="30" y="217" width="280" height="42" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".07"></rect>
      <text x="170" y="233" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">LLM 生成分析报告</text>
      <text x="170" y="248" text-anchor="middle" font-size="10" fill="currentColor">记录模型用量与 Trace</text>
      <path d="M170 259 v11 l-4 -5 m4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <rect x="30" y="270" width="280" height="42" rx="6" stroke="#059669" fill="#059669" fill-opacity=".07"></rect>
      <text x="170" y="286" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">保存报告并通知用户</text>
      <text x="170" y="301" text-anchor="middle" font-size="10" fill="currentColor">SUCCEEDED</text>

  </svg>
```

Agent 可以读取授权范围内的数据、组织分析步骤、生成报告以及记录任务执行过程。

但 Agent 不应该自行扩大数据访问范围，不应该修改原始经营数据，也不能把模型推测的数字当成真实财务指标。

此外，任务在后台执行时，权限可能已经发生变化。因此，高风险工具调用仍需要在实际执行时进行可信授权检查，而不是只在任务提交时检查一次。

## 八、代码实战：实现持久化任务队列

今天不引入 Celery、Redis 或 RabbitMQ。我们先使用 SQLite 理解任务队列最核心的实现原理。

| 环境 | 要求 |
|---|---|
| Python | 3.11+ |
| 数据库 | SQLite |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| Agent | Mock 实现 |
| 部署方式 | 本地命令行 |

### 8.1 数据库设计

任务表至少需要保存任务 ID、任务内容、状态、执行次数、下次执行时间以及领取任务时的租约。

租约（Lease）是一种有时间限制的任务执行资格。当 Worker 崩溃后，其他 Worker 可以在租约过期时重新领取任务。

今天使用单文件项目，便于观察完整执行流程。

创建 `task_queue.py`：

```python
import sqlite3
import time
import uuid
import sys
from contextlib import closing

DB = "tasks.db"
MAX_ATTEMPTS = 3
LEASE_SECONDS = 30

def connect():
    conn = sqlite3.connect(DB, timeout=5)
    conn.row_factory = sqlite3.Row
    return conn

def init():
    with closing(connect()) as conn, conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                request_key TEXT UNIQUE NOT NULL,
                prompt TEXT NOT NULL,
                status TEXT NOT NULL,
                attempts INTEGER NOT NULL DEFAULT 0,
                available_at REAL NOT NULL,
                lease_until REAL,
                claim_token TEXT,
                result TEXT,
                error TEXT
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_tasks
            ON tasks(status, available_at)
        """)
```

这里的 `request_key` 使用 UNIQUE 约束，避免同一个请求标识创建多个任务。

### 8.2 实现任务提交

继续添加以下代码：

```python
def submit(prompt, request_key):
    with closing(connect()) as conn, conn:
        conn.execute("""
            INSERT INTO tasks (
                id, request_key, prompt,
                status, available_at
            )
            VALUES (?, ?, ?, 'PENDING', ?)
            ON CONFLICT(request_key) DO NOTHING
        """, (
            str(uuid.uuid4()),
            request_key,
            prompt,
            time.time()
        ))

        row = conn.execute("""
            SELECT id, prompt
            FROM tasks
            WHERE request_key = ?
        """, (request_key,)).fetchone()

        if row["prompt"] != prompt:
            raise ValueError(
                "相同请求标识不能对应不同任务"
            )

        return row["id"]
```

这里不采用先查询、再插入的方式判断任务是否重复，而是通过数据库唯一约束处理竞争条件。

即使两个请求同时提交相同的 `request_key`，也只能创建一条对应的任务记录。

### 8.3 实现任务领取

```python
def claim():
    now = time.time()

    with closing(connect()) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")

        # 已耗尽执行次数的过期任务
        conn.execute("""
            UPDATE tasks
            SET status = 'FAILED',
                error = 'Lease expired',
                claim_token = NULL,
                lease_until = NULL
            WHERE status = 'RUNNING'
              AND lease_until <= ?
              AND attempts >= ?
        """, (now, MAX_ATTEMPTS))

        row = conn.execute("""
            SELECT * FROM tasks
            WHERE attempts < ?
              AND (
                (
                    status IN ('PENDING', 'RETRY')
                    AND available_at <= ?
                )
                OR (
                    status = 'RUNNING'
                    AND lease_until <= ?
                )
              )
            ORDER BY available_at, id
            LIMIT 1
        """, (MAX_ATTEMPTS, now, now)).fetchone()

        if row is None:
            return None

        token = str(uuid.uuid4())

        conn.execute("""
            UPDATE tasks
            SET status = 'RUNNING',
                attempts = attempts + 1,
                lease_until = ?,
                claim_token = ?
            WHERE id = ?
        """, (
            now + LEASE_SECONDS,
            token,
            row["id"]
        ))

        return {
            **dict(row),
            "attempts": row["attempts"] + 1,
            "claim_token": token
        }
```

这里有两个非常重要的设计。

第一，`BEGIN IMMEDIATE` 让 SQLite 在事务开始时取得相应的写入锁，避免两个 Worker 在领取过程中同时修改同一个任务。

第二，每次领取任务都会生成新的 `claim_token`。旧 Worker 即使后来恢复，也不能直接覆盖新 Worker 的任务结果。

不过，这种保护只针对任务表的状态更新，并不能阻止旧 Worker 对外部业务系统产生副作用。外部操作仍需要独立的幂等机制。

### 8.4 实现 Mock Agent

```python
def run_agent(prompt, attempt):
    if prompt == "fail":
        raise RuntimeError("模拟持续失败")

    if prompt == "retry" and attempt == 1:
        raise RuntimeError("模拟临时网络故障")

    time.sleep(2)

    return f"报告生成完成：{prompt}"
```

这不是真实的大模型调用，而是用来模拟正常执行、临时失败和持续失败的教学代码。

### 8.5 保存任务执行结果

```python
def finish(task, result=None, error=None):
    if error is None:
        status = "SUCCEEDED"
        available_at = time.time()

    elif task["attempts"] >= MAX_ATTEMPTS:
        status = "FAILED"
        available_at = time.time()

    else:
        status = "RETRY"
        delay = min(
            60,
            2 ** (task["attempts"] - 1)
        )
        available_at = time.time() + delay

    with closing(connect()) as conn, conn:
        cursor = conn.execute("""
            UPDATE tasks
            SET status = ?,
                result = ?,
                error = ?,
                available_at = ?,
                lease_until = NULL,
                claim_token = NULL
            WHERE id = ?
              AND status = 'RUNNING'
              AND claim_token = ?
              AND lease_until > ?
        """, (
            status,
            result,
            error,
            available_at,
            task["id"],
            task["claim_token"],
            time.time()
        ))

        return cursor.rowcount == 1
```

更新任务时，同时检查任务状态、领取标识和租约是否仍然有效。

这样可以降低过期 Worker 覆盖新执行结果的风险。

### 8.6 实现 Worker 和命令行入口

```python
def worker():
    print("Worker started")

    while True:
        task = claim()

        if task is None:
            time.sleep(0.5)
            continue

        print(
            "Running:",
            task["id"],
            "attempt:",
            task["attempts"]
        )

        try:
            result = run_agent(
                task["prompt"],
                task["attempts"]
            )
        except Exception as exc:
            saved = finish(task, error=str(exc))
        else:
            saved = finish(task, result=result)

        print("Result saved:", saved)

def show_tasks():
    with closing(connect()) as conn:
        rows = conn.execute("""
            SELECT id, prompt, status,
                   attempts, result, error
            FROM tasks
        """).fetchall()

        for row in rows:
            print(dict(row))

if __name__ == "__main__":
    init()

    command = sys.argv[1]

    if command == "submit":
        print(submit(sys.argv[2], sys.argv[3]))

    elif command == "worker":
        worker()

    elif command == "status":
        show_tasks()

    else:
        raise ValueError("Unknown command")
```

至此，我们已经具备了一个最小化的持久化任务队列。

## 九、运行与测试

### 9.1 启动 Worker

打开终端 A：

```bash
python3 task_queue.py worker
```

打开终端 B，提交一个正常任务：

```bash
python3 task_queue.py submit "生成月度报告" req-001
```

提交一个需要重试的任务：

```bash
python3 task_queue.py submit retry req-002
```

提交一个持续失败的任务：

```bash
python3 task_queue.py submit fail req-003
```

等待执行后查询任务状态：

```bash
python3 task_queue.py status
```

预期最终状态：

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.5em;color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>生成月度报告</strong></p><div class="d-caption">req-001 · 执行 1 次</div></div><span style="color:#16a34a;font-size:.86em;font-weight:600;">SUCCEEDED</span></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.5em;color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>模拟临时失败</strong></p><div class="d-caption">req-002 · 执行 2 次</div></div><span style="color:#16a34a;font-size:.86em;font-weight:600;">SUCCEEDED</span></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.5em;color:#dc2626;">❌</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>模拟持续失败</strong></p><div class="d-caption">req-003 · 执行 3 次</div></div><span style="color:#dc2626;font-size:.86em;font-weight:600;">FAILED</span></div><div class="d-caption">根据源码逻辑推导的预期结果，并非本次实际运行记录。</div></div>
```

### 9.2 验证重复提交

连续执行两次：

```bash
python3 task_queue.py submit "生成月度报告" req-001
python3 task_queue.py submit "生成月度报告" req-001
```

两次应该返回相同的任务 ID。

再使用相同的请求标识提交不同内容：

```bash
python3 task_queue.py submit "删除报告" req-001
```

预期程序抛出 `ValueError`，而不是悄悄复用旧任务。

### 9.3 验证 Worker 崩溃恢复

将 Mock Agent 中的 `time.sleep(2)` 临时改为 `time.sleep(15)`。

提交一个新任务，在 Worker 领取任务后终止进程，然后重新启动 Worker。

预期租约过期后，任务能够被重新领取。如果执行次数已经耗尽，则进入 FAILED 状态。

这个实验也说明了为什么企业 Agent 需要持久化任务状态，而不是只使用内存中的 Python Queue。

## 十、交互实验：Worker 如何影响任务积压

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Agent 任务队列容量模拟器</div><div class="d-row" style=""><span class="d-label">每分钟新任务</span><div style="flex:1;min-width:4px"></div><p class="d-p">12 个</p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">12</span></div><input type="range" class="d-slider-input" min="1" max="60" step="1" value="12" style="--fill:18.64%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">Worker 数量</span><div style="flex:1;min-width:4px"></div><p class="d-p">2 个</p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">2</span></div><input type="range" class="d-slider-input" min="1" max="16" step="1" value="2" style="--fill:6.67%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">平均任务耗时</span><div style="flex:1;min-width:4px"></div><p class="d-p">15 秒</p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">15</span></div><input type="range" class="d-slider-input" min="5" max="120" step="5" value="15" style="--fill:8.70%" data-sid="c3" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">理论处理能力 / 分钟</div>
      <div class="d-title" style="font-size:1.55em">8.0</div>
    </div><div class="d-grid-item">
      <div class="d-caption">10分钟后预计积压</div>
      <div class="d-title" style="font-size:1.55em">40 个</div>
    </div></div><svg viewBox="0 0 330 170" width="100%">

      <line x1="40" y1="15" x2="315" y2="15" stroke="currentColor" stroke-opacity=".1"></line>
      <text x="33" y="19" font-size="9" text-anchor="end" fill="currentColor">40</text>

      <line x1="40" y1="47" x2="315" y2="47" stroke="currentColor" stroke-opacity=".1"></line>
      <text x="33" y="51" font-size="9" text-anchor="end" fill="currentColor">30</text>

      <line x1="40" y1="79" x2="315" y2="79" stroke="currentColor" stroke-opacity=".1"></line>
      <text x="33" y="83" font-size="9" text-anchor="end" fill="currentColor">20</text>

      <line x1="40" y1="111" x2="315" y2="111" stroke="currentColor" stroke-opacity=".1"></line>
      <text x="33" y="115" font-size="9" text-anchor="end" fill="currentColor">10</text>

      <line x1="40" y1="143" x2="315" y2="143" stroke="currentColor" stroke-opacity=".1"></line>
      <text x="33" y="147" font-size="9" text-anchor="end" fill="currentColor">0</text>

    <path d="M40 143 L40 143 L67.5 130.2 L95 117.4 L122.5 104.6 L150 91.8 L177.5 79 L205 66.2 L232.5 53.400000000000006 L260 40.599999999999994 L287.5 27.799999999999997 L315 15 L315 143 Z" fill="#2563eb" fill-opacity=".09"></path>
    <polyline points="40,143 67.5,130.2 95,117.4 122.5,104.6 150,91.8 177.5,79 205,66.2 232.5,53.400000000000006 260,40.599999999999994 287.5,27.799999999999997 315,15" fill="none" stroke="#2563eb" stroke-width="2.5"></polyline>

      <text x="40" y="160" font-size="10" text-anchor="middle" fill="currentColor">0m</text>

      <text x="95" y="160" font-size="10" text-anchor="middle" fill="currentColor">2m</text>

      <text x="150" y="160" font-size="10" text-anchor="middle" fill="currentColor">4m</text>

      <text x="205" y="160" font-size="10" text-anchor="middle" fill="currentColor">6m</text>

      <text x="260" y="160" font-size="10" text-anchor="middle" fill="currentColor">8m</text>

      <text x="315" y="160" font-size="10" text-anchor="middle" fill="currentColor">10m</text>

  </svg><span style="color:#dc2626;">任务到达速率超过处理能力，队列将持续积压。</span><div class="d-caption">简化的流体容量模型，假设每个 Worker 同时处理一个任务，不考虑任务耗时波动、模型限流、重试及其他资源瓶颈。</div></div>
```

实际企业系统不能只根据 Worker 数量进行扩容。

假设模型供应商只允许每分钟调用100次，而每个 Agent 任务需要调用模型10次，那么模型调用额度本身就可能将系统吞吐量限制在每分钟约10个任务。

盲目增加 Worker，可能导致更多限流错误，而不是更高的吞吐量。

这也是任务队列需要与模型网关、并发控制和资源预算协同工作的原因。

## 十一、生产环境应该如何选型？

| 技术 | 适用场景 | 注意事项 |
|---|---|---|
| Python asyncio.Queue | 单进程协程调度 | 不提供持久化 |
| SQLite 任务表 | 教学、小规模本地系统 | 写入并发有限 |
| Redis Streams | 分布式任务消费 | 需要设计确认与恢复机制 |
| RabbitMQ | 企业消息队列 | 需要处理确认、路由与重复消费 |
| Celery | Python 分布式后台任务 | 需要配置 Broker 等组件 |
| Temporal | 长周期、可恢复的复杂工作流 | 学习和运维成本较高 |

需要特别注意，Celery 是任务执行框架，RabbitMQ 是消息中间件，两者并不属于完全相同的技术类别。

今天的 SQLite 实现也只是教学版本，尚未实现租约续期、人工审批恢复、任务取消、租户隔离、死信队列、完整审计和外部操作幂等性，不应该直接用于生产环境。

## 十二、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">今日作业清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#0d9488;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行任务队列**

      <div class="d-caption">验证正常、临时失败和持续失败三种任务。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证提交幂等性**

      <div class="d-caption">重复提交相同请求，确认只生成一个任务。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证崩溃恢复**

      <div class="d-caption">终止正在运行的 Worker，观察租约过期后的任务恢复。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：启动两个 Worker**

      <div class="d-caption">提交10个任务，观察任务分配及最终状态。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：实现任务取消**

      <div class="d-caption">允许取消尚未被领取的任务。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：实现租约续期**

      <div class="d-caption">防止正常执行的长时间任务因租约过期被重新领取。</div>
    </span></label></div>
```

### 验收标准

| 验收项 | 通过条件 |
|---|---|
| 正常任务 | 一次执行成功 |
| 临时故障 | 第二次执行成功 |
| 持续故障 | 三次执行后进入 FAILED |
| 重复提交 | 相同请求标识只创建一条任务 |
| 请求冲突 | 相同标识、不同内容时拒绝 |
| 崩溃恢复 | 未耗尽次数的任务可重新领取 |
| 并发领取 | 正常租约期间不会被两个 Worker 同时领取 |
| 作业记录 | 保存终端输出并解释测试结果 |

当前作业状态：待提交，未批改。

## 十三、课后自测

提交自测

## 十四、参考资料

以下是本课知识点对应的官方参考资料，供进一步学习。本次未完成在线重新核验，因此不将其标记为2026年12月16日已核实的最新文档。

| 官方资料 | 阅读重点 |
|---|---|
| [Python 3.11 asyncio Queue](https://docs.python.org/3.11/library/asyncio-queue.html) | 协程任务队列 |
| [Python 3.11 sqlite3](https://docs.python.org/3.11/library/sqlite3.html) | 数据库事务与连接管理 |
| [SQLite Transactions](https://www.sqlite.org/lang_transaction.html) | 事务与 BEGIN IMMEDIATE |
| [RabbitMQ Consumer Acknowledgements](https://www.rabbitmq.com/docs/confirms) | 消费确认与可靠投递 |
| [Celery Tasks](https://docs.celeryq.dev/en/stable/userguide/tasks.html) | 任务重试与幂等性 |
| [AWS：Timeouts, retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) | 指数退避与随机抖动 |

本课实践只使用 Python 3.11+ 标准库，没有引入版本变化较快的模型 SDK。
