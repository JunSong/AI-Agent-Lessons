---
lesson: 10
week: 2
day: 3
title: "复杂任务的分步执行与边界控制"
license: CC-BY-NC-SA-4.0
---
# 第 10 课：复杂任务的分步执行与边界控制

```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">W2 · Day 3 · Prompt 与工具调用</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>10 / 84 课</strong></p></div>
```

```widget
<div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
    <div class="d-caption">预计学习时间</div>
    <strong>70 分钟</strong>
  </div><div class="d-grid-item">
    <div class="d-caption">学习难度</div>
    <strong>基础进阶</strong>
  </div><div class="d-grid-item">
    <div class="d-caption">实践项目</div>
    <strong>多阶段工单流水线</strong>
  </div></div>
```

前两节课，我们学习了如何编写结构化 Prompt，以及如何通过 Few-shot 示例帮助模型理解业务规则。

但这两种方法主要解决的是单次模型调用的问题。

如果我们要求大模型完成一项包含多个步骤、多个业务规则、多个系统的复杂任务，仅仅优化 Prompt 就不一定够用了。

今天这节课，是从普通 LLM 应用走向 AI Agent 系统的重要过渡。

## 一、学习目标

- 理解复杂任务为什么容易失败，以及任务分解、Prompt Chaining 和任务依赖关系的原理。
- 掌握概率性模型与确定性程序之间的职责划分，理解任务边界和阶段校验。
- 实现一个具有中间状态、输出校验、失败中断和执行记录的多阶段企业工单处理程序。

## 二、为什么不能把所有任务交给一个 Prompt？

假设公司准备开发一个 IT 运维助手，员工提交如下工单：

> 财务部门今天早上开始无法连接公司 VPN，所有员工都无法访问财务系统，请尽快处理。

我们希望系统完成以下工作：

1. 提取故障信息。
2. 判断故障类别。
3. 评估业务影响。
4. 确定工单优先级。
5. 判断应该由哪个部门处理。
6. 生成处理建议。
7. 判断是否需要人工审批。
8. 生成最终工单。

最简单的实现方式，是将这八项要求全部写进一个 Prompt。

```svg
<svg viewBox="0 0 340 330" width="100%">
    <rect x="65" y="8" width="210" height="36" rx="7" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
    <text x="170" y="31" text-anchor="middle" font-size="13" fill="currentColor">员工提交工单</text>
    <path d="M170 44 V66 l-4 -5 m4 5 l4 -5" fill="none" stroke="#94a3b8"></path>
    <rect x="10" y="66" width="320" height="174" rx="9" fill="#7c3aed" fill-opacity=".06" stroke="#7c3aed"></rect>
    <text x="170" y="88" text-anchor="middle" font-size="14" font-weight="bold" fill="currentColor">一个复杂 Prompt</text>

      <rect x="22" y="101" width="145" height="26" rx="4" fill="#7c3aed" fill-opacity=".09"></rect>
      <text x="94" y="118" font-size="11" text-anchor="middle" fill="currentColor">信息提取</text>

      <rect x="173" y="101" width="145" height="26" rx="4" fill="#7c3aed" fill-opacity=".09"></rect>
      <text x="245" y="118" font-size="11" text-anchor="middle" fill="currentColor">故障分类</text>

      <rect x="22" y="133" width="145" height="26" rx="4" fill="#7c3aed" fill-opacity=".09"></rect>
      <text x="94" y="150" font-size="11" text-anchor="middle" fill="currentColor">影响评估</text>

      <rect x="173" y="133" width="145" height="26" rx="4" fill="#7c3aed" fill-opacity=".09"></rect>
      <text x="245" y="150" font-size="11" text-anchor="middle" fill="currentColor">优先级判断</text>

      <rect x="22" y="165" width="145" height="26" rx="4" fill="#7c3aed" fill-opacity=".09"></rect>
      <text x="94" y="182" font-size="11" text-anchor="middle" fill="currentColor">部门路由</text>

      <rect x="173" y="165" width="145" height="26" rx="4" fill="#7c3aed" fill-opacity=".09"></rect>
      <text x="245" y="182" font-size="11" text-anchor="middle" fill="currentColor">处理建议</text>

      <rect x="22" y="197" width="145" height="26" rx="4" fill="#7c3aed" fill-opacity=".09"></rect>
      <text x="94" y="214" font-size="11" text-anchor="middle" fill="currentColor">审批判断</text>

      <rect x="173" y="197" width="145" height="26" rx="4" fill="#7c3aed" fill-opacity=".09"></rect>
      <text x="245" y="214" font-size="11" text-anchor="middle" fill="currentColor">工单生成</text>

    <path d="M170 240 V262 l-4 -5 m4 5 l4 -5" fill="none" stroke="#94a3b8"></path>
    <rect x="65" y="262" width="210" height="35" rx="7" fill="#dc2626" fill-opacity=".07" stroke="#dc2626"></rect>
    <text x="170" y="284" font-size="13" text-anchor="middle" fill="currentColor">最终工单</text>
    <text x="170" y="319" text-anchor="middle" font-size="11" fill="#dc2626">中间步骤缺少独立校验</text>
  </svg>
```

这种方式并非一定不可行。对于简单、低风险、容易验证的任务，单次调用甚至可能更加高效。

但随着任务复杂度增加，会出现几个工程问题。

| 问题 | 具体表现 |
|---|---|
| 指令遗漏 | 模型完成了分类，却忘记判断审批条件 |
| 错误传播 | 前面错误识别故障类别，后续路由也错误 |
| 难以定位问题 | 无法确定哪个处理阶段首先出现错误 |
| 难以局部重试 | 一个字段出错，可能需要重新生成整个结果 |
| 权限边界模糊 | 模型可能生成未经授权的业务操作建议 |
| 难以测试 | 多项业务能力混合在一次调用中 |

对于企业系统，我们不仅需要模型给出答案，还需要系统能够解释、检查和控制任务执行过程。

---

## 三、任务分解的基本原理

### 3.1 什么是 Task Decomposition？

Task Decomposition，即任务分解，是将复杂目标拆分为多个具有明确输入、输出、依赖关系和验收条件的子任务。

这与传统软件工程中的模块化设计具有相似之处。

例如：

```python
def process_ticket(ticket):
    facts = extract_facts(ticket)
    category = classify(facts)
    priority = calculate_priority(facts)
    route = select_department(category)
    return build_ticket(facts, priority, route)
```

区别在于，传统函数通常执行开发者明确编写的算法，而 LLM 子任务可能通过自然语言指令和上下文进行概率性推理。

因此，LLM 子任务之间尤其需要建立清晰的数据契约。

### 3.2 如何判断一个任务是否需要拆分？

可以从四个方面考虑。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><p class="d-p"><strong>01</strong></p></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>职责是否不同？</strong></p><span style="color:var(--d-t2);font-size:.86em;">信息提取、业务决策和实际执行属于不同职责。</span></div></div><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><p class="d-p"><strong>02</strong></p></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>结果是否能够独立验证？</strong></p><span style="color:var(--d-t2);font-size:.86em;">例如分类结果可以通过枚举值校验。</span></div></div><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><p class="d-p"><strong>03</strong></p></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>是否存在明确依赖？</strong></p><span style="color:var(--d-t2);font-size:.86em;">必须先知道故障类别，才能确定负责部门。</span></div></div><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><p class="d-p"><strong>04</strong></p></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>是否存在不同的风险等级？</strong></p><span style="color:var(--d-t2);font-size:.86em;">生成处理建议与执行服务器重启具有完全不同的风险。</span></div></div></div>
```

不是拆分得越细越好。每增加一次模型调用，都可能增加延迟、成本和新的失败点。

合理的拆分粒度应由任务复杂度、业务风险和评测结果共同决定。

## 四、Prompt Chaining：提示词链

Prompt Chaining 是一种将任务分解为多个模型调用，并将前一阶段结果作为后一阶段输入的实现方式。

```svg
<svg viewBox="0 0 340 405" width="100%">

      <rect x="25" y="8" width="235" height="51" rx="7" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
      <text x="142" y="28" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">原始工单</text>
      <text x="142" y="45" text-anchor="middle" font-size="10" fill="currentColor">非结构化自然语言</text>

        <path d="M142 59 v24 m-4 -5 l4 5 l4 -5" fill="none" stroke="#94a3b8"></path>

      <rect x="25" y="83" width="235" height="51" rx="7" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="142" y="103" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Prompt A：信息提取</text>
      <text x="142" y="120" text-anchor="middle" font-size="10" fill="currentColor">生成结构化事实</text>

        <path d="M142 134 v24 m-4 -5 l4 5 l4 -5" fill="none" stroke="#94a3b8"></path>

      <rect x="25" y="158" width="235" height="51" rx="7" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
      <text x="142" y="178" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">阶段校验</text>
      <text x="142" y="195" text-anchor="middle" font-size="10" fill="currentColor">检查字段与数据类型</text>

        <path d="M142 209 v24 m-4 -5 l4 5 l4 -5" fill="none" stroke="#94a3b8"></path>

      <rect x="25" y="233" width="235" height="51" rx="7" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
      <text x="142" y="253" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Prompt B：故障分类</text>
      <text x="142" y="270" text-anchor="middle" font-size="10" fill="currentColor">生成分类建议</text>

        <path d="M142 284 v24 m-4 -5 l4 5 l4 -5" fill="none" stroke="#94a3b8"></path>

      <rect x="25" y="308" width="235" height="51" rx="7" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
      <text x="142" y="328" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">业务规则与最终输出</text>
      <text x="142" y="345" text-anchor="middle" font-size="10" fill="currentColor">程序计算优先级和审批要求</text>

    <path d="M260 183 H299 V220" stroke="#dc2626" stroke-dasharray="4 3" fill="none"></path>
    <rect x="270" y="220" width="65" height="35" rx="5" fill="#dc2626" fill-opacity=".08" stroke="#dc2626"></rect>
    <text x="302" y="241" font-size="11" text-anchor="middle" fill="#dc2626">失败中断</text>
    <text x="142" y="390" text-anchor="middle" font-size="11" fill="#0d9488">每个阶段都具有独立的输入输出契约</text>
  </svg>
```

如果用数学形式简化表示，单次模型调用为：

$$
y=f_\theta(x)
$$

拆分后的任务可以表示为：

$$
z_1=f_\theta(x,I_1)
$$

$$
z_2=f_\theta(z_1,I_2)
$$

$$
y=g(z_1,z_2)
$$

其中：

- $x$：原始输入。
- $I_1,I_2$：不同阶段的任务指令。
- $z_1,z_2$：中间结果。
- $f_\theta$：大模型推理。
- $g$：由开发者编写的确定性业务逻辑。

多个阶段可以使用同一个模型，并不要求为每个阶段训练一个新模型。

---

## 五、任务拆分为什么不一定提高准确率？

这是一个很容易被忽略的问题。

假设一个任务包含三个必须全部正确的处理阶段，每个阶段的条件成功率都是 95%。

那么整个任务成功率为：

$$
0.95^3=85.74\%
$$

如果包含十个这样的阶段：

$$
0.95^{10}=59.87\%
$$

### 交互实验：多阶段任务的可靠性

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;"><span class="d-label">每阶段条件成功率</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>95%</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">95</span></div><input type="range" class="d-slider-input" min="70" max="100" step="1" value="95" style="--fill:83.33%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><span class="d-label">必须成功的阶段数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>5</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">5</span></div><input type="range" class="d-slider-input" min="1" max="20" step="1" value="5" style="--fill:21.05%" data-sid="c2" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-caption">端到端任务成功率</div><div class="d-title" style="font-size:1.55em">77.38%</div><svg viewBox="0 0 340 195" width="100%">

      <line x1="35" y1="160" x2="325" y2="160" stroke="currentColor" opacity=".1"></line>
      <text x="28" y="164" font-size="9" text-anchor="end" fill="currentColor">0%</text>

      <line x1="35" y1="125" x2="325" y2="125" stroke="currentColor" opacity=".1"></line>
      <text x="28" y="129" font-size="9" text-anchor="end" fill="currentColor">25%</text>

      <line x1="35" y1="90" x2="325" y2="90" stroke="currentColor" opacity=".1"></line>
      <text x="28" y="94" font-size="9" text-anchor="end" fill="currentColor">50%</text>

      <line x1="35" y1="55" x2="325" y2="55" stroke="currentColor" opacity=".1"></line>
      <text x="28" y="59" font-size="9" text-anchor="end" fill="currentColor">75%</text>

      <line x1="35" y1="20" x2="325" y2="20" stroke="currentColor" opacity=".1"></line>
      <text x="28" y="24" font-size="9" text-anchor="end" fill="currentColor">100%</text>

    <path d="M35 27 L50.2 33.650000000000006 L65.4 39.967500000000015 L80.6 45.96912500000002 L95.8 51.67066875000003 L111 57.087135312500024 L126.19999999999999 62.23277854687504 L141.39999999999998 67.12113961953129 L156.6 71.76508263855473 L171.79999999999998 76.176828506627 L187 80.36798708129565 L202.2 84.34958772723087 L217.39999999999998 88.13210834086932 L232.6 91.72550292382587 L247.79999999999998 95.13922777763457 L263 98.38226638875284 L278.2 101.46315306931521 L293.4 104.38999541584946 L308.59999999999997 107.17049564505699 L323.8 109.81197086280413" stroke="#2563eb" stroke-width="2.5" fill="none"></path>
    <line x1="95.8" x2="95.8" y1="20" y2="160" stroke="#94a3b8" stroke-dasharray="4 4"></line>
    <circle cx="95.8" cy="51.67066875000003" r="5" fill="#2563eb"></circle>

      <text x="35" y="176" font-size="10" text-anchor="middle" fill="currentColor">1</text>

      <text x="95.8" y="176" font-size="10" text-anchor="middle" fill="currentColor">5</text>

      <text x="171.79999999999998" y="176" font-size="10" text-anchor="middle" fill="currentColor">10</text>

      <text x="247.79999999999998" y="176" font-size="10" text-anchor="middle" fill="currentColor">15</text>

      <text x="323.8" y="176" font-size="10" text-anchor="middle" fill="currentColor">20</text>

    <text x="180" y="192" font-size="10" text-anchor="middle" fill="currentColor">任务阶段数量</text>
  </svg><div class="d-caption">教学模型：假设各阶段在此前阶段成功的条件下具有相同成功率，且所有阶段都必须成功。不是实际模型测量数据。</div></div>
```

任务拆分的价值不是单纯增加步骤，而是使每个步骤更容易完成、验证、修复和控制。

如果拆分之后，每个阶段依然不可靠，而且没有校验机制，系统整体表现可能反而下降。

## 六、四种常见任务组织方式

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>1. 顺序执行（Sequential）</strong></p><svg viewBox="0 0 340 65" width="100%">

      <rect x="5" y="12" width="98" height="38" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="54" y="35" text-anchor="middle" font-size="12" fill="currentColor">信息提取</text>
      <path d="M103 31 h18 l-5 -4 m5 4 l-5 4" stroke="#94a3b8" fill="none"></path>

      <rect x="121" y="12" width="98" height="38" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="170" y="35" text-anchor="middle" font-size="12" fill="currentColor">故障分类</text>
      <path d="M219 31 h18 l-5 -4 m5 4 l-5 4" stroke="#94a3b8" fill="none"></path>

      <rect x="237" y="12" width="98" height="38" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="286" y="35" text-anchor="middle" font-size="12" fill="currentColor">工单生成</text>

  </svg><div class="d-caption">后一个任务依赖前一个任务的结果。</div><hr class="d-divider"/><p class="d-p"><strong>2. 并行执行（Parallel）</strong></p><svg viewBox="0 0 340 125" width="100%">
    <rect x="110" y="2" width="120" height="30" rx="5" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
    <text x="170" y="21" font-size="11" text-anchor="middle" fill="currentColor">原始工单</text>
    <path d="M170 32 V43 H85 V53 M170 43 H255 V53" stroke="#94a3b8" fill="none"></path>

      <rect x="25" y="53" width="120" height="30" rx="5" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="85" y="72" font-size="11" text-anchor="middle" fill="currentColor">故障分类</text>

      <rect x="195" y="53" width="120" height="30" rx="5" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="255" y="72" font-size="11" text-anchor="middle" fill="currentColor">情绪分析</text>

    <path d="M85 83 V93 H170 V103 M255 83 V93 H170" stroke="#94a3b8" fill="none"></path>
    <text x="170" y="119" font-size="12" text-anchor="middle" fill="currentColor">合并结果</text>
  </svg><div class="d-caption">相互独立的任务可以同时执行。</div><hr class="d-divider"/><p class="d-p"><strong>3. 条件分支（Conditional）</strong></p><svg viewBox="0 0 340 125" width="100%">
    <path d="M170 2 L245 35 L170 68 L95 35 Z" fill="#d97706" fill-opacity=".08" stroke="#d97706"></path>
    <text x="170" y="39" font-size="12" text-anchor="middle" fill="currentColor">高风险操作？</text>
    <path d="M95 35 H80 V86 M245 35 H260 V86" fill="none" stroke="#94a3b8"></path>
    <text x="65" y="59" font-size="11" fill="#dc2626">是</text>
    <text x="266" y="59" font-size="11" fill="#0d9488">否</text>
    <rect x="15" y="86" width="130" height="32" rx="5" fill="#dc2626" fill-opacity=".08" stroke="#dc2626"></rect>
    <rect x="195" y="86" width="130" height="32" rx="5" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
    <text x="80" y="106" font-size="12" text-anchor="middle" fill="currentColor">等待人工审批</text>
    <text x="260" y="106" font-size="12" text-anchor="middle" fill="currentColor">继续处理</text>
  </svg><div class="d-caption">根据业务条件选择不同的执行路径。</div><hr class="d-divider"/><p class="d-p"><strong>4. 迭代执行（Iterative）</strong></p><svg viewBox="0 0 340 100" width="100%">
    <rect x="5" y="10" width="95" height="34" rx="5" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
    <text x="52" y="31" font-size="12" text-anchor="middle" fill="currentColor">生成结果</text>
    <path d="M100 27 H125" stroke="#94a3b8"></path>
    <rect x="125" y="10" width="90" height="34" rx="5" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
    <text x="170" y="31" font-size="12" text-anchor="middle" fill="currentColor">结果校验</text>
    <path d="M215 27 H240" stroke="#94a3b8"></path>
    <rect x="240" y="10" width="95" height="34" rx="5" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
    <text x="287" y="31" font-size="12" text-anchor="middle" fill="currentColor">通过验收</text>
    <path d="M170 44 V76 H52 V44 l-4 5 m4 -5 l4 5" fill="none" stroke="#dc2626" stroke-dasharray="4 3"></path>
    <text x="110" y="92" font-size="10" text-anchor="middle" fill="#dc2626">失败修正（限制次数）</text>
  </svg><div class="d-caption">根据校验结果进行有限次数的重新生成或修正。</div></div>
```

这些执行模式是后续工作流编排、状态机和 Agent 控制循环的重要基础。

今天先实现顺序执行和条件分支，不急于引入框架。

---

## 七、最重要的设计原则：任务边界

在企业 AI 系统中，必须区分哪些事情适合交给模型，哪些事情应该由程序负责。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <span class="d-icon">🧠</span>
      <strong>概率性模型</strong>
      <div class="d-caption">擅长理解与生成</div>
      <hr class="d-divider"/>

        <span style="font-size:.86em;"><span class="d-icon" style="color:#16a34a;">✓</span> 自然语言理解</span>

        <span style="font-size:.86em;"><span class="d-icon" style="color:#16a34a;">✓</span> 语义分类</span>

        <span style="font-size:.86em;"><span class="d-icon" style="color:#16a34a;">✓</span> 文本摘要</span>

        <span style="font-size:.86em;"><span class="d-icon" style="color:#16a34a;">✓</span> 信息提取</span>

        <span style="font-size:.86em;"><span class="d-icon" style="color:#16a34a;">✓</span> 生成处理建议</span>

    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <span class="d-icon">💻</span>
      <strong>确定性程序</strong>
      <div class="d-caption">擅长规则与控制</div>
      <hr class="d-divider"/>

        <span style="font-size:.86em;"><span class="d-icon" style="color:#16a34a;">✓</span> 权限验证</span>

        <span style="font-size:.86em;"><span class="d-icon" style="color:#16a34a;">✓</span> 金额计算</span>

        <span style="font-size:.86em;"><span class="d-icon" style="color:#16a34a;">✓</span> 业务规则</span>

        <span style="font-size:.86em;"><span class="d-icon" style="color:#16a34a;">✓</span> 审批条件</span>

        <span style="font-size:.86em;"><span class="d-icon" style="color:#16a34a;">✓</span> 状态变更与校验</span>

    </div>
  </div></div>
```

例如，公司规定：

- 部门级业务中断：high。
- 单人业务中断：medium。
- 非紧急咨询：low。

既然规则已经明确，就没有必要让大模型每次重新推理优先级。

可以让模型提取业务影响范围，然后通过代码计算优先级。

```python
def calculate_priority(scope, interrupted):
    if interrupted and scope == "department":
        return "high"

    if interrupted and scope == "individual":
        return "medium"

    if scope == "unknown":
        return "review"

    return "low"
```

但这里还存在一个重要问题：即使程序的规则完全正确，模型提取的事实仍可能错误。

所以，确定性规则并不能自动消除上游模型的不确定性。

企业系统还需要证据核验、异常处理以及人工审核。

## 八、企业案例完整推演

### 原始工单

> 财务部门所有员工无法连接 VPN，财务系统无法访问。

### 阶段一：提取事实

模型输出：

```json
{
  "affected_scope": "department",
  "interrupted": true,
  "symptom": "VPN无法连接",
  "evidence": "财务部门所有员工无法连接 VPN"
}
```

程序校验：

- 影响范围是否属于合法枚举。
- interrupted 是否为布尔值。
- evidence 是否能够在原始工单中找到。

### 阶段二：故障分类

模型根据已提取的事实输出：

```json
{
  "category": "network"
}
```

程序检查 category 是否属于公司允许的故障类别。

### 阶段三：业务规则计算

程序计算：

```json
{
  "priority": "high",
  "department": "网络运维组",
  "requires_human": true
}
```

### 阶段四：生成待审核工单

```widget
<div class="d-row" style="align-items:center;"><p class="d-p"><strong>IT 运维工单</strong></p><div style="flex:1;min-width:4px"></div><span class="d-badge">待人工审核</span></div>
```

---

```widget
<div class="d-row" style="align-items:center;"><span style="color:var(--d-t2);font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-weight:600;"></span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span style="color:var(--d-t2);font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-weight:600;"></span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span style="color:var(--d-t2);font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-weight:600;"></span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span style="color:var(--d-t2);font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-weight:600;"></span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span style="color:var(--d-t2);font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-weight:600;"></span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span style="color:var(--d-t2);font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-weight:600;"></span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span style="color:var(--d-t2);font-size:.86em;"></span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-weight:600;"></span></div>
```

当前系统仅生成工单建议，不登录服务器、不执行网络配置修改、不重启 VPN 服务，也不绕过人工审批。

---

## 九、动手实践：多阶段工单处理流水线

### 9.1 项目结构

今天在前几课的工单分类项目基础上，增加一个流水线控制层。

```text
ai-agent-course/
├── day07/
│   └── cli.py
├── day08/
│   ├── prompts.py
│   └── ticket.py
├── day09/
│   ├── examples.py
│   ├── fewshot.py
│   └── evaluate.py
└── day10/
    ├── pipeline.py
    └── test_pipeline.py
```

为了避免前几课的文件缺失导致今天的实验无法运行，本课参考实现采用独立的 Provider 接口。后续可以将 Day 09 的 Few-shot 分类器接入该接口。

运行环境：Python 3.11+，仅使用标准库，不需要 API Key。

### 9.2 实现模型调用接口

新建 `day10/pipeline.py`，首先写入以下代码：

```python
import json
from dataclasses import dataclass, field

SCOPES = {
    "individual",
    "department",
    "unknown",
}

DEPARTMENTS = {
    "network": "网络运维组",
    "account": "身份权限组",
    "hardware": "桌面支持组",
    "other": "人工服务台",
}

class PipelineError(Exception):
    pass

@dataclass
class State:
    original: str
    facts: dict = field(default_factory=dict)
    category: str = ""
    result: dict = field(default_factory=dict)
    trace: list = field(default_factory=list)
    status: str = "pending"
    error: str = ""
```

State 用来保存任务执行过程中产生的数据。

它不是模型记忆，也不是模型参数，而是由应用程序管理的任务状态。

### 9.3 实现无密钥 Mock Provider

继续在同一文件中添加：

```python
def mock_provider(stage, payload):
    if stage == "extract":
        text = payload["text"]

        if "部门" in text or "所有员工" in text:
            scope = "department"
        elif "我" in text or "个人" in text:
            scope = "individual"
        else:
            scope = "unknown"

        return json.dumps({
            "affected_scope": scope,
            "interrupted": (
                "无法" in text or "中断" in text
            ),
            "symptom": text,
            "evidence": text,
        }, ensure_ascii=False)

    if stage == "classify":
        symptom = payload["symptom"].lower()

        if "vpn" in symptom or "网络" in symptom:
            category = "network"
        elif "密码" in symptom or "账号" in symptom:
            category = "account"
        elif "显示器" in symptom:
            category = "hardware"
        else:
            category = "other"

        return json.dumps({
            "category": category,
        })

    raise PipelineError("未知处理阶段")
```

Mock Provider 通过固定关键词模拟模型输出。

它可以帮助我们验证任务编排是否正确，但不能证明真实模型具有相同的语义理解能力。

### 9.4 实现阶段校验器

```python
def parse_object(raw):
    data = json.loads(raw)

    if not isinstance(data, dict):
        raise PipelineError("输出必须是JSON对象")

    return data

def validate_facts(data, original):
    required = {
        "affected_scope",
        "interrupted",
        "symptom",
        "evidence",
    }

    if set(data) != required:
        raise PipelineError("事实字段不符合契约")

    if data["affected_scope"] not in SCOPES:
        raise PipelineError("影响范围非法")

    if type(data["interrupted"]) is not bool:
        raise PipelineError("interrupted必须为布尔值")

    if not isinstance(data["symptom"], str):
        raise PipelineError("故障描述类型非法")

    evidence = data["evidence"]

    if (
        not isinstance(evidence, str)
        or not evidence.strip()
        or evidence not in original
    ):
        raise PipelineError("证据无法在原文中找到")

    return data

def validate_category(data):
    if set(data) != {"category"}:
        raise PipelineError("分类字段不符合契约")

    category = data["category"]

    if category not in DEPARTMENTS:
        raise PipelineError("未知故障类别")

    return category
```

证据存在性检查可以发现部分凭空生成的内容，但无法证明模型对证据的解释一定正确。

例如，原文包含“部门”二字，并不意味着整个部门的业务都已经中断。

### 9.5 实现确定性业务规则

```python
def apply_rules(facts, category):
    scope = facts["affected_scope"]
    interrupted = facts["interrupted"]

    if scope == "unknown":
        priority = "review"
    elif interrupted and scope == "department":
        priority = "high"
    elif interrupted:
        priority = "medium"
    else:
        priority = "low"

    requires_human = (
        priority in {"high", "review"}
        or category == "other"
    )

    return {
        "category": category,
        "priority": priority,
        "department": DEPARTMENTS[category],
        "requires_human": requires_human,
        "action_executed": False,
    }
```

模型无权修改审批规则，也无权直接设置最终执行状态。

这些字段全部由程序生成。

### 9.6 实现流水线控制器

```python
def run_pipeline(text, provider=mock_provider):
    state = State(original=text)

    stage = "input"

    try:
        if not isinstance(text, str) or not text.strip():
            raise PipelineError("工单不能为空")

        state.status = "running"

        stage = "extract"

        raw = provider(stage, {"text": text})

        state.facts = validate_facts(
            parse_object(raw),
            text,
        )

        state.trace.append({
            "stage": stage,
            "status": "success",
        })

        stage = "classify"

        raw = provider(stage, state.facts)

        state.category = validate_category(
            parse_object(raw)
        )

        state.trace.append({
            "stage": stage,
            "status": "success",
        })

        stage = "rules"

        state.result = apply_rules(
            state.facts,
            state.category,
        )

        state.trace.append({
            "stage": stage,
            "status": "success",
        })

        state.status = (
            "awaiting_review"
            if state.result["requires_human"]
            else "draft_ready"
        )

    except Exception as exc:
        state.status = "failed"
        state.error = type(exc).__name__

        state.trace.append({
            "stage": stage,
            "status": "failed",
            "error_type": type(exc).__name__,
        })

    return state
```

最后增加程序入口：

```python
if __name__ == "__main__":
    from dataclasses import asdict

    text = input("请输入IT工单：")

    state = run_pipeline(text)

    print(json.dumps(
        asdict(state),
        ensure_ascii=False,
        indent=2,
    ))
```

### 9.7 启动程序

```bash
cd ai-agent-course

python3 day10/pipeline.py
```

输入：

```text
财务部门所有员工无法连接VPN
```

预期输出的核心部分：

```json
{
  "category": "network",
  "result": {
    "category": "network",
    "priority": "high",
    "department": "网络运维组",
    "requires_human": true,
    "action_executed": false
  },
  "trace": [
    {
      "stage": "extract",
      "status": "success"
    },
    {
      "stage": "classify",
      "status": "success"
    },
    {
      "stage": "rules",
      "status": "success"
    }
  ],
  "status": "awaiting_review",
  "error": ""
}
```

实际程序还会输出 original 和 facts 字段，此处仅展示核心结果。

---

## 十、交互实验：观察任务状态流转

下面使用与 Python Mock 实现相近的规则，演示不同工单和故障注入条件下的执行路径。

原始工单

快速切换案例

```widget
<div class="d-row" style="flex-wrap:wrap;"><button class="d-btn d-btn-outline" type="button"  data-bsid="b1">部门中断</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b2">个人故障</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b3">普通咨询</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b4">信息不足</button></div>
```

故障注入

- 正常执行

- 事实提取返回非法字段

- 分类返回非法枚举

---

---

最终任务状态

后续阶段已停止，未执行任何业务操作。

此实验使用确定性规则模拟流水线，不调用真实大模型。

重点观察：当第二阶段发生错误时，第三阶段和第四阶段不会继续执行。

这就是 Fail-fast（快速失败）在 AI 任务流水线中的应用。

---

## 十一、编写自动化测试

新建 `day10/test_pipeline.py`：

```python
import unittest

from pipeline import (
    run_pipeline,
    mock_provider,
)

class PipelineTests(unittest.TestCase):

    def test_department_incident(self):
        state = run_pipeline(
            "财务部门所有员工无法连接VPN"
        )

        self.assertEqual(
            state.result["priority"], "high"
        )

        self.assertEqual(
            state.status, "awaiting_review"
        )

    def test_individual_incident(self):
        state = run_pipeline(
            "我的账号无法登录"
        )

        self.assertEqual(
            state.result["priority"], "medium"
        )

    def test_low_priority(self):
        state = run_pipeline(
            "我的VPN安装咨询"
        )

        self.assertEqual(
            state.result["priority"], "low"
        )

    def test_unknown_scope(self):
        state = run_pipeline(
            "电脑好像有问题"
        )

        self.assertEqual(
            state.status, "awaiting_review"
        )

    def test_empty_input(self):
        state = run_pipeline("")

        self.assertEqual(state.status, "failed")

    def test_invalid_json(self):
        def broken(stage, payload):
            return "not json"

        state = run_pipeline("VPN故障", broken)

        self.assertEqual(state.status, "failed")
        self.assertEqual(len(state.trace), 1)

    def test_invalid_category(self):
        def broken(stage, payload):
            if stage == "classify":
                return '{"category":"invalid"}'

            return mock_provider(stage, payload)

        state = run_pipeline("我的VPN故障", broken)

        self.assertEqual(state.status, "failed")
        self.assertEqual(len(state.trace), 2)
        self.assertEqual(state.result, {})

    def test_no_action_executed(self):
        state = run_pipeline(
            "整个部门网络中断"
        )

        self.assertFalse(
            state.result["action_executed"]
        )

if __name__ == "__main__":
    unittest.main()
```

执行测试：

```bash
python3 -m unittest discover \
    -s day10 -v
```

预期结果：

```text
Ran 8 tests

OK
```

本次未实际执行 Python 测试，因此以上是预期结果，不是实际测试报告。

## 十二、如何接入真实模型？

本课设计的 Provider 接口为：

```text
provider(stage, payload) -> str
```

真实模型适配器需要根据 stage 选择对应的 Prompt。

```python
PROMPTS = {
    "extract": """
你是企业IT工单信息提取组件。

仅提取工单中明确存在的事实。
影响范围不明确时使用unknown。

返回JSON对象，包含：
affected_scope、interrupted、
symptom、evidence。

evidence必须引用原始工单。
""",

    "classify": """
你是企业IT故障分类组件。

仅返回包含category字段的JSON对象。

合法类别：
network、account、hardware、other。

信息不足时返回other。
""",
}
```

在真实 Provider 中，可以复用第 07 课的模型调用接口，并将第 09 课的 Few-shot 示例用于分类阶段。

由于不同模型厂商的 SDK、消息格式和结构化输出接口可能不同，本课不假设未经核实的 SDK 方法，也不声称真实模型已经完成联调。

接入真实模型需要 API Key，并可能产生费用。

---

## 十三、什么时候应该拆分任务？

```widget
<div class="d-box d-card" style=""><p class="d-p"><strong>多阶段调用成本估算</strong></p><div class="d-row" style="align-items:center;"><span class="d-label">每日业务任务量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>10,000</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">10000</span></div><input type="range" class="d-slider-input" min="1000" max="50000" step="1000" value="10000" style="--fill:18.37%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><span class="d-label">每任务模型调用次数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">3</span></div><input type="range" class="d-slider-input" min="1" max="10" step="1" value="3" style="--fill:22.22%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><span class="d-label">每次调用平均输入 Token</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>500</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">500</span></div><input type="range" class="d-slider-input" min="100" max="2000" step="100" value="500" style="--fill:21.05%" data-sid="c3" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><span class="d-label">每次调用平均耗时</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>800 ms</strong></p></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">800</span></div><input type="range" class="d-slider-input" min="200" max="3000" step="100" value="800" style="--fill:21.43%" data-sid="c4" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">每日模型调用次数</div>
      <div class="d-title" style="font-size:1.28em">30,000</div>
    </div><div class="d-grid-item">
      <div class="d-caption">每日输入 Token</div>
      <div class="d-title" style="font-size:1.28em">15.00 M</div>
    </div><div class="d-grid-item">
      <div class="d-caption">单任务串行模型耗时</div>
      <div class="d-title" style="font-size:1.28em">2.40 秒</div>
    </div><div class="d-grid-item">
      <div class="d-caption">相对单次调用数量</div>
      <div class="d-title" style="font-size:1.28em">3 倍</div>
    </div></div><div class="d-caption">简化估算，假设各阶段调用规模相同，不考虑输出 Token、缓存、重试、并发和网络开销。</div></div>
```

实际工程中的选择可以参考下表：

| 任务 | 建议方式 |
|---|---|
| 简单文本摘要 | 单次调用 |
| 普通情感分类 | 单次调用 |
| 多字段信息提取 | 优先尝试单次结构化输出 |
| 工单分类与业务路由 | 模型调用 + 确定性规则 |
| 多文档研究报告 | 多阶段或并行处理 |
| 财务审批 | 分阶段处理 + 权限验证 + 人工审批 |
| 自动化运维 | 严格边界、工具控制、审批和审计 |

## 十四、今天实现的是 Agent 吗？

严格来说，今天实现的是一个包含 LLM 处理节点的固定工作流，而不是具有自主任务规划能力的完整 Agent。

```svg
<svg viewBox="0 0 340 245" width="100%">
    <text x="83" y="16" text-anchor="middle" font-size="13" font-weight="bold" fill="#2563eb">今天的工作流</text>
    <text x="257" y="16" text-anchor="middle" font-size="13" font-weight="bold" fill="#7c3aed">后续的 Agent</text>

        <rect x="8" y="30" width="150" height="34" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
        <text x="83" y="51" font-size="11" text-anchor="middle" fill="currentColor">接收任务</text>

          <path d="M83 64 v18 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

        <rect x="8" y="82" width="150" height="34" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
        <text x="83" y="103" font-size="11" text-anchor="middle" fill="currentColor">固定步骤 A</text>

          <path d="M83 116 v18 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

        <rect x="8" y="134" width="150" height="34" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
        <text x="83" y="155" font-size="11" text-anchor="middle" fill="currentColor">固定步骤 B</text>

          <path d="M83 168 v18 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

        <rect x="8" y="186" width="150" height="34" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
        <text x="83" y="207" font-size="11" text-anchor="middle" fill="currentColor">输出结果</text>

        <rect x="182" y="30" width="150" height="34" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
        <text x="257" y="51" font-size="11" text-anchor="middle" fill="currentColor">接收目标</text>

          <path d="M257 64 v18 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

        <rect x="182" y="82" width="150" height="34" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
        <text x="257" y="103" font-size="11" text-anchor="middle" fill="currentColor">观察当前状态</text>

          <path d="M257 116 v18 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

        <rect x="182" y="134" width="150" height="34" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
        <text x="257" y="155" font-size="11" text-anchor="middle" fill="currentColor">选择下一步行动</text>

          <path d="M257 168 v18 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

        <rect x="182" y="186" width="150" height="34" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
        <text x="257" y="207" font-size="11" text-anchor="middle" fill="currentColor">检查目标是否完成</text>

    <path d="M332 203 H338 V99 H332" fill="none" stroke="#7c3aed" stroke-dasharray="4 3"></path>
    <text x="83" y="238" text-anchor="middle" font-size="10" fill="currentColor">程序决定执行路径</text>
    <text x="257" y="238" text-anchor="middle" font-size="10" fill="currentColor">模型参与行动决策</text>
  </svg>
```

工作流与 Agent 并不是互相排斥的技术。

一个真正可供企业使用的 Agent 系统，往往需要将灵活的模型决策嵌入具有明确约束的工作流中。

第 15～21 课，我们会专门研究这个问题。

## 十五、常见失败模式

| 失败模式 | 应对方法 |
|---|---|
| 上游错误导致下游错误 | 阶段校验、证据核验 |
| 任务拆分过细 | 合并低风险且紧密相关的步骤 |
| 输出字段不符合要求 | JSON Schema 或程序校验 |
| 模型生成非法业务状态 | 由程序管理状态 |
| 无限重试 | 设置次数、时间和成本上限 |
| 重试导致重复业务操作 | 幂等键、事务和执行记录 |
| 日志包含敏感数据 | 脱敏、访问控制、日志保留策略 |
| 模型越权执行操作 | 工具权限隔离与人工审批 |

本课代码还没有实现持久化状态、超时控制、幂等机制和真正的审批服务。这些是后续课程要逐步补齐的能力，不能将当前教学程序直接视为生产级系统。

---

## 十六、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;"><p class="d-p"><strong>必做作业</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0 / 5</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#0d9488;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **运行多阶段工单流水线**

      <div class="d-caption">验收标准：至少输入4种不同类型的工单，记录中间状态和最终结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **完成8项自动化测试**

      <div class="d-caption">验收标准：保存实际测试结果，确认非法输出会导致流水线中断。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **增加影响范围冲突测试**

      <div class="d-caption">验收标准：例如只有财务部门的一名员工无法连接VPN，分析现有Mock为什么可能判断错误。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **实现处理建议阶段**

      <div class="d-caption">验收标准：新增recommend阶段，只允许生成建议文本，不允许执行系统操作。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **增加阶段执行耗时**

      <div class="d-caption">验收标准：使用time.perf_counter记录各阶段耗时，成功和失败均需记录。</div>
    </span></label></div>
```

### 选做作业

接入真实大模型，分别实现单次 Prompt 工单处理和多阶段工单处理。

使用同一批至少 20 条独立测试工单，比较准确率、合法输出率、人工审核触发正确率、Token 消耗和平均延迟。

不要预设多阶段方案一定更好，让评测结果决定架构选择。

## 十七、知识自测

提交并查看答案

## 十八、参考资料

以下资料适合进一步理解任务分解、提示词链和工作流设计。

| 资料 | 阅读重点 |
|---|---|
| [Anthropic：Building Effective Agents](https://www.anthropic.com/research/building-effective-agents) | Prompt Chaining、Routing、Parallelization、工作流与 Agent 的区别 |
| [Least-to-Most Prompting Enables Complex Reasoning in Large Language Models](https://arxiv.org/abs/2205.10625) | 将复杂问题分解为较简单的子问题 |
| [Decomposed Prompting: A Modular Approach for Solving Complex Tasks](https://arxiv.org/abs/2210.02406) | 模块化任务分解 |
| [Python dataclasses 官方文档](https://docs.python.org/3.11/library/dataclasses.html) | 任务状态数据结构 |
| [Python unittest 官方文档](https://docs.python.org/3.11/library/unittest.html) | 自动化测试 |

**资料核验说明：** 本课编写日期为 2026 年 12 月 12 日。上述资料是相关的公开论文和官方文档，但本次未能进行实时检索和逐篇核验，不应视为已完成独立文献调研。
