---
lesson: 20
week: 3
day: 6
title: "失败重试与终止条件：防止 Agent 失控"
duration: "70 分钟"
license: CC-BY-NC-SA-4.0
---
# 第 20 课：失败重试与终止条件：防止 Agent 失控
```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">W3 · Day6｜Agent 核心原理</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计 70 分钟</div></div>
```

```widget
<div class="d-row" style=""><span style="color:var(--d-t2);font-size:.86em;">课程推送进度</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>20 / 84</strong></p></div>
```

上一节课，我们学习了工具注册中心、Schema 和工具执行层。现在，Agent 已经具备了发现工具、选择工具和执行工具的基础能力。

但距离真正能够在企业中使用，还存在一个非常重要的问题：**如何保证 Agent 在遇到异常时，不会无限运行、重复执行或者产生不可控的成本？**

传统软件的异常处理通常围绕确定性的程序逻辑展开，而 Agent 的执行路径还可能受到模型输出的影响。因此，我们不仅需要处理程序异常，还需要约束模型的决策与整个任务的生命周期。

## 一、学习目标

- 理解失败分类、指数退避、随机抖动、超时和幂等性的原理。
- 掌握 Agent 的最大执行步数、重试次数、时间预算、Token 预算和循环检测机制。
- 使用原生 Python 实现一个具有失败重试和终止保护的 Agent 控制器。

| 学习环节 | 建议时间 |
|---|---|
| 基础理论 | 25 分钟 |
| 企业案例 | 10 分钟 |
| 编码实践 | 25 分钟 |
| 作业与自测 | 10 分钟 |

## 二、为什么 Agent 容易陷入无限循环？

假设我们开发了一个企业知识库 Agent，用户要求它查询公司的最新报销制度。

Agent 调用知识库检索工具，但是知识库服务暂时不可用。模型收到错误信息之后，决定再次调用工具。

第二次依然失败，模型又决定尝试一次。

如果系统没有任何限制，这个过程就可能持续下去。

```svg
<svg viewBox="0 0 340 300" width="100%">
    <rect x="90" y="8" width="160" height="38" rx="8" fill="#64748b18" stroke="#94a3b8"></rect>
    <text x="170" y="32" font-size="13" text-anchor="middle" fill="currentColor">用户提交任务</text>
    <path d="M170 46 V65" stroke="currentColor" fill="none"></path>
    <path d="M165 59 L170 65 L175 59" stroke="currentColor" fill="none"></path>
    <rect x="90" y="65" width="160" height="40" rx="8" fill="#2563eb18" stroke="#3b82f6"></rect>
    <text x="170" y="90" font-size="13" text-anchor="middle" fill="currentColor">LLM 决定调用工具</text>
    <path d="M170 105 V125" stroke="currentColor"></path>
    <rect x="90" y="125" width="160" height="40" rx="8" fill="#64748b18" stroke="#94a3b8"></rect>
    <text x="170" y="150" font-size="13" text-anchor="middle" fill="currentColor">知识库检索</text>
    <path d="M170 165 V185" stroke="currentColor"></path>
    <rect x="90" y="185" width="160" height="40" rx="8" fill="#dc262615" stroke="#dc2626"></rect>
    <text x="170" y="210" font-size="13" text-anchor="middle" fill="#dc2626">服务异常：调用失败</text>
    <path d="M250 205 H310 V85 H250" stroke="#dc2626" stroke-width="2" fill="none" stroke-dasharray="5 3"></path>
    <path d="M257 80 L250 85 L257 90" stroke="#dc2626" fill="none"></path>
    <text x="279" y="140" font-size="11" text-anchor="middle" fill="#dc2626">重试</text>
    <path d="M170 225 V247" stroke="#dc2626" stroke-dasharray="4 3"></path>
    <rect x="35" y="247" width="270" height="42" rx="8" fill="#dc262610" stroke="#dc2626"></rect>
    <text x="170" y="264" font-size="12" text-anchor="middle" fill="#dc2626">Token、时间、API 调用不断消耗</text>
    <text x="170" y="279" font-size="10" text-anchor="middle" fill="currentColor">缺少明确的退出条件</text>
  </svg>
```

没有终止保护的 Agent 控制循环

这种问题不一定是模型能力不足造成的。模型可能一直在尝试完成用户的任务，但系统没有告诉它什么时候必须停止，也没有在程序层面强制执行限制。

因此，Agent 系统必须遵循一个重要的设计原则：

**模型可以决定下一步尝试什么，但可信控制层必须决定是否允许继续执行。**

## 三、失败重试的核心原理

### 3.1 并不是所有失败都应该重试

传统开发中，有些开发者会直接捕获所有异常，然后统一重试三次。

对于 Agent 系统，这种做法存在风险。首先应该判断失败的性质。

| 失败类型 | 典型情况 | 处理策略 |
|---|---|---|
| 临时性故障 | HTTP 503、临时网络中断 | 有限重试 |
| 请求限流 | HTTP 429 | 根据限流信息等待后重试 |
| 参数错误 | HTTP 400、Schema 不合法 | 修正参数，不原样重试 |
| 身份认证失败 | HTTP 401 | 检查凭证或刷新认证 |
| 权限不足 | HTTP 403 | 拒绝执行 |
| 业务规则冲突 | 已取消的订单不能发货 | 交由业务逻辑处理 |
| 结果不确定 | 写入请求超时，服务端可能已成功 | 查询执行状态或进行幂等处理 |

这里还需要区分两个不同层面的重试。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <span class="d-icon">🔄</span>
      <strong>技术性重试</strong>
      <div class="d-caption">由程序控制</div>
      工具参数正确，但服务暂时不可用，使用相同请求重新尝试。
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <span class="d-icon">🧠</span>
      <strong>决策性重试</strong>
      <div class="d-caption">由模型参与</div>
      工具选择错误、查询条件不合理，需要根据反馈重新制定行动。
    </div>
  </div></div>
```

技术性重试不一定需要再次调用模型。这样可以减少 Token 消耗，并且让错误处理更加确定。

决策性重试则可能需要模型重新理解错误信息、修改参数或者更换工具。

### 3.2 什么是指数退避？

假设一个服务因为请求量过大而发生故障，此时大量客户端立即重试，可能进一步加重服务压力。

指数退避（Exponential Backoff）就是让每次重试之间的等待时间逐渐增加。

一种常见计算方式为：

$$
d_n=\min(d_{\max},d_0\times 2^{n-1})
$$

其中，$d_0$是初始等待时间，$d_{\max}$是最大等待时间，$n$是重试序号，从1开始。

```chart
{"chartType":"bar","xKey":"retry","series":[{"dataKey":"seconds","label":"等待时间","valueSuffix":" 秒"}],"data":[{"retry":"第1次","seconds":1},{"retry":"第2次","seconds":2},{"retry":"第3次","seconds":4},{"retry":"第4次","seconds":8},{"retry":"第5次","seconds":16},{"retry":"第6次","seconds":16}]}
```

上图假设初始等待时间为1秒，最大等待时间为16秒。

指数退避能够降低持续故障期间的请求频率，给下游服务留下恢复时间。

### 3.3 什么是随机抖动？

如果有100个 Agent 同时发生故障，并且都采用完全相同的指数退避策略，那么它们可能同时等待1秒、同时等待2秒，又同时等待4秒。

请求高峰只是被延后，并没有真正分散。

随机抖动（Jitter）通过引入随机等待时间，使客户端的重试请求错开。

例如 Full Jitter 策略：

$$
d'_n\sim U(0,d_n)
$$

表示从0到当前退避上限之间随机选择等待时间。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><span style="font-size:.86em;font-weight:600;">没有随机抖动</span><svg viewBox="0 0 320 110" width="100%">

      <text x="0" y="17" font-size="10" fill="currentColor">Agent 1</text>
      <line x1="55" x2="310" y1="13" y2="13" stroke="currentColor" opacity=".13"></line>

        <circle cx="65" cy="13" r="4" fill="#dc2626"></circle>

        <circle cx="105" cy="13" r="4" fill="#dc2626"></circle>

        <circle cx="170" cy="13" r="4" fill="#dc2626"></circle>

        <circle cx="285" cy="13" r="4" fill="#dc2626"></circle>

      <text x="0" y="35" font-size="10" fill="currentColor">Agent 2</text>
      <line x1="55" x2="310" y1="31" y2="31" stroke="currentColor" opacity=".13"></line>

        <circle cx="65" cy="31" r="4" fill="#dc2626"></circle>

        <circle cx="105" cy="31" r="4" fill="#dc2626"></circle>

        <circle cx="170" cy="31" r="4" fill="#dc2626"></circle>

        <circle cx="285" cy="31" r="4" fill="#dc2626"></circle>

      <text x="0" y="53" font-size="10" fill="currentColor">Agent 3</text>
      <line x1="55" x2="310" y1="49" y2="49" stroke="currentColor" opacity=".13"></line>

        <circle cx="65" cy="49" r="4" fill="#dc2626"></circle>

        <circle cx="105" cy="49" r="4" fill="#dc2626"></circle>

        <circle cx="170" cy="49" r="4" fill="#dc2626"></circle>

        <circle cx="285" cy="49" r="4" fill="#dc2626"></circle>

      <text x="0" y="71" font-size="10" fill="currentColor">Agent 4</text>
      <line x1="55" x2="310" y1="67" y2="67" stroke="currentColor" opacity=".13"></line>

        <circle cx="65" cy="67" r="4" fill="#dc2626"></circle>

        <circle cx="105" cy="67" r="4" fill="#dc2626"></circle>

        <circle cx="170" cy="67" r="4" fill="#dc2626"></circle>

        <circle cx="285" cy="67" r="4" fill="#dc2626"></circle>

      <text x="0" y="89" font-size="10" fill="currentColor">Agent 5</text>
      <line x1="55" x2="310" y1="85" y2="85" stroke="currentColor" opacity=".13"></line>

        <circle cx="65" cy="85" r="4" fill="#dc2626"></circle>

        <circle cx="105" cy="85" r="4" fill="#dc2626"></circle>

        <circle cx="170" cy="85" r="4" fill="#dc2626"></circle>

        <circle cx="285" cy="85" r="4" fill="#dc2626"></circle>

  </svg><hr class="d-divider"/><span style="font-size:.86em;font-weight:600;">加入随机抖动</span><svg viewBox="0 0 320 110" width="100%">

      <text x="0" y="17" font-size="10" fill="currentColor">Agent 1</text>
      <line x1="55" x2="310" y1="13" y2="13" stroke="currentColor" opacity=".13"></line>

        <circle cx="65" cy="13" r="4" fill="#16a34a"></circle>

        <circle cx="85" cy="13" r="4" fill="#16a34a"></circle>

        <circle cx="141" cy="13" r="4" fill="#16a34a"></circle>

        <circle cx="230" cy="13" r="4" fill="#16a34a"></circle>

      <text x="0" y="35" font-size="10" fill="currentColor">Agent 2</text>
      <line x1="55" x2="310" y1="31" y2="31" stroke="currentColor" opacity=".13"></line>

        <circle cx="65" cy="31" r="4" fill="#16a34a"></circle>

        <circle cx="102" cy="31" r="4" fill="#16a34a"></circle>

        <circle cx="161" cy="31" r="4" fill="#16a34a"></circle>

        <circle cx="270" cy="31" r="4" fill="#16a34a"></circle>

      <text x="0" y="53" font-size="10" fill="currentColor">Agent 3</text>
      <line x1="55" x2="310" y1="49" y2="49" stroke="currentColor" opacity=".13"></line>

        <circle cx="65" cy="49" r="4" fill="#16a34a"></circle>

        <circle cx="79" cy="49" r="4" fill="#16a34a"></circle>

        <circle cx="110" cy="49" r="4" fill="#16a34a"></circle>

        <circle cx="181" cy="49" r="4" fill="#16a34a"></circle>

      <text x="0" y="71" font-size="10" fill="currentColor">Agent 4</text>
      <line x1="55" x2="310" y1="67" y2="67" stroke="currentColor" opacity=".13"></line>

        <circle cx="65" cy="67" r="4" fill="#16a34a"></circle>

        <circle cx="94" cy="67" r="4" fill="#16a34a"></circle>

        <circle cx="149" cy="67" r="4" fill="#16a34a"></circle>

        <circle cx="198" cy="67" r="4" fill="#16a34a"></circle>

      <text x="0" y="89" font-size="10" fill="currentColor">Agent 5</text>
      <line x1="55" x2="310" y1="85" y2="85" stroke="currentColor" opacity=".13"></line>

        <circle cx="65" cy="85" r="4" fill="#16a34a"></circle>

        <circle cx="91" cy="85" r="4" fill="#16a34a"></circle>

        <circle cx="121" cy="85" r="4" fill="#16a34a"></circle>

        <circle cx="246" cy="85" r="4" fill="#16a34a"></circle>

  </svg><div class="d-caption">示意图：横轴表示时间，圆点表示请求。随机抖动有助于分散重试压力。</div></div>
```

对于 HTTP 429 等响应，如果服务端提供有效的 `Retry-After` 信息，还应结合该信息决定等待时间，而不是只依赖自己的退避算法。

### 3.4 交互实验：计算重试时间

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">指数退避计算器</div><div class="d-row" style=""><span class="d-label">最大重试次数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3 次</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">3</span></div><input type="range" class="d-slider-input" min="0" max="8" step="1" value="3" style="--fill:37.50%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">初始等待时间</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>1 秒</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">1</span></div><input type="range" class="d-slider-input" min="0.5" max="5" step="0.5" value="1" style="--fill:11.11%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">等待时间上限</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>8 秒</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">8</span></div><input type="range" class="d-slider-input" min="2" max="30" step="1" value="8" style="--fill:21.43%" data-sid="c3" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">单次请求超时</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>2 秒</strong></p></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">2</span></div><input type="range" class="d-slider-input" min="1" max="10" step="1" value="2" style="--fill:11.11%" data-sid="c4" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">最多请求次数</div>
      <div class="d-title" style="font-size:1.55em">4 次</div>
    </div><div class="d-grid-item">
      <div class="d-caption">理论最长耗时</div>
      <div class="d-title" style="font-size:1.55em">15 秒</div>
    </div></div><div class="d-row" style="align-items:center;"><span style="color:var(--d-t2);font-size:.86em;">重试 1</span><div class="d-box d-col d-bar" style="height:16px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#648bc8;width:12.5%;height:16px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">1 s</span></div><div class="d-row" style="align-items:center;"><span style="color:var(--d-t2);font-size:.86em;">重试 2</span><div class="d-box d-col d-bar" style="height:16px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#648bc8;width:25%;height:16px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">2 s</span></div><div class="d-row" style="align-items:center;"><span style="color:var(--d-t2);font-size:.86em;">重试 3</span><div class="d-box d-col d-bar" style="height:16px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#648bc8;width:50%;height:16px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">4 s</span></div><div class="d-caption">累计等待 7 秒。不考虑随机抖动、提前成功、任务总超时和额外程序开销。</div></div>
```

请注意，最大重试次数为3，并不意味着最多请求3次，而是首次请求加上3次重试，共4次请求。

这是工程实践中常见的边界错误。

## 四、为什么重试必须考虑幂等性？

### 4.1 什么是幂等性？

幂等性（Idempotency）指相同操作重复执行时，其预期业务效果与执行一次相同。

例如，查询订单通常不会改变订单状态，因此在满足权限和成本限制的前提下，可以相对安全地重复查询。

但创建工单、支付、退款等操作就不同了。

假设 Agent 调用创建工单接口，服务端已经成功创建工单，但是返回响应时网络中断。

Agent 看到的结果是超时，而不是创建成功。

如果它直接重试，就可能创建第二张相同的工单。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">没有幂等保护的写入重试</div><svg viewBox="0 0 340 245" width="100%">

      <rect x="8" y="5" width="94" height="30" rx="6" fill="#64748b15" stroke="#94a3b8"></rect>
      <text x="55" y="24" text-anchor="middle" font-size="12" fill="currentColor">Agent</text>
      <line x1="55" x2="55" y1="35" y2="238" stroke="currentColor" opacity=".25" stroke-dasharray="4 4"></line>

      <rect x="123" y="5" width="94" height="30" rx="6" fill="#64748b15" stroke="#94a3b8"></rect>
      <text x="170" y="24" text-anchor="middle" font-size="12" fill="currentColor">工单服务</text>
      <line x1="170" x2="170" y1="35" y2="238" stroke="currentColor" opacity=".25" stroke-dasharray="4 4"></line>

      <rect x="238" y="5" width="94" height="30" rx="6" fill="#64748b15" stroke="#94a3b8"></rect>
      <text x="285" y="24" text-anchor="middle" font-size="12" fill="currentColor">数据库</text>
      <line x1="285" x2="285" y1="35" y2="238" stroke="currentColor" opacity=".25" stroke-dasharray="4 4"></line>

      <line x1="55" x2="170" y1="63" y2="63" stroke="#3b82f6" stroke-width="1.5"></line>
      <path d="M164 59 L170 63 L164 67" stroke="#3b82f6" fill="none"></path>
      <text x="112.5" y="56" font-size="11" text-anchor="middle" fill="currentColor">创建工单</text>

      <line x1="170" x2="285" y1="93" y2="93" stroke="#3b82f6" stroke-width="1.5"></line>
      <path d="M279 89 L285 93 L279 97" stroke="#3b82f6" fill="none"></path>
      <text x="227.5" y="86" font-size="11" text-anchor="middle" fill="currentColor">写入工单 A</text>

      <line x1="170" x2="55" y1="125" y2="125" stroke="#dc2626" stroke-width="1.5"></line>
      <path d="M61 121 L55 125 L61 129" stroke="#dc2626" fill="none"></path>
      <text x="112.5" y="118" font-size="11" text-anchor="middle" fill="#dc2626">响应丢失</text>

      <line x1="55" x2="170" y1="167" y2="167" stroke="#dc2626" stroke-width="1.5"></line>
      <path d="M164 163 L170 167 L164 171" stroke="#dc2626" fill="none"></path>
      <text x="112.5" y="160" font-size="11" text-anchor="middle" fill="#dc2626">再次创建</text>

      <line x1="170" x2="285" y1="198" y2="198" stroke="#dc2626" stroke-width="1.5"></line>
      <path d="M279 194 L285 198 L279 202" stroke="#dc2626" fill="none"></path>
      <text x="227.5" y="191" font-size="11" text-anchor="middle" fill="#dc2626">写入工单 B</text>

    <text x="285" y="225" text-anchor="middle" font-size="11" fill="#dc2626">产生重复工单</text>
  </svg></div>
```

### 4.2 使用幂等键解决重复写入

我们可以为一次逻辑业务操作生成一个唯一标识，例如：

```text
Idempotency-Key: ticket-task-1001
```

第一次执行时，业务服务保存这个标识和执行结果。

后续重试使用相同的标识，服务端发现该操作已经成功，就直接返回之前的结果，而不是再次创建工单。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>创建工单请求</strong></p><div class="d-caption">携带稳定的 Idempotency-Key</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>检查幂等记录</strong></p></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <span class="d-icon" style="color:var(--d-t2);">↓</span>
        <div class="d-caption">不存在</div>
        <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          执行业务操作
          <div class="d-caption">原子保存执行记录</div>
        </div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <span class="d-icon" style="color:var(--d-t2);">↓</span>
        <div class="d-caption">已成功且参数一致</div>
        <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          返回已有结果
          <div class="d-caption">不重复写入</div>
        </div>
      </div>
    </div></div></div>
```

生产环境还需要处理并发请求、相同幂等键但不同参数、执行中状态以及事务一致性。

特别注意：**幂等键应该由可信程序生成，并在同一次逻辑操作的所有重试中保持稳定，而不是让模型每次重新生成。**

## 五、Agent 的终止条件

重试策略只能解决单次调用失败的问题，不能保证整个 Agent 任务一定能够结束。

因此，我们还需要任务级别的预算控制。

### 5.1 五种核心终止保护

| 保护机制 | 示例配置 | 解决的问题 |
|---|---|---|
| 最大执行步数 | 10步 | 防止控制循环无限执行 |
| 单次工具最大重试 | 3次 | 防止持续调用故障服务 |
| 任务总超时 | 60秒 | 防止任务长期占用资源 |
| Token 预算 | 20,000 Token | 限制模型资源消耗 |
| 重复行为检测 | 连续3次无进展 | 防止模型反复执行无效动作 |

以上数值仅用于教学，不是适用于所有企业场景的默认标准。

另外，生产系统通常还需要支持用户取消、管理员强制终止、租户额度限制和等待人工审批等机制。

### 5.2 终止不等于任务失败

Agent 应该具有明确的结束状态，而不是简单地返回一个布尔值。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 235" width="100%">
    <rect x="110" y="5" width="120" height="34" rx="7" fill="#64748b18" stroke="#94a3b8"></rect>
    <text x="170" y="26" font-size="12" text-anchor="middle" fill="currentColor">PENDING</text>
    <path d="M170 39 V62" stroke="currentColor"></path>
    <rect x="110" y="62" width="120" height="38" rx="7" fill="#2563eb18" stroke="#3b82f6"></rect>
    <text x="170" y="86" font-size="12" text-anchor="middle" fill="currentColor">RUNNING</text>
    <path d="M170 100 V120 H43 V140 M170 120 H297 V140 M128 120 V140 M212 120 V140" fill="none" stroke="currentColor" opacity=".65"></path>

      <rect x="3" y="140" width="79" height="50" rx="6" fill="#16a34a" fill-opacity=".09" stroke="#16a34a"></rect>
      <text x="42.5" y="159" font-size="10" text-anchor="middle" fill="#16a34a">SUCCESS</text>
      <text x="42.5" y="176" font-size="11" text-anchor="middle" fill="currentColor">任务完成</text>

      <rect x="88" y="140" width="79" height="50" rx="6" fill="#dc2626" fill-opacity=".09" stroke="#dc2626"></rect>
      <text x="127.5" y="159" font-size="10" text-anchor="middle" fill="#dc2626">FAILED</text>
      <text x="127.5" y="176" font-size="11" text-anchor="middle" fill="currentColor">执行失败</text>

      <rect x="173" y="140" width="79" height="50" rx="6" fill="#d97706" fill-opacity=".09" stroke="#d97706"></rect>
      <text x="212.5" y="159" font-size="10" text-anchor="middle" fill="#d97706">LIMITED</text>
      <text x="212.5" y="176" font-size="11" text-anchor="middle" fill="currentColor">预算耗尽</text>

      <rect x="258" y="140" width="79" height="50" rx="6" fill="#64748b" fill-opacity=".09" stroke="#64748b"></rect>
      <text x="297.5" y="159" font-size="10" text-anchor="middle" fill="#64748b">CANCELLED</text>
      <text x="297.5" y="176" font-size="11" text-anchor="middle" fill="currentColor">主动取消</text>

    <path d="M230 81 H290 V46" fill="none" stroke="#d97706" stroke-dasharray="4 3"></path>
    <rect x="245" y="5" width="90" height="40" rx="6" fill="#d9770610" stroke="#d97706"></rect>
    <text x="290" y="21" font-size="10" text-anchor="middle" fill="currentColor">WAITING</text>
    <text x="290" y="35" font-size="10" text-anchor="middle" fill="currentColor">等待人工审批</text>
    <text x="170" y="218" font-size="11" text-anchor="middle" fill="currentColor">保留任务状态、终止原因与已完成结果</text>
  </svg><div class="d-caption">教学用任务状态模型。WAITING 是可恢复的暂停状态，并非最终终止状态。</div></div>
```

例如，任务因 Token 预算耗尽而停止，但已经成功查询了订单和物流信息。这些中间结果仍然具有价值。

系统可以保存结果并向用户说明哪些工作已经完成、哪些工作尚未完成，而不是丢弃所有信息。

### 5.3 如何检测 Agent 的重复行为？

假设模型连续产生以下工具调用：

```text
search(query="报销制度")
search(query="报销制度")
search(query="报销制度")
```

如果每次返回相同结果，且任务没有取得进展，那么继续执行的价值就很低。

一种简单实现是对工具名称、规范化参数和结果生成指纹，再判断是否连续重复。

但是，仅凭工具名称相同就终止是不合理的。例如分页查询、轮询异步任务状态，都可能需要重复调用同一个工具。

因此，生产环境的循环检测应该结合任务状态变化、结果变化、分页游标和业务进展进行判断。

## 六、企业案例：智能运维 Agent

假设公司需要一个能够自动分析生产故障的运维助手。

用户提出任务：“帮我排查订单服务为什么出现大量 HTTP 500 错误。”

Agent 拥有以下工具：

| 工具 | 用途 | 执行策略 |
|---|---|---|
| query_metrics | 查询监控指标 | 有限重试 |
| search_logs | 检索应用日志 | 有限重试 |
| get_deployment | 查询部署记录 | 有限重试 |
| create_incident | 创建故障工单 | 幂等键保护 |
| restart_service | 重启生产服务 | 严格鉴权及人工审批 |

正常情况下，Agent 查询监控、日志和部署记录，整理故障原因及处理建议。

异常情况下，控制层应该按照下面的流程处理。

```mermaid
flowchart TD
    A[接收故障排查任务] --> B[检查任务预算]
    B --> C{预算是否充足}
    C -->|否| D[保存结果并终止]
    C -->|是| E[模型选择工具]
    E --> F[权限及参数校验]
    F --> G[执行工具]
    G --> H{执行结果}
    H -->|成功| I{任务完成?}
    I -->|是| J[生成故障报告]
    I -->|否| B
    H -->|临时故障| K{允许安全重试?}
    K -->|是| L[退避等待]
    L --> G
    K -->|否| D
    H -->|永久故障| M[记录错误并停止]
```

在这个场景中，Agent 可以自动收集信息和提出故障分析，但不能因为日志中出现某个错误，就擅自重启生产服务。

即使模型认为重启可以解决问题，系统也必须通过可信权限层和人工审批决定是否执行。

## 七、动手实践：实现安全 Agent 控制器

今天不引入任何 Agent 框架，也不需要调用真实模型 API。我们使用 Python 标准库和 Mock 工具模拟任务执行过程。

### 7.1 环境准备

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 外部网络 | 不需要 |
| 真实业务写入 | 无 |

创建项目：

```bash
mkdir day20-agent-controller
cd day20-agent-controller
touch controller.py
touch main.py
touch test_controller.py
```

### 7.2 实现有限重试与预算控制

创建 `controller.py`。

```python
import random
import time
from dataclasses import dataclass
from typing import Callable

class TransientError(Exception):
    """可重试的临时故障。"""

class PermanentError(Exception):
    """不可原样重试的故障。"""

class BudgetExceeded(Exception):
    """任务预算耗尽。"""

@dataclass
class Budget:
    max_steps: int = 10
    max_tokens: int = 20000
    timeout_seconds: float = 30

    steps: int = 0
    tokens: int = 0
    started_at: float = 0

    def __post_init__(self):
        self.started_at = time.monotonic()

    def remaining_time(self):
        return self.timeout_seconds - (
            time.monotonic() - self.started_at
        )

    def check(self):
        if self.remaining_time() <= 0:
            raise BudgetExceeded("TIME_LIMIT")

    def consume(self, tokens: int = 0):
        self.check()

        if tokens < 0:
            raise ValueError("INVALID_TOKEN_COUNT")

        if self.steps >= self.max_steps:
            raise BudgetExceeded("STEP_LIMIT")

        if self.tokens + tokens > self.max_tokens:
            raise BudgetExceeded("TOKEN_LIMIT")

        self.steps += 1
        self.tokens += tokens

def execute_with_retry(
    tool: Callable,
    budget: Budget,
    *,
    max_retries: int = 3,
    base_delay: float = 0.1,
    max_delay: float = 2.0,
    retry_safe: bool = False,
    jitter: bool = True,
):
    if max_retries < 0:
        raise ValueError("INVALID_RETRY_COUNT")

    if base_delay < 0 or max_delay < 0:
        raise ValueError("INVALID_DELAY")

    for attempt in range(max_retries + 1):
        budget.check()

        try:
            result = tool()
            budget.check()
            return result

        except TransientError:
            if not retry_safe:
                raise

            if attempt >= max_retries:
                raise

            delay = min(
                max_delay,
                base_delay * 2 ** attempt
            )

            if jitter:
                delay = random.uniform(0, delay)

            if delay >= budget.remaining_time():
                raise BudgetExceeded("TIME_LIMIT")

            print(
                f"retry={attempt + 1}, "
                f"delay={delay:.3f}s"
            )

            time.sleep(delay)

class LoopGuard:
    def __init__(self, max_repeat: int = 3):
        if max_repeat < 1:
            raise ValueError("INVALID_REPEAT_LIMIT")

        self.max_repeat = max_repeat
        self.last_signature = None
        self.repeat_count = 0

    def observe(self, signature: str):
        if signature == self.last_signature:
            self.repeat_count += 1
        else:
            self.last_signature = signature
            self.repeat_count = 1

        if self.repeat_count >= self.max_repeat:
            raise BudgetExceeded("LOOP_DETECTED")
```

这段代码实现了三个独立的组件。

`Budget` 管理整个任务的时间、执行步数和模拟 Token 消耗。

`execute_with_retry()` 管理单次工具调用的重试。默认情况下不允许自动重试，只有明确声明 `retry_safe=True` 才会对临时异常进行重试。

`LoopGuard` 用于检测连续出现的相同执行结果。

这里有两个重要的工程限制：

第一，`budget.check()` 不能强制中断一个已经阻塞的同步函数。真实 HTTP 请求还必须配置连接和读取超时，并结合可取消的执行机制。

第二，`consume()` 中的 Token 数量在本课是模拟数据。生产环境需要在模型调用前进行预算预留，并在调用后根据实际 usage 数据结算，不能依赖模型自行报告消耗。

### 7.3 模拟一个会发生故障的工具

创建 `main.py`。

```python
from controller import (
    Budget,
    BudgetExceeded,
    TransientError,
    PermanentError,
    LoopGuard,
    execute_with_retry,
)

class MockKnowledgeBase:
    def __init__(self):
        self.calls = 0

    def search(self):
        self.calls += 1

        if self.calls <= 2:
            raise TransientError(
                "Knowledge base unavailable"
            )

        return {
            "document": "员工报销制度",
            "content": "报销申请需经主管审批。"
        }

def run_agent():
    budget = Budget(
        max_steps=5,
        max_tokens=2000,
        timeout_seconds=10
    )

    guard = LoopGuard(max_repeat=3)
    kb = MockKnowledgeBase()

    try:
        # 模拟一次模型决策的资源消耗
        budget.consume(tokens=300)

        result = execute_with_retry(
            kb.search,
            budget,
            max_retries=3,
            retry_safe=True
        )

        guard.observe(str(result))

        return {
            "status": "SUCCESS",
            "result": result,
            "tool_calls": kb.calls,
            "steps": budget.steps,
            "tokens": budget.tokens
        }

    except BudgetExceeded as exc:
        return {
            "status": "LIMITED",
            "reason": str(exc)
        }

    except (TransientError, PermanentError) as exc:
        return {
            "status": "FAILED",
            "reason": str(exc)
        }

if __name__ == "__main__":
    print(run_agent())
```

运行程序：

```bash
python3 main.py
```

预期输出类似：

```text
retry=1, delay=0.063s
retry=2, delay=0.154s
{
  'status': 'SUCCESS',
  'result': {
    'document': '员工报销制度',
    'content': '报销申请需经主管审批。'
  },
  'tool_calls': 3,
  'steps': 1,
  'tokens': 300
}
```

由于使用了随机抖动，每次运行的等待时间可能不同。

注意这个例子中，模型决策只发生了一次，但工具执行了三次。技术性重试没有额外调用模型。

这也是为什么我们需要分别统计模型调用次数、Agent 执行步数和工具请求次数。

本示例只实现了一轮模拟决策，并不是完整的多轮 Agent。下一课的项目会进一步整合控制循环。

### 7.4 编写单元测试

创建 `test_controller.py`。

```python
import unittest

from controller import (
    Budget,
    BudgetExceeded,
    TransientError,
    PermanentError,
    LoopGuard,
    execute_with_retry,
)

class ControllerTest(unittest.TestCase):

    def test_transient_recovery(self):
        calls = []

        def tool():
            calls.append(1)

            if len(calls) < 3:
                raise TransientError("temporary")

            return "ok"

        result = execute_with_retry(
            tool,
            Budget(),
            retry_safe=True,
            base_delay=0
        )

        self.assertEqual(result, "ok")
        self.assertEqual(len(calls), 3)

    def test_retry_limit(self):
        calls = []

        def tool():
            calls.append(1)
            raise TransientError("temporary")

        with self.assertRaises(TransientError):
            execute_with_retry(
                tool,
                Budget(),
                max_retries=2,
                retry_safe=True,
                base_delay=0
            )

        self.assertEqual(len(calls), 3)

    def test_permanent_error(self):
        calls = []

        def tool():
            calls.append(1)
            raise PermanentError("invalid")

        with self.assertRaises(PermanentError):
            execute_with_retry(
                tool,
                Budget(),
                retry_safe=True
            )

        self.assertEqual(len(calls), 1)

    def test_unsafe_operation(self):
        calls = []

        def tool():
            calls.append(1)
            raise TransientError("unknown result")

        with self.assertRaises(TransientError):
            execute_with_retry(tool, Budget())

        self.assertEqual(len(calls), 1)

    def test_step_limit(self):
        budget = Budget(max_steps=2)

        budget.consume()
        budget.consume()

        with self.assertRaisesRegex(
            BudgetExceeded, "STEP_LIMIT"
        ):
            budget.consume()

    def test_token_limit(self):
        budget = Budget(max_tokens=100)

        budget.consume(60)

        with self.assertRaisesRegex(
            BudgetExceeded, "TOKEN_LIMIT"
        ):
            budget.consume(50)

        self.assertEqual(budget.tokens, 60)

    def test_time_limit(self):
        budget = Budget(timeout_seconds=0)

        with self.assertRaisesRegex(
            BudgetExceeded, "TIME_LIMIT"
        ):
            budget.check()

    def test_loop_detection(self):
        guard = LoopGuard(max_repeat=3)

        guard.observe("same")
        guard.observe("same")

        with self.assertRaisesRegex(
            BudgetExceeded, "LOOP_DETECTED"
        ):
            guard.observe("same")

    def test_loop_progress(self):
        guard = LoopGuard(max_repeat=3)

        for signature in ["A", "A", "B", "B"]:
            guard.observe(signature)

if __name__ == "__main__":
    unittest.main()
```

执行测试：

```bash
python3 -m unittest -v
```

预期结果：

```text
Ran 9 tests

OK
```

本次未实际执行上述源码，因此这是预期测试结果，不是已经通过的测试报告。

## 八、进一步理解：企业级 Agent 的保护架构

将今天的知识与之前学习的状态机、工具注册中心、模型调用结合起来，可以得到下面的系统架构。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">具有安全保护的 Agent Runtime</div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>用户 / 企业业务系统</strong></p></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Agent Controller</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">任务状态机</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">最大执行步数</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">Token 预算</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">任务时间预算</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">重复行为检测</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">取消与终止</span>
          </div>
        </div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">🧠</span>
        <strong>LLM Adapter</strong>
        <div class="d-caption">模型决策</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">🔧</span>
        <strong>Tool Registry</strong>
        <div class="d-caption">工具发现</div>
      </div>
    </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box" style="background:var(--d-panel2);border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Tool Executor</div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">参数校验</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">权限控制</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">请求超时</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">有限重试</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">幂等保护</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">人工审批</span>
          </div>
        </div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.25em;">🖥️</span>
          <span style="font-size:.86em;">业务 API</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.25em;">🗄️</span>
          <span style="font-size:.86em;">数据库</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.25em;">🔌</span>
          <span style="font-size:.86em;">外部工具</span>
        </div>
      </div></div><hr class="d-divider"/><div class="d-row" style="flex-wrap:wrap;justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">📈</span><p class="d-p"><strong>横向保障：日志 · Trace · 审计 · 指标监控</strong></p></div></div>
```

这里需要特别关注多层重试叠加的问题。

例如模型 SDK 最多请求3次，Agent 执行层最多请求3次，API 网关又最多请求3次。在特定的嵌套重试结构下，一次逻辑操作可能产生27次底层请求。

所以企业系统不能让每一层都独立、无协调地进行重试，而应该建立明确的重试责任边界，并共享整体任务预算。

## 九、每日作业与验收标准

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">Day20 作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/8</div></div><div class="d-box d-bar" style="background:#88888825;height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行控制器**
      <div class="d-caption">模拟前两次失败、第三次成功，确认工具调用总次数为3。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证最大重试**
      <div class="d-caption">让工具始终抛出临时异常，设置最大重试2次，确认总请求数为3。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证永久故障**
      <div class="d-caption">抛出 PermanentError，确认不会自动重试。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证写入保护**
      <div class="d-caption">retry_safe=False 时，即使发生临时异常，也不得重复执行。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证任务预算**
      <div class="d-caption">分别触发 STEP_LIMIT、TOKEN_LIMIT、TIME_LIMIT。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：完成单元测试**
      <div class="d-caption">9项基础测试全部通过，保留终端输出。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：实现 SQLite 幂等记录**
      <div class="d-caption">相同幂等键重复提交10次，只产生一条业务记录；不同参数使用同一键应被拒绝。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c8" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：增强循环检测**
      <div class="d-caption">检测 A→B→A→B 等周期性循环，同时避免将正常分页识别为死循环。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="- [ ] 必做：运行控制器：模拟前两次失败、第三次成功，确认工具调用总次数为3。
- [ ] 必做：验证最大重试：让工具始终抛出临时异常，设置最大重试2次，确认总请求数为3。
- [ ] 必做：验证永久故障：抛出 PermanentError，确认不会自动重试。
- [ ] 必做：验证写入保护：retry_safe=False 时，即使发生临时异常，也不得重复执行。
- [ ] 必做：验证任务预算：分别触发 STEP_LIMIT、TOKEN_LIMIT、TIME_LIMIT。
- [ ] 必做：完成单元测试：9项基础测试全部通过，保留终端输出。
- [ ] 选做：实现 SQLite 幂等记录：相同幂等键重复提交10次，只产生一条业务记录；不同参数使用同一键应被拒绝。
- [ ] 选做：增强循环检测：检测 A→B→A→B 等周期性循环，同时避免将正常分页识别为死循环。"><span class="d-icon" style="font-size:0.9em;">⧉</span> 复制作业记录</button></div>
```

今天的作业不仅要验证正常情况，还要验证故障情况下系统能否安全退出。提交源码和测试结果之后，再进行正式批改。

## 十、课后自测

提交自测

## 十一、本课知识总结

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#2563eb12;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">可靠的 Agent 执行机制</div></div><svg viewBox="0 0 320 30" width="100%">
    <path d="M160 0 V12 H53 V30 M160 12 V30 M160 12 H267 V30" stroke="currentColor" opacity=".5" fill="none"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **故障恢复**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">失败分类</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">指数退避</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">随机抖动</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **执行安全**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">幂等性</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">请求超时</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">权限审批</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **终止保护**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">任务预算</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">循环检测</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);">
              <span style="font-size:.86em;">主动取消</span>
            </div>

        </div>
      </div></div></div>
```

学习完今天的课程，你应该逐渐认识到，Agent 开发并不是简单地把大模型、Prompt 和工具拼接起来。

一个 Agent 能完成任务，只能说明它具备一定的功能；一个 Agent 能够在失败时安全停止、保留状态、控制成本，并且避免重复产生业务副作用，才具备进一步走向企业生产环境的基础。

## 十二、参考资料

本课使用稳定的 Python 标准库，不涉及特定模型供应商的 SDK 版本。

以下为相关原理的权威参考资料入口，本次未进行在线版本核验。

| 参考资料 | 主要内容 |
|---|---|
| [AWS：Exponential Backoff and Jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/) | 指数退避与随机抖动 |
| [AWS Builders' Library](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) | 超时、重试与服务稳定性 |
| [RFC 9110：HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html) | HTTP 幂等语义与 Retry-After |
| [Python 3.11 time](https://docs.python.org/3.11/library/time.html) | 单调时钟与时间控制 |
| [Python 3.11 unittest](https://docs.python.org/3.11/library/unittest.html) | 单元测试 |

## 参考答案

| 题号 | 答案 | 知识点 |
|---|---|---|
| 1 | C | 首次请求与重试次数的区别 |
| 2 | C | 写入操作的幂等性 |
| 3 | B | 随机抖动与请求压力 |
| 4 | B | 超时与取消机制 |
| 5 | D | 可信控制层的最终控制权 |
