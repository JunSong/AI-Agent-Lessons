---
lesson: 68
week: 10
day: 5
title: "成本与延迟指标：如何衡量 Agent 的运行效率？"
license: CC-BY-NC-SA-4.0
---
# 第 68 课：成本与延迟指标：如何衡量 Agent 的运行效率？
上一课，我们学习了如何通过 Logs、Metrics、Traces 观察 Agent 的执行过程和定位故障。

今天，我们从企业经营和软件工程两个角度，解决一个更实际的问题：**一个能够正常完成任务的 Agent，是否值得投入生产使用？**

假如一个 Agent 每处理一张工单需要花费2元、等待40秒，即使任务准确率达到95%，它也不一定具有商业价值。

企业级 Agent 必须同时考虑质量、成本和效率。

## 一、学习目标

| 学习目标 | 时间 |
|---|---|
| 掌握 Token 成本、任务成本及成功任务成本的计算 | 25分钟 |
| 理解 TTFT、TPOT、吞吐量和延迟分位数 | 20分钟 |
| 使用 Python 实现 Agent 成本与性能评估程序 | 20分钟 |

## 二、企业 Agent 的三个核心衡量维度

```svg
<svg viewBox="0 0 340 245" width="100%">
  <path d="M170 32 L45 210 L295 210 Z" fill="#64748b" fill-opacity=".04" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="5 4"></path>
  <circle cx="170" cy="48" r="43" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></circle>
  <circle cx="65" cy="193" r="43" fill="#0d9488" fill-opacity=".12" stroke="#0d9488"></circle>
  <circle cx="275" cy="193" r="43" fill="#d97706" fill-opacity=".12" stroke="#d97706"></circle>
  <text x="170" y="45" text-anchor="middle" font-size="16" font-weight="bold" fill="#2563eb">质量</text>
  <text x="170" y="62" text-anchor="middle" font-size="10" fill="currentColor">Quality</text>
  <text x="65" y="190" text-anchor="middle" font-size="16" font-weight="bold" fill="#0d9488">成本</text>
  <text x="65" y="207" text-anchor="middle" font-size="10" fill="currentColor">Cost</text>
  <text x="275" y="190" text-anchor="middle" font-size="16" font-weight="bold" fill="#d97706">效率</text>
  <text x="275" y="207" text-anchor="middle" font-size="10" fill="currentColor">Latency</text>
  <rect x="112" y="121" width="116" height="48" rx="8" fill="#64748b" fill-opacity=".1" stroke="#94a3b8"></rect>
  <text x="170" y="141" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">企业级 Agent</text>
  <text x="170" y="157" text-anchor="middle" font-size="10" fill="currentColor">综合优化</text>
</svg>
```

这三个维度经常存在相互制约的关系。

例如，使用更强大的模型可能提高任务成功率，但也可能增加成本；增加 Agent 的反思次数可能改善回答质量，但会增加等待时间；减少上下文长度可以降低成本，却可能导致重要信息丢失。

因此，企业 Agent 的优化目标并不是单纯追求最强模型、最低价格或者最快速度，而是在满足业务质量和安全要求的前提下，优化成本与延迟。

## 三、深入理解 Agent 的成本

### 3.1 大模型 API 是如何计费的？

传统软件服务通常根据服务器配置、运行时间、请求数量等方式计算成本。

大模型 API 则经常根据 Token 使用量计费，并区分输入和输出。

| Token 类型 | 典型内容 |
|---|---|
| Input Token | 系统提示词、用户问题、历史对话 |
| Output Token | 模型生成的内容 |
| Cached Input Token | 命中供应商缓存的输入内容 |
| Reasoning Token | 部分推理模型产生的推理 Token |

不同供应商对缓存、推理 Token 和工具调用的计费规则不同。尤其要注意，推理 Token 可能已经包含在输出 Token 的统计中，不能重复计费。

对于最简单的输入、输出分别计价的模型：

$$
C=\frac{T_{in}P_{in}+T_{out}P_{out}}{10^6}
$$

其中价格单位为每百万 Token 的费用。

### 3.2 为什么输出 Token 通常更贵？

要理解这个问题，需要回顾大模型的两个主要推理阶段。

```widget
<div class="d-box" style=""><svg viewBox="0 0 340 225" width="100%">
    <rect x="10" y="8" width="320" height="95" rx="8" stroke="#2563eb" fill="#2563eb" fill-opacity=".05"></rect>
    <text x="25" y="29" font-size="13" font-weight="bold" fill="#2563eb">阶段一：Prefill（预填充）</text>

      <rect x="25" y="43" width="34" height="29" rx="4" fill="#2563eb" fill-opacity=".16" stroke="#2563eb" stroke-opacity=".4"></rect>
      <text x="42" y="62" font-size="12" text-anchor="middle" fill="currentColor">请</text>

      <rect x="67" y="43" width="34" height="29" rx="4" fill="#2563eb" fill-opacity=".16" stroke="#2563eb" stroke-opacity=".4"></rect>
      <text x="84" y="62" font-size="12" text-anchor="middle" fill="currentColor">帮</text>

      <rect x="109" y="43" width="34" height="29" rx="4" fill="#2563eb" fill-opacity=".16" stroke="#2563eb" stroke-opacity=".4"></rect>
      <text x="126" y="62" font-size="12" text-anchor="middle" fill="currentColor">我</text>

      <rect x="151" y="43" width="34" height="29" rx="4" fill="#2563eb" fill-opacity=".16" stroke="#2563eb" stroke-opacity=".4"></rect>
      <text x="168" y="62" font-size="12" text-anchor="middle" fill="currentColor">查</text>

      <rect x="193" y="43" width="34" height="29" rx="4" fill="#2563eb" fill-opacity=".16" stroke="#2563eb" stroke-opacity=".4"></rect>
      <text x="210" y="62" font-size="12" text-anchor="middle" fill="currentColor">询</text>

      <rect x="235" y="43" width="34" height="29" rx="4" fill="#2563eb" fill-opacity=".16" stroke="#2563eb" stroke-opacity=".4"></rect>
      <text x="252" y="62" font-size="12" text-anchor="middle" fill="currentColor">工</text>

      <rect x="277" y="43" width="34" height="29" rx="4" fill="#2563eb" fill-opacity=".16" stroke="#2563eb" stroke-opacity=".4"></rect>
      <text x="294" y="62" font-size="12" text-anchor="middle" fill="currentColor">单</text>

    <text x="170" y="89" text-anchor="middle" font-size="11" fill="currentColor">对输入序列进行较高程度的并行计算</text>
    <path d="M170 103 V122" stroke="#94a3b8" stroke-width="1.5"></path>
    <rect x="10" y="122" width="320" height="95" rx="8" stroke="#0d9488" fill="#0d9488" fill-opacity=".05"></rect>
    <text x="25" y="143" font-size="13" font-weight="bold" fill="#0d9488">阶段二：Decode（解码）</text>

      <rect x="25" y="157" width="58" height="29" rx="4" fill="#0d9488" fill-opacity=".15" stroke="#0d9488" stroke-opacity=".5"></rect>
      <text x="54" y="176" font-size="12" text-anchor="middle" fill="currentColor">已</text>
      <path d="M83 171 H99 l-4 -4 m4 4 l-4 4" stroke="#0d9488" fill="none"></path>

      <rect x="102" y="157" width="58" height="29" rx="4" fill="#0d9488" fill-opacity=".15" stroke="#0d9488" stroke-opacity=".5"></rect>
      <text x="131" y="176" font-size="12" text-anchor="middle" fill="currentColor">查</text>
      <path d="M160 171 H176 l-4 -4 m4 4 l-4 4" stroke="#0d9488" fill="none"></path>

      <rect x="179" y="157" width="58" height="29" rx="4" fill="#0d9488" fill-opacity=".15" stroke="#0d9488" stroke-opacity=".5"></rect>
      <text x="208" y="176" font-size="12" text-anchor="middle" fill="currentColor">到</text>
      <path d="M237 171 H253 l-4 -4 m4 4 l-4 4" stroke="#0d9488" fill="none"></path>

      <rect x="256" y="157" width="58" height="29" rx="4" fill="#0d9488" fill-opacity=".15" stroke="#0d9488" stroke-opacity=".5"></rect>
      <text x="285" y="176" font-size="12" text-anchor="middle" fill="currentColor">工单</text>

    <text x="170" y="204" text-anchor="middle" font-size="11" fill="currentColor">自回归生成，后续 Token 依赖前面的结果</text>
  </svg><div class="d-caption">示意图中的文字块仅用于解释计算过程，不代表真实分词结果。</div></div>
```

Prefill 阶段能够对已知输入进行较高程度的并行处理，而传统自回归 Decode 阶段存在逐步生成的依赖关系，并且可能受到显存带宽等因素限制。

这也是许多模型输出价格高于输入价格的技术背景之一。不过，最终 API 定价还受到硬件、批处理、缓存、商业策略等因素影响，并不是由计算方式单独决定的。

### 3.3 Token 成本计算实验

以下计算器使用教学假设价格，不代表任何厂商当前报价。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Agent Token 成本计算器</div><div class="d-row" style=""><span class="d-label">单次模型调用输入 Token</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>4,000</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">4000</span></div><input type="range" class="d-slider-input" min="500" max="32000" step="500" value="4000" style="--fill:11.11%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">单次模型调用输出 Token</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>1,000</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">1000</span></div><input type="range" class="d-slider-input" min="100" max="8000" step="100" value="1000" style="--fill:11.39%" data-sid="c2" aria-label="滑块"/></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <span class="d-label">输入价格（元/百万 Token）</span>
      <input class="d-field d-input" type="number" data-sid="c3" value="2" placeholder=""/>
    </div><div class="d-grid-item">
      <span class="d-label">输出价格（元/百万 Token）</span>
      <input class="d-field d-input" type="number" data-sid="c4" value="8" placeholder=""/>
    </div></div><div class="d-row" style=""><span class="d-label">每个任务调用模型次数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3 次</strong></p></div><div class="d-slider-wrap" data-slider="c5"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c5">3</span></div><input type="range" class="d-slider-input" min="1" max="20" step="0.19" value="3" style="--fill:10.53%" data-sid="c5" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">每日任务量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>10,000</strong></p></div><div class="d-slider-wrap" data-slider="c6"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c6">10000</span></div><input type="range" class="d-slider-input" min="1000" max="100000" step="1000" value="10000" style="--fill:9.09%" data-sid="c6" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-row" style=""><div class="d-caption">输入成本占比</div><div style="flex:1;min-width:4px"></div><div class="d-caption">输出成本占比</div></div><div class="d-row" style=""><div class="d-box" style="background:#2563eb;width:50%;"></div><div class="d-box d-col" style="background:#0d9488;flex:1 1 0%;"></div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item"><div class="d-caption">单次模型调用</div><div class="d-title" style="font-size:1.28em">¥0.0160</div></div><div class="d-grid-item"><div class="d-caption">单个 Agent 任务</div><div class="d-title" style="font-size:1.28em">¥0.0480</div></div><div class="d-grid-item"><div class="d-caption">每日模型费用</div><div class="d-title" style="font-size:1.28em">¥480</div></div><div class="d-grid-item"><div class="d-caption">每月模型费用（30天）</div><div class="d-title" style="font-size:1.28em">¥14,400</div></div></div><div class="d-caption">假设每次模型调用消耗相同，不包含缓存折扣、工具、基础设施及人工成本。</div></div>
```

建议你亲自调整调用次数和输入 Token 数量，观察月度费用的变化。

你会发现，Agent 控制循环的设计，对最终运营成本具有非常直接的影响。

## 四、为什么 Agent 成本不能只看单次模型调用？

普通聊天应用可能只需要调用一次模型，但 Agent 通常需要多次调用。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>用户提出任务</strong></p><div class="d-caption">查询上个月的销售异常</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>LLM：分析任务</strong></p><div class="d-caption">输入 2,000 / 输出 200 Token</div></div><span style="font-weight:600;font-variant-numeric:tabular-nums;">¥0.0056</span></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>工具：查询数据库</strong></p><div class="d-caption">执行只读 SQL</div></div><span style="font-weight:600;font-variant-numeric:tabular-nums;">¥0.0020</span></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>LLM：分析查询结果</strong></p><div class="d-caption">输入 6,000 / 输出 500 Token</div></div><span style="font-weight:600;font-variant-numeric:tabular-nums;">¥0.0160</span></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>工具：查询历史报表</strong></p><div class="d-caption">读取业务数据</div></div><span style="font-weight:600;font-variant-numeric:tabular-nums;">¥0.0020</span></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="background:var(--d-panel2);border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>LLM：生成最终报告</strong></p><div class="d-caption">输入 9,000 / 输出 1,000 Token</div></div><span style="font-weight:600;font-variant-numeric:tabular-nums;">¥0.0260</span></div><hr class="d-divider"/><div class="d-row" style=""><span style="font-weight:600;">单任务直接调用成本</span><div style="flex:1;min-width:4px"></div><div class="d-title" style="font-size:1.28em">¥0.0516</div></div><div class="d-caption">使用前述教学价格及假设工具费用计算。</div></div>
```

注意第二次、第三次模型调用的输入越来越长。

这是因为 Agent 可能将此前的消息、工具结果和任务状态重新传递给模型。

如果每轮都增加固定长度的上下文，并且完整重传历史信息，那么累计输入 Token 可能近似呈二次增长。

假设每轮新增1000 Token，初始上下文为2000 Token：

```chart
{"chartType":"line","xKey":"round","series":[{"dataKey":"single","label":"当前轮输入 Token"},{"dataKey":"total","label":"累计输入 Token"}],"data":[{"round":"1","single":2000,"total":2000},{"round":"2","single":3000,"total":5000},{"round":"3","single":4000,"total":9000},{"round":"4","single":5000,"total":14000},{"round":"5","single":6000,"total":20000},{"round":"6","single":7000,"total":27000},{"round":"7","single":8000,"total":35000},{"round":"8","single":9000,"total":44000},{"round":"9","single":10000,"total":54000},{"round":"10","single":11000,"total":65000}]}
```

第10轮虽然只输入了11000 Token，但整个任务已经累计输入65000 Token。

这解释了为什么企业 Agent 需要限制循环次数、控制工具返回内容、压缩上下文，以及合理利用缓存。

## 五、比单任务成本更重要的指标

### 5.1 Cost per Successful Task

即每个成功任务的平均成本。

$$
C_{success}=\frac{\text{所有任务的总成本}}{\text{成功任务数量}}
$$

为什么要把失败任务的费用也算进去？

因为即使 Agent 没有完成任务，企业仍然可能已经支付了模型调用和工具执行的费用。

来看两个模型方案。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">模型方案经济性对比实验</div><div class="d-caption">假设两个方案分别执行10000个相同任务。</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <strong>方案 A：低价模型</strong>

      <span class="d-label">平均任务成本（元）</span>
      <input class="d-field d-input" type="number" data-sid="c1" value="0.04" placeholder=""/>
      <div class="d-row" style=""><div class="d-caption">成功率</div><div style="flex:1;min-width:4px"></div>**60%**</div>
      <div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">60</span></div><input type="range" class="d-slider-input" min="10" max="100" step="0.9" value="60" style="--fill:55.56%" data-sid="c2" aria-label="滑块"/></div>
    </div><div class="d-grid-item">
      <strong>方案 B：高价模型</strong>

      <span class="d-label">平均任务成本（元）</span>
      <input class="d-field d-input" type="number" data-sid="c3" value="0.06" placeholder=""/>
      <div class="d-row" style=""><div class="d-caption">成功率</div><div style="flex:1;min-width:4px"></div>**95%**</div>
      <div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">95</span></div><input type="range" class="d-slider-input" min="10" max="100" step="0.9" value="95" style="--fill:94.44%" data-sid="c4" aria-label="滑块"/></div>
    </div></div><hr class="d-divider"/><table class="d-table"><tr><td><p class="d-p">指标</p></td><td><p class="d-p">方案 A</p></td><td><p class="d-p">方案 B</p></td></tr><tr><td><p class="d-p">总费用</p></td><td><p class="d-p">¥400</p></td><td><p class="d-p">¥600</p></td></tr><tr><td><p class="d-p">成功任务</p></td><td><p class="d-p">6000</p></td><td><p class="d-p">9500</p></td></tr><tr><td><p class="d-p">成功任务成本</p></td><td><p class="d-p">¥0.0667</p></td><td><p class="d-p">¥0.0632</p></td></tr></table><div class="d-row" style=""><span style="font-size:.86em;">方案 A</span><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#2563eb;width:100%;height:20px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">¥0.0667</span></div><div class="d-row" style=""><span style="font-size:.86em;">方案 B</span><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:94.73684210526316%;height:20px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">¥0.0632</span></div><p class="d-p"><strong>方案 B 的成功任务成本更低。</strong></p><div class="d-caption">最终模型选型仍需满足安全、准确率、延迟和业务验收要求。</div></div>
```

这就是为什么不能仅仅根据模型 API 的价格表进行企业模型选型。

### 5.2 企业 Agent 的完整成本结构

| 成本类别 | 示例 |
|---|---|
| 模型成本 | LLM、Embedding、Reranker |
| 工具成本 | 搜索 API、OCR、第三方接口 |
| 基础设施成本 | CPU、GPU、数据库、存储 |
| 人工成本 | 审批、复核、异常处理 |
| 研发运维成本 | 开发、测试、监控、维护 |
| 失败处理成本 | 重试、人工接管、业务返工 |

自部署开源模型没有按 Token 支付给外部供应商的费用，并不意味着它没有推理成本。

企业仍然需要承担硬件折旧、电费、运维以及算力闲置等成本。

## 六、深入理解延迟指标

### 6.1 TTFT：首 Token 延迟

Time To First Token，表示客户端发出模型请求后，到收到首个符合测量定义的生成 Token 或内容块之间的时间。

### 6.2 TPOT：每输出 Token 平均耗时

Time Per Output Token，用于描述首 Token 之后的生成速度。

### 6.3 E2E Latency：端到端延迟

从任务开始到任务完成所经历的总时间。

```svg
<svg viewBox="0 0 340 205" width="100%">
    <text x="15" y="17" font-size="11" font-weight="bold" fill="currentColor">单次模型流式请求</text>
    <line x1="20" x2="320" y1="85" y2="85" stroke="#94a3b8" stroke-width="1.5"></line>

      <line x1="20" x2="20" y1="35" y2="155" stroke="#94a3b8" stroke-dasharray="3 3"></line>
      <text x="20" y="30" text-anchor="start" font-size="10" fill="currentColor">发送请求</text>

      <line x1="110" x2="110" y1="35" y2="155" stroke="#94a3b8" stroke-dasharray="3 3"></line>
      <text x="110" y="30" text-anchor="middle" font-size="10" fill="currentColor">首 Token</text>

      <line x1="320" x2="320" y1="35" y2="155" stroke="#94a3b8" stroke-dasharray="3 3"></line>
      <text x="320" y="30" text-anchor="end" font-size="10" fill="currentColor">最后 Token</text>

    <rect x="20" y="65" width="90" height="20" rx="3" fill="#d97706" fill-opacity=".75"></rect>
    <text x="65" y="59" text-anchor="middle" font-size="10" fill="#d97706">TTFT</text>

      <circle cx="110" cy="85" r="4" fill="#2563eb"></circle>

      <circle cx="133.3" cy="85" r="4" fill="#2563eb"></circle>

      <circle cx="156.6" cy="85" r="4" fill="#2563eb"></circle>

      <circle cx="179.9" cy="85" r="4" fill="#2563eb"></circle>

      <circle cx="203.2" cy="85" r="4" fill="#2563eb"></circle>

      <circle cx="226.5" cy="85" r="4" fill="#2563eb"></circle>

      <circle cx="249.8" cy="85" r="4" fill="#2563eb"></circle>

      <circle cx="273.1" cy="85" r="4" fill="#2563eb"></circle>

      <circle cx="296.4" cy="85" r="4" fill="#2563eb"></circle>

      <circle cx="319.70000000000005" cy="85" r="4" fill="#2563eb"></circle>

    <path d="M110 102 V110 H133 V102" stroke="#2563eb" fill="none"></path>
    <text x="122" y="124" text-anchor="middle" font-size="10" fill="#2563eb">Token 间隔</text>
    <path d="M20 137 V145 H320 V137" stroke="#0d9488" stroke-width="1.5" fill="none"></path>
    <text x="170" y="160" text-anchor="middle" font-size="12" font-weight="bold" fill="#0d9488">端到端延迟</text>
    <text x="170" y="185" text-anchor="middle" font-size="10" fill="currentColor">排队 + 网络 + 输入处理 + 输出生成</text>
  </svg>
```

根据 NVIDIA AIPerf 的官方指标文档，客户端测量的 TTFT 可能包含网络传输、服务端排队、Prompt 处理以及首 Token 生成等时间。实际测量还需要区分推理内容与最终可见回答。

### 6.4 延迟计算实验

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">LLM 流式响应延迟模拟器</div><div class="d-row" style=""><span class="d-label">首 Token 延迟（TTFT）</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>500 ms</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">500</span></div><input type="range" class="d-slider-input" min="100" max="3000" step="100" value="500" style="--fill:13.79%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">输出 Token 数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>300</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">300</span></div><input type="range" class="d-slider-input" min="50" max="2000" step="50" value="300" style="--fill:12.82%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">平均 Token 生成间隔</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>20 ms</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">20</span></div><input type="range" class="d-slider-input" min="5" max="100" step="5" value="20" style="--fill:15.79%" data-sid="c3" aria-label="滑块"/></div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box" style="background:#d97706;width:7.716049382716049%;"></div><div class="d-box d-col" style="background:#2563eb;flex:1 1 0%;"></div></div><div class="d-row" style="flex-wrap:wrap;"><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#d97706;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">首 Token 等待</div></div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#2563eb;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">后续生成</div></div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item"><div class="d-caption">用户开始收到内容</div><div class="d-title" style="font-size:1.28em">0.50 秒</div></div><div class="d-grid-item"><div class="d-caption">完整输出耗时</div><div class="d-title" style="font-size:1.28em">6.48 秒</div></div><div class="d-grid-item"><div class="d-caption">后续生成速度</div><div class="d-title" style="font-size:1.28em">50.0</div><div class="d-caption">Token / 秒</div></div><div class="d-grid-item"><div class="d-caption">首 Token 后生成耗时</div><div class="d-title" style="font-size:1.28em">5.98 秒</div></div></div><div class="d-caption">简化模型：假设每个内容块恰好包含一个 Token，生成间隔固定，不考虑额外结束开销。</div></div>
```

对应的简化公式为：

$$
T_{total}\approx TTFT+(N-1)\times TPOT
$$

流式输出能够让用户更早看到结果，但并不意味着模型一定更快完成整个任务。

## 七、为什么企业系统不能只看平均延迟？

假设一个 Agent 处理了100个请求，其中95个请求耗时1秒，另外5个请求耗时20秒。

平均延迟为：

$$
\frac{95\times1+5\times20}{100}=1.95s
$$

看起来平均响应时间还不错。

但是，那5个等待20秒的用户可能已经关闭页面了。

平均延迟掩盖的长尾问题

```svg
<svg viewBox="0 0 330 166" width="100%">

      <rect x="15" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="30" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="45" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="60" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="75" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="90" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="105" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="120" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="135" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="150" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="165" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="180" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="195" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="210" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="225" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="240" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="255" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="270" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="285" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="300" y="10" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="15" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="30" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="45" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="60" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="75" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="90" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="105" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="120" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="135" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="150" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="165" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="180" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="195" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="210" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="225" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="240" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="255" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="270" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="285" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="300" y="30" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="15" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="30" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="45" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="60" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="75" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="90" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="105" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="120" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="135" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="150" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="165" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="180" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="195" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="210" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="225" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="240" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="255" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="270" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="285" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="300" y="50" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="15" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="30" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="45" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="60" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="75" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="90" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="105" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="120" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="135" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="150" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="165" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="180" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="195" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="210" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="225" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="240" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="255" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="270" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="285" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="300" y="70" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="15" y="90" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="30" y="90" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="45" y="90" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="60" y="90" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="75" y="90" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="90" y="90" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="105" y="90" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="120" y="90" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="135" y="90" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="150" y="90" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="165" y="90" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="180" y="90" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="195" y="90" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="210" y="90" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="225" y="90" width="11" height="15" rx="2" fill="#0d9488" fill-opacity=".85"></rect>

      <rect x="240" y="90" width="11" height="15" rx="2" fill="#dc2626" fill-opacity=".85"></rect>

      <rect x="255" y="90" width="11" height="15" rx="2" fill="#dc2626" fill-opacity=".85"></rect>

      <rect x="270" y="90" width="11" height="15" rx="2" fill="#dc2626" fill-opacity=".85"></rect>

      <rect x="285" y="90" width="11" height="15" rx="2" fill="#dc2626" fill-opacity=".85"></rect>

      <rect x="300" y="90" width="11" height="15" rx="2" fill="#dc2626" fill-opacity=".85"></rect>

    <rect x="15" y="125" width="10" height="10" rx="2" fill="#0d9488"></rect>
    <text x="31" y="134" font-size="11" fill="currentColor">95个请求：1秒</text>
    <rect x="170" y="125" width="10" height="10" rx="2" fill="#dc2626"></rect>
    <text x="186" y="134" font-size="11" fill="currentColor">5个请求：20秒</text>
  </svg>
```

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item"><div class="d-caption">平均延迟</div><div class="d-title" style="font-size:1.28em">1.95 s</div></div><div class="d-grid-item"><div class="d-caption">P50</div><div class="d-title" style="font-size:1.28em">1 s</div></div><div class="d-grid-item"><div class="d-caption">P95</div><div class="d-title" style="font-size:1.28em">1 s</div></div><div class="d-grid-item"><div class="d-caption">P99</div><div class="d-title" style="font-size:1.28em">20 s</div></div></div>
```

采用最近秩法计算分位数。

### 7.1 什么是 P50、P95、P99？

| 指标 | 含义 |
|---|---|
| P50 | 约50%的请求在该时间内完成 |
| P90 | 约90%的请求在该时间内完成 |
| P95 | 约95%的请求在该时间内完成 |
| P99 | 约99%的请求在该时间内完成 |

以最近秩法为例，将所有请求的耗时从小到大排序：

$$
P_p=x_{\lceil pN\rceil}
$$

其中 $p$为0到1之间的分位比例，排序位置从1开始。

不同统计工具可能使用不同的插值算法，因此企业内部应统一分位数计算口径。

### 7.2 为什么不能平均各个服务器的 P95？

假设服务器 A 处理100个请求，服务器 B 处理10000个请求。

直接平均两台服务器的 P95，既忽略了样本量差异，也无法恢复原始延迟分布。

生产系统通常需要通过原始观测值或可聚合的 Histogram 数据，计算整体分位数。

## 八、吞吐量与并发量

延迟衡量的是单个任务需要多长时间，吞吐量衡量的是整个系统单位时间能够完成多少工作。

| 指标 | 单位 | 含义 |
|---|---|---|
| Request Throughput | 请求/秒 | 单位时间完成的请求 |
| Token Throughput | Token/秒 | 单位时间生成的 Token |
| Concurrency | 请求数 | 同时处于处理中的请求 |
| Per-user Throughput | Token/秒/用户 | 单个用户感受到的生成速度 |

假设每个任务平均耗时2秒，系统同时维持10个在途任务。

在稳定运行的理想条件下，可以使用 Little's Law 理解三者之间的关系：

$$
L=\lambda W
$$

即平均在途任务数等于平均吞吐量乘以平均停留时间。

此时估算吞吐量为5个任务/秒。

但增加并发并不一定能线性提高吞吐量。模型服务达到容量上限后，排队时间可能显著增加。

```chart
{"chartType":"line","xKey":"concurrency","series":[{"dataKey":"throughput","label":"任务吞吐量","valueSuffix":" req/s"}],"data":[{"concurrency":"1","throughput":0.5},{"concurrency":"5","throughput":2.5},{"concurrency":"10","throughput":5},{"concurrency":"20","throughput":8.5},{"concurrency":"40","throughput":10},{"concurrency":"80","throughput":10.2}]}
```

```chart
{"chartType":"line","xKey":"concurrency","series":[{"dataKey":"latency","label":"平均端到端延迟","valueSuffix":" s"}],"data":[{"concurrency":"1","latency":2},{"concurrency":"5","latency":2},{"concurrency":"10","latency":2},{"concurrency":"20","latency":2.35},{"concurrency":"40","latency":4},{"concurrency":"80","latency":7.84}]}
```

以上为用于解释容量饱和现象的模拟数据，不是实际模型压测结果。

## 九、企业案例：设计大模型网关的成本管理模块

结合你之前研究的大模型网关、Token 额度管理和 turnId 计费标识设计，我们可以把今天的知识直接应用到真实工程中。

```svg
<svg viewBox="0 0 340 370" width="100%">

      <rect x="35" y="5" width="270" height="49" rx="6" stroke="#94a3b8" fill="#64748b" fill-opacity=".07"></rect>
      <text x="170" y="25" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">企业 Agent / 定时任务</text>
      <text x="170" y="41" text-anchor="middle" font-size="10" fill="currentColor">task_id · turn_id</text>
      <path d="M170 54 V70 l-4 -4 m4 4 l4 -4" stroke="#94a3b8" fill="none"></path>

      <rect x="35" y="70" width="270" height="49" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".07"></rect>
      <text x="170" y="90" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Model Gateway</text>
      <text x="170" y="106" text-anchor="middle" font-size="10" fill="currentColor">身份认证 · 额度检查 · 模型路由</text>
      <path d="M170 119 V135 l-4 -4 m4 4 l4 -4" stroke="#94a3b8" fill="none"></path>

      <rect x="35" y="135" width="270" height="49" rx="6" stroke="#94a3b8" fill="#64748b" fill-opacity=".07"></rect>
      <text x="170" y="155" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">模型供应商</text>
      <text x="170" y="171" text-anchor="middle" font-size="10" fill="currentColor">实际调用 · 返回 Usage</text>
      <path d="M170 184 V200 l-4 -4 m4 4 l4 -4" stroke="#94a3b8" fill="none"></path>

      <rect x="35" y="200" width="270" height="49" rx="6" stroke="#94a3b8" fill="#64748b" fill-opacity=".07"></rect>
      <text x="170" y="220" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Usage Accounting</text>
      <text x="170" y="236" text-anchor="middle" font-size="10" fill="currentColor">幂等记录 · Token 归集 · 价格快照</text>

    <path d="M170 249 V268 H85 V285 M170 268 H255 V285" stroke="#94a3b8" fill="none"></path>
    <rect x="5" y="285" width="160" height="68" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
    <text x="85" y="306" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Token 额度账本</text>
    <text x="85" y="324" font-size="10" text-anchor="middle" fill="currentColor">按用户 / 租户 / 月份</text>
    <text x="85" y="339" font-size="10" text-anchor="middle" fill="currentColor">聚合实际 Token 消耗</text>
    <rect x="175" y="285" width="160" height="68" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="255" y="306" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">货币成本账本</text>
    <text x="255" y="324" font-size="10" text-anchor="middle" fill="currentColor">按模型 / 价格 / 任务</text>
    <text x="255" y="339" font-size="10" text-anchor="middle" fill="currentColor">聚合实际运营费用</text>
  </svg>
```

这里有一个重要的架构设计：**Token 额度账本和货币成本账本应该在逻辑上分离。**

假设两个模型分别消耗100万 Token，但它们的单价相差10倍。

| 项目 | 模型 A | 模型 B |
|---|---|---|
| 实际消耗 Token | 100万 | 100万 |
| 假设综合单价 | 2元/百万 | 20元/百万 |
| 用户额度扣减 | 100万 Token | 100万 Token |
| 企业实际模型费用 | 2元 | 20元 |

按照统一 Token 额度的设计，两个用户消耗的额度可以相同，但企业承担的货币成本不同。

因此，网关可以维护统一的 Usage 事件，再分别投影到额度统计和成本统计中。

建议 Usage 事件包含以下字段：

```json
{
  "usage_event_id": "usage_001",
  "task_id": "task_001",
  "turn_id": "turn_001",
  "model_call_id": "call_003",
  "tenant_id": "tenant_001",
  "model": "example-model",
  "input_tokens": 4000,
  "output_tokens": 1000,
  "price_version": "example-v1",
  "currency": "CNY",
  "cost": "0.016",
  "latency_ms": 2300,
  "status": "success"
}
```

其中，`turn_id` 可以用于归集一次对话轮次中的多次模型调用，而 `model_call_id` 或其他稳定的计费事件标识用于区分具体调用。

不能仅使用 `turn_id` 对所有模型调用去重，否则同一轮次中的多次合法调用可能被错误合并。

这部分是教学架构建议，并非对你当前 SuperAgent 仓库实现的代码审查。

## 十、代码实践：实现 Agent 成本与性能评估器

```widget
<div class="d-row" style="flex-wrap:wrap;"><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">💻</span> Python 3.11+</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">📦</span> 标准库</span><span style="color:var(--d-t2);font-size:.86em;"><span class="d-icon">🔑</span> 无需 API Key</span></div>
```

本课先使用 Mock 数据实现统计逻辑，不引入真实模型 SDK，避免把学习重点放在接口配置上。

### 10.1 项目结构

```text
day68/
├── metrics_demo.py
└── test_metrics.py
```

### 10.2 实现核心统计模块

创建 `metrics_demo.py`：

```python
from dataclasses import dataclass
from decimal import Decimal
from math import ceil
from statistics import mean

@dataclass
class ModelCall:
    input_tokens: int
    output_tokens: int
    input_price: Decimal
    output_price: Decimal

    def cost(self) -> Decimal:
        return (
            self.input_tokens * self.input_price
            + self.output_tokens * self.output_price
        ) / Decimal("1000000")

@dataclass
class Task:
    task_id: str
    success: bool
    latency_ms: float
    calls: list[ModelCall]

    def cost(self) -> Decimal:
        return sum(
            (call.cost() for call in self.calls),
            Decimal("0")
        )

def percentile(values, p):
    if not values or not 0 < p <= 1:
        raise ValueError("Invalid percentile input")

    ordered = sorted(values)
    index = ceil(len(ordered) * p) - 1
    return ordered[index]

def summarize(tasks):
    if not tasks:
        raise ValueError("No tasks")

    total_cost = sum(
        (task.cost() for task in tasks),
        Decimal("0")
    )

    successes = sum(t.success for t in tasks)
    latencies = [t.latency_ms for t in tasks]

    return {
        "task_count": len(tasks),
        "success_rate": successes / len(tasks),
        "total_cost": total_cost,
        "cost_per_task": total_cost / len(tasks),
        "cost_per_success": (
            total_cost / successes
            if successes else None
        ),
        "avg_latency_ms": mean(latencies),
        "p50_ms": percentile(latencies, 0.50),
        "p95_ms": percentile(latencies, 0.95),
        "p99_ms": percentile(latencies, 0.99),
    }
```

这里有三个值得注意的设计。

第一，使用 `Decimal` 计算货币金额，避免二进制浮点数给财务统计带来不必要的精度误差。

第二，将模型调用与业务任务分离。一个任务可以包含多个模型调用，并且每次调用可以使用不同的模型价格。

第三，失败任务也参与成本和延迟统计。当没有任何成功任务时，成功任务成本返回 `None`，而不是错误地返回0元。

### 10.3 构造模拟任务

继续在 `metrics_demo.py` 中添加：

```python
def mock_call():
    return ModelCall(
        input_tokens=4000,
        output_tokens=1000,
        input_price=Decimal("2"),
        output_price=Decimal("8"),
    )

def mock_tasks():
    return [
        Task(
            task_id=f"task_{i:03d}",
            success=i < 90,
            latency_ms=1000 if i < 95 else 20000,
            calls=[mock_call(), mock_call()],
        )
        for i in range(100)
    ]

if __name__ == "__main__":
    result = summarize(mock_tasks())

    for key, value in result.items():
        print(f"{key}: {value}")
```

运行：

```bash
python3 metrics_demo.py
```

预期输出：

```text
task_count: 100
success_rate: 0.9
total_cost: 3.200
cost_per_task: 0.032
cost_per_success: 0.03555555555555555555555555556
avg_latency_ms: 1950
p50_ms: 1000
p95_ms: 1000
p99_ms: 20000
```

小数末尾的显示形式可能有所不同。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item"><div class="d-box d-card" style=""><div class="d-caption">任务成功率</div><div class="d-title" style="font-size:1.55em">90%</div></div></div><div class="d-grid-item"><div class="d-box d-card" style=""><div class="d-caption">总模型费用</div><div class="d-title" style="font-size:1.55em">¥3.20</div></div></div><div class="d-grid-item"><div class="d-box d-card" style=""><div class="d-caption">成功任务成本</div><div class="d-title" style="font-size:1.55em">¥0.0356</div></div></div><div class="d-grid-item"><div class="d-box d-card" style=""><div class="d-caption">P99 延迟</div><div class="d-title" style="font-size:1.55em">20 s</div></div></div></div>
```

以上是根据固定 Mock 数据推导的预期结果，不是本次实际执行 Python 得到的测试报告。

### 10.4 编写单元测试

创建 `test_metrics.py`：

```python
import unittest
from decimal import Decimal

from metrics_demo import (
    Task,
    mock_call,
    mock_tasks,
    percentile,
    summarize,
)

class MetricsTest(unittest.TestCase):

    def test_call_cost(self):
        self.assertEqual(
            mock_call().cost(),
            Decimal("0.016")
        )

    def test_percentile(self):
        values = [1000] * 95 + [20000] * 5

        self.assertEqual(
            percentile(values, 0.95), 1000
        )

        self.assertEqual(
            percentile(values, 0.99), 20000
        )

    def test_total_cost(self):
        result = summarize(mock_tasks())

        self.assertEqual(
            result["total_cost"],
            Decimal("3.2")
        )

        self.assertEqual(
            result["success_rate"], 0.9
        )

    def test_all_failed(self):
        tasks = [
            Task("t1", False, 1000, [mock_call()])
        ]

        result = summarize(tasks)

        self.assertIsNone(
            result["cost_per_success"]
        )

    def test_empty_tasks(self):
        with self.assertRaises(ValueError):
            summarize([])

if __name__ == "__main__":
    unittest.main()
```

运行测试：

```bash
python3 -m unittest -v
```

预期5项测试全部通过。

### 10.5 如何接入真实模型？

未来可以将 `mock_call()` 替换为模型 API 调用结果的 Usage 解析器。

需要注意以下边界：

- 真实 Token 数量应优先采用供应商返回的 Usage，而不是简单按照字符数估算。
- 流式调用需要正确处理最终 Usage 事件、断连和取消。
- 未获得 Usage 的请求应标记为未知或待对账，而不是默认消耗0 Token。
- 每次实际发生的可计费重试都需要计入成本。
- 价格应保存版本或快照，避免厂商调价后错误地重算历史账单。

真实模型接入需要对应供应商的 API Key。本课不依赖具体 SDK，也不需要任何密钥。

## 十一、如何制定企业 Agent 的性能验收标准？

假设我们正在开发一个企业内部 IT 工单助手，可以制定以下示例目标。

| 验收指标 | 示例目标 |
|---|---|
| 业务任务成功率 | ≥95% |
| 单任务平均模型成本 | ≤0.05元 |
| 成功任务直接调用成本 | ≤0.06元 |
| 模型 TTFT P95 | ≤1秒 |
| Agent 端到端 P95 | ≤5秒 |
| Agent 端到端 P99 | ≤10秒 |
| 未授权业务操作 | 0次 |

这些是教学示例，并非所有企业都应该采用的统一标准。

不同业务场景具有不同的延迟容忍度。例如，实时客服可能要求数秒内响应，而复杂研究报告允许数分钟的执行时间。

**优化之前，先定义什么样的结果才算合格。**

否则开发者可能为了降低延迟而减少必要的权限检查，或者为了节省 Token 而删除关键业务上下文，最终损害系统质量和安全性。

## 十二、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">作业清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#0d9488;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行统计程序**

      <div class="d-caption">运行 metrics_demo.py，记录全部统计指标。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行单元测试**

      <div class="d-caption">确保5项测试全部通过。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：比较两种模型方案**

      <div class="d-caption">分别构造不同价格、成功率的100个任务，比较成功任务成本。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：实现任务预算判断**

      <div class="d-caption">增加最大成本、最大模型调用次数和任务超时限制的判断逻辑。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：接入上一课 Trace**

      <div class="d-caption">从 Span 记录中提取延迟，结合模型 Usage 统计任务成本。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：设计网关计费账本**

      <div class="d-caption">使用 SQLite 实现计费事件幂等写入和按任务聚合。</div>
    </span></label></div>
```

### 作业验收标准

| 验收项 | 通过条件 |
|---|---|
| Token 费用 | 输入、输出分别计价 |
| 任务费用 | 正确归集多次模型调用 |
| 失败成本 | 失败任务不被遗漏 |
| 分位数 | 正确计算 P50、P95、P99 |
| 异常处理 | 全部失败时不出现除零错误 |
| 预算控制 | 能阻止明显超预算的新调用 |
| 选做：计费幂等 | 重复事件不产生重复扣费 |

当前作业状态：待提交，尚未批改。

## 十三、课后自测

提交自测

## 十四、参考资料

| 资料 | 学习重点 |
|---|---|
| [NVIDIA AIPerf Metrics Reference](https://docs.nvidia.com/aiperf/reference/ai-perf-metrics-reference) | TTFT、ITL、Token 吞吐量 |
| [NVIDIA GenAI-Perf](https://docs.nvidia.com/deeplearning/triton-inference-server/user-guide/docs/perf_analyzer/genai-perf/README.html) | 模型性能测试指标 |
| [Python 3.11 Decimal](https://docs.python.org/3.11/library/decimal.html) | 高精度十进制计算 |
| [Python 3.11 unittest](https://docs.python.org/3.11/library/unittest.html) | 单元测试 |

2026年12月15日已在线核对 NVIDIA 性能指标相关文档。NVIDIA 目前也提示，新建性能基准测试项目应优先考虑 AIPerf，而非逐步淘汰的 GenAI-Perf。

Python 文档链接本次未单独在线核验。实践未使用第三方 SDK。
