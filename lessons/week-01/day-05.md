---
lesson: 5
week: 1
day: 5
title: "结构化输出 JSON——让大模型真正接入业务程序"
license: CC-BY-NC-SA-4.0
---
# 第 05 课：结构化输出 JSON——让大模型真正接入业务程序
```widget
<div class="d-row" style="align-items:center;justify-content:between;"><div class="d-caption">W1 · Day 5 · 大模型基础篇</div><p class="d-p"><strong>5 / 84 课</strong></p></div>
```

```widget
<div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">预计学习时间</div>
      <strong>75 分钟</strong>
    </div><div class="d-grid-item">
      <div class="d-caption">学习难度</div>
      <strong>入门进阶</strong>
    </div><div class="d-grid-item">
      <div class="d-caption">必需 API 费用</div>
      <strong>0 元</strong>
    </div></div>
```

上一节课，我们学习了 Prompt、角色消息和 Chat Template，解决了如何将业务指令传递给大语言模型的问题。

今天，我们反过来研究：**如何将大语言模型生成的内容，可靠地交给传统软件系统处理？**

如果这个问题解决不了，那么大模型就只能作为一个聊天助手，很难真正融入企业业务流程。

结构化输出是从 LLM 应用走向 Agent 系统的关键基础，也是后面学习 Tool Calling、MCP、任务规划和多 Agent 协作的前置知识。

---

## 一、学习目标

- 理解 JSON、JSON Schema、JSON Mode、Structured Outputs 的区别及底层原理。
- 理解约束解码如何限制模型生成的 Token，以及为什么结构正确不代表业务正确。
- 实现一个具有结构校验、业务校验、有限重试和人工处理机制的企业工单解析模块。

## 二、为什么需要结构化输出？

### 2.1 传统软件与大模型之间的矛盾

假设我们正在开发一个企业 IT 工单系统。

员工提交了以下故障描述：

> 今天上午开始，公司 VPN 一直连接不上，整个财务部门都无法访问内部系统。

我们要求大模型分析故障。

它可能返回：

> 根据您的描述，这应该属于 VPN 网络故障。由于整个财务部门都受到影响，建议将工单设置为高优先级，并联系 IT 运维人员处理。

作为人类，我们很容易理解这段话。

但对于程序来说，如何提取故障类别？如何确定优先级？如何决定是否进入人工处理队列？

```svg
<svg viewBox="0 0 340 292" width="100%">
    <rect x="30" y="5" width="280" height="43" rx="8" fill="#64748b" fill-opacity=".1" stroke="#64748b"></rect>
    <text x="170" y="22" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">员工自然语言描述</text>
    <text x="170" y="37" font-size="10" text-anchor="middle" fill="currentColor">整个财务部门 VPN 无法连接</text>
    <path d="M170 48 V68" stroke="#94a3b8"></path>
    <rect x="90" y="68" width="160" height="36" rx="8" fill="#7c3aed" fill-opacity=".12" stroke="#7c3aed"></rect>
    <text x="170" y="90" text-anchor="middle" font-size="13" font-weight="bold" fill="#7c3aed">大语言模型</text>
    <path d="M170 104 V120 H85 V135 M170 120 H255 V135" stroke="#94a3b8" fill="none"></path>
    <rect x="5" y="135" width="160" height="76" rx="8" fill="#dc2626" fill-opacity=".06" stroke="#dc2626"></rect>
    <text x="85" y="154" text-anchor="middle" font-size="12" font-weight="bold" fill="#dc2626">自然语言输出</text>
    <text x="85" y="173" text-anchor="middle" font-size="10" fill="currentColor">可能属于网络故障</text>
    <text x="85" y="189" text-anchor="middle" font-size="10" fill="currentColor">建议尽快处理……</text>
    <rect x="175" y="135" width="160" height="76" rx="8" fill="#0d9488" fill-opacity=".06" stroke="#0d9488"></rect>
    <text x="255" y="154" text-anchor="middle" font-size="12" font-weight="bold" fill="#0d9488">结构化输出</text>
    <text x="255" y="173" text-anchor="middle" font-size="10" fill="currentColor">category: vpn</text>
    <text x="255" y="189" text-anchor="middle" font-size="10" fill="currentColor">priority: high</text>
    <path d="M85 211 V230 M255 211 V230" stroke="#94a3b8"></path>
    <rect x="5" y="230" width="160" height="52" rx="8" fill="#dc2626" fill-opacity=".06" stroke="#dc2626"></rect>
    <text x="85" y="251" text-anchor="middle" font-size="12" fill="#dc2626">难以稳定解析</text>
    <text x="85" y="268" text-anchor="middle" font-size="10" fill="currentColor">需要额外提取逻辑</text>
    <rect x="175" y="230" width="160" height="52" rx="8" fill="#0d9488" fill-opacity=".06" stroke="#0d9488"></rect>
    <text x="255" y="251" text-anchor="middle" font-size="12" fill="#0d9488">程序可读取字段</text>
    <text x="255" y="268" text-anchor="middle" font-size="10" fill="currentColor">校验后进入业务流程</text>
  </svg>
```

传统程序需要明确的数据类型、字段和接口契约，而大模型默认生成的是具有不确定性的 Token 序列。

结构化输出就是连接这两种计算方式的桥梁。

### 2.2 结构化输出在 Agent 中的应用

| Agent 能力 | 结构化输出的用途 |
|---|---|
| 工单助手 | 提取故障类型、影响范围 |
| Tool Calling | 生成工具名称和调用参数 |
| 任务规划 | 生成任务列表及依赖关系 |
| RAG | 返回答案、引用和来源 |
| 多 Agent 协作 | 传递任务及执行结果 |
| 企业审批 | 生成待审核的业务数据 |
| 自动化评测 | 返回评分及失败原因 |

以后我们开发 Agent 时，会频繁遇到结构化输出。

---

## 三、JSON 与 JSON Schema

### 3.1 JSON 是数据，Schema 是数据契约

你有软件开发经验，应该已经熟悉 JSON。我们不需要花太多时间学习它的语法，而是重点理解它在 LLM 应用中的作用。

下面是一份工单数据：

```json
{
  "category": "vpn",
  "priority": "high",
  "scope": "department",
  "summary": "财务部门无法连接VPN",
  "needs_human": true
}
```

但是，下面这些内容也是合法的 JSON：

```json
{
  "category": 123,
  "priority": "超级紧急"
}
```

```json
{
  "hello": "world"
}
```

```json
[]
```

它们都可以符合 JSON 语法，但不一定符合我们的业务接口要求。

因此，需要引入 JSON Schema。

### 3.2 JSON Schema 是什么？

JSON Schema 是一种用于描述和验证 JSON 数据结构的规范。

我们可以定义字段名称、数据类型、必填字段、枚举范围、额外字段限制以及嵌套对象等规则。

以下是今天的工单 Schema：

```json
{
  "type": "object",
  "properties": {
    "category": {
      "type": "string",
      "enum": ["vpn", "network", "account", "unknown"]
    },
    "priority": {
      "type": "string",
      "enum": ["low", "medium", "high"]
    },
    "scope": {
      "type": "string",
      "enum": ["individual", "department", "company", "unknown"]
    },
    "summary": {
      "type": "string"
    },
    "needs_human": {
      "type": "boolean"
    }
  },
  "required": [
    "category",
    "priority",
    "scope",
    "summary",
    "needs_human"
  ],
  "additionalProperties": false
}
```

### 3.3 核心关键字

| 关键字 | 作用 |
|---|---|
| `type` | 限制数据类型 |
| `properties` | 定义对象字段 |
| `required` | 指定必填字段 |
| `enum` | 限定允许的值 |
| `additionalProperties` | 控制未声明字段 |
| `items` | 定义数组元素 |
| `minimum` | 限制数值下界 |
| `minLength` | 限制字符串最小长度 |
| `anyOf` | 满足至少一个候选 Schema |

一个容易忽略的知识点：仅仅在 `properties` 中声明字段，并不意味着这个字段必须存在；必填要求需要单独定义。JSON Schema 默认也允许额外字段，除非通过相应规则进行限制。

### 3.4 在线结构校验实验

下面是一个针对本课工单 Schema 编写的简化校验器。你可以直接修改 JSON，观察不同错误的表现。

**工单 JSON 校验实验室**

```widget
<div class="d-row" style="flex-wrap:wrap;"><button class="d-btn d-btn-outline" type="button"  data-bsid="b1">正确示例</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b2">语法错误</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b3">结构错误</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b4">业务错误</button></div>
```

执行校验

教学用固定 Schema 校验器，不是通用 JSON Schema 实现，也不调用大模型。

重点观察「业务错误」示例。你会发现，即使 JSON 和 Schema 都通过了校验，数据仍然可能违反企业业务规则。

---

## 四、大模型如何生成结构化数据？

目前常见的实现方式可以分为三个层次。

### 4.1 方式一：通过 Prompt 要求模型返回 JSON

我们可以在 System Prompt 中加入：

```text
请分析员工提交的IT故障描述。

仅返回JSON对象，不要添加Markdown代码块，
不要输出任何额外解释。

必须包含：
category、priority、scope、
summary、needs_human。
```

这种方式最简单，不需要模型提供专门的结构化输出能力。

但是模型仍然可能生成：

```text
以下是分析结果：

{"category": "vpn", "priority": "high"}
```

也可能出现字段缺失、类型错误、非法枚举值或输出截断。

因为我们只是通过 Prompt 改变模型生成内容的倾向，并没有从生成机制上强制它遵守数据结构。

### 4.2 方式二：JSON Mode

部分模型服务提供 JSON Mode。

例如，OpenAI Chat Completions 接口支持类似配置：

```json
{
  "response_format": {
    "type": "json_object"
  }
}
```

这种方式主要解决 JSON 格式合法性问题，但不会自动保证输出满足指定的业务 Schema，应用还需要处理不完整响应等异常情况。

### 4.3 方式三：Structured Outputs

Structured Outputs 可以进一步限制模型输出，使成功完成且未拒绝的响应符合受支持的 Schema。

以 OpenAI Responses API 为例，其配置结构为：

```json
{
  "text": {
    "format": {
      "type": "json_schema",
      "name": "it_ticket",
      "strict": true,
      "schema": {}
    }
  }
}
```

实际使用时，需要将 `schema` 替换为完整的工单 Schema。

这里展示的是 REST API 配置片段，不是完整请求。具体模型支持情况和 Schema 子集限制，需要以供应商文档为准。

### 4.4 三种方式对比

| 能力 | Prompt | JSON Mode | Structured Outputs |
|---|---|---|---|
| 引导生成 JSON | 支持 | 支持 | 支持 |
| JSON 语法约束 | 弱 | 强 | 强 |
| 字段类型约束 | 弱 | 无指定 Schema 保证 | 支持 |
| 必填字段约束 | 弱 | 无指定 Schema 保证 | 支持 |
| 枚举值约束 | 弱 | 无指定 Schema 保证 | 支持 |
| 业务真实性保证 | 无 | 无 | 无 |
| 独立业务校验 | 必须 | 必须 | 必须 |

在企业应用中，应该优先考虑模型原生结构化输出能力，同时保留应用层的独立验证机制。

---

## 五、底层原理：约束解码 Constrained Decoding

这是今天最重要的 AI 原理知识。

### 5.1 回顾普通文本生成

第二节课我们学习过，大模型每次生成一个 Token。

其基本过程是：

```svg
<svg viewBox="0 0 340 100" width="100%">

      <rect x="4" y="8" width="74" height="48" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="41" y="27" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">输入</text>
      <text x="41" y="43" font-size="10" text-anchor="middle" fill="currentColor">上下文</text>

      <rect x="90" y="8" width="74" height="48" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="127" y="27" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">模型</text>
      <text x="127" y="43" font-size="10" text-anchor="middle" fill="currentColor">Logits</text>

      <rect x="176" y="8" width="74" height="48" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="213" y="27" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">采样</text>
      <text x="213" y="43" font-size="10" text-anchor="middle" fill="currentColor">选择Token</text>

      <rect x="262" y="8" width="74" height="48" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="299" y="27" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">输出</text>
      <text x="299" y="43" font-size="10" text-anchor="middle" fill="currentColor">追加Token</text>

      <path d="M78 32 H90 l-4 -4 m4 4 l-4 4" stroke="#94a3b8" fill="none"></path>

      <path d="M164 32 H176 l-4 -4 m4 4 l-4 4" stroke="#94a3b8" fill="none"></path>

      <path d="M250 32 H262 l-4 -4 m4 4 l-4 4" stroke="#94a3b8" fill="none"></path>

    <path d="M299 56 V83 H41 V56" fill="none" stroke="#94a3b8" stroke-dasharray="4 3"></path>
    <text x="170" y="77" text-anchor="middle" font-size="10" fill="currentColor">重复生成</text>
  </svg>
```

假设当前已经生成：

```json
{"priority":
```

模型接下来可能产生各种候选 Token。

普通解码主要依据模型计算的概率分布，以及 Temperature、Top-p 等采样策略决定输出。

但如果我们知道 `priority` 只允许三个枚举值，是否可以直接禁止不合法的候选 Token？

这就是约束解码的基本思想。

### 5.2 约束解码的交互实验

```widget
<div class="d-box d-card" style=""><p class="d-p"><strong>Token 概率过滤模拟器</strong></p><div class="d-box" style="background:var(--d-code-bg);border-radius:6px;padding:calc(var(--d-unit) * 2);"><span style="white-space:pre-wrap;word-break:break-word;display:block;font-family:"SF Mono",Menlo,Consolas,monospace;line-height:1.55;">{"priority": ▌</span></div><label class="d-choice d-checkbox d-check sel" data-cbid="c1" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>启用枚举约束</span></label><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*2);"><div class="d-box" style="width:76px;padding:0;margin:0;"><span style="font-size:.86em;">"high"</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:22px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:50%;height:22px;border-radius:4px;"></div></div><div class="d-box" style="width:44px;padding:0;margin:0;text-align:right;"><span style="font-size:.86em;font-variant-numeric:tabular-nums;">50.0%</span></div><span class="d-icon" style="color:#16a34a;">✅</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*2);"><div class="d-box" style="width:76px;padding:0;margin:0;"><span style="font-size:.86em;">"medium"</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:22px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:33.33333333333333%;height:22px;border-radius:4px;"></div></div><div class="d-box" style="width:44px;padding:0;margin:0;text-align:right;"><span style="font-size:.86em;font-variant-numeric:tabular-nums;">33.3%</span></div><span class="d-icon" style="color:#16a34a;">✅</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*2);"><div class="d-box" style="width:76px;padding:0;margin:0;"><span style="font-size:.86em;">"low"</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:22px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:16.666666666666664%;height:22px;border-radius:4px;"></div></div><div class="d-box" style="width:44px;padding:0;margin:0;text-align:right;"><span style="font-size:.86em;font-variant-numeric:tabular-nums;">16.7%</span></div><span class="d-icon" style="color:#16a34a;">✅</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*2);"><div class="d-box" style="width:76px;padding:0;margin:0;"><span style="font-size:.86em;">"urgent"</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:22px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#dc2626;width:0%;height:22px;border-radius:4px;"></div></div><div class="d-box" style="width:44px;padding:0;margin:0;text-align:right;"><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.0%</span></div><span class="d-icon" style="color:#dc2626;">🚫</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*2);"><div class="d-box" style="width:76px;padding:0;margin:0;"><span style="font-size:.86em;">123</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:22px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#dc2626;width:0%;height:22px;border-radius:4px;"></div></div><div class="d-box" style="width:44px;padding:0;margin:0;text-align:right;"><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.0%</span></div><span class="d-icon" style="color:#dc2626;">🚫</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*2);"><div class="d-box" style="width:76px;padding:0;margin:0;"><span style="font-size:.86em;">true</span></div><div class="d-box d-col d-bar" style="background:var(--d-track);height:22px;border-radius:4px;flex:1 1 0%;"><div class="d-box d-bar" style="background:#dc2626;width:0%;height:22px;border-radius:4px;"></div></div><div class="d-box" style="width:44px;padding:0;margin:0;text-align:right;"><span style="font-size:.86em;font-variant-numeric:tabular-nums;">0.0%</span></div><span class="d-icon" style="color:#dc2626;">🚫</span></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">合法候选概率总和</div>
      <div class="d-title" style="font-size:1.28em">100%</div>
    </div><div class="d-grid-item">
      <div class="d-caption">非法候选概率总和</div>
      <div class="d-title" style="font-size:1.28em">0%</div>
    </div></div><div class="d-caption">教学模拟数据。为了直观展示原理，将完整枚举字符串视为候选项；真实模型通常需要多个 Token 才能生成一个字段值。</div></div>
```

开启约束后，非法候选的概率被置零，剩余合法候选重新归一化。

注意，这并不是让模型突然变聪明了，而是限制了它可以生成的内容范围。

### 5.3 数学原理

设当前上下文为 $h$，允许生成的 Token 集合为 $A(h)$。

普通模型输出的概率分布为：

$$
P(t\mid h)
$$

施加约束后的简化概率分布为：

$$
P'(t\mid h)=
\begin{cases}
\frac{P(t\mid h)}
{\sum_{u\in A(h)}P(u\mid h)},&t\in A(h)\\
0,&t\notin A(h)
\end{cases}
$$

在工程实现中，也可以在 Softmax 之前将不合法 Token 的 Logit 设置为负无穷。

### 5.4 系统如何知道哪些 Token 合法？

一种常见实现思路是将支持的 Schema 转换为可用于约束生成的语法或解析状态，再根据已经生成的内容计算允许的后续 Token。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 370" width="100%">

      <rect x="12" y="5" width="272" height="45" rx="7" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="148" y="23" text-anchor="middle" font-size="12" font-weight="bold" fill="#2563eb">JSON Schema</text>
      <text x="148" y="39" text-anchor="middle" font-size="10" fill="currentColor">定义字段、类型与结构</text>

      <rect x="12" y="68" width="272" height="45" rx="7" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
      <text x="148" y="86" text-anchor="middle" font-size="12" font-weight="bold" fill="#7c3aed">语法规则 / 解析状态</text>
      <text x="148" y="102" text-anchor="middle" font-size="10" fill="currentColor">表示允许出现的输出结构</text>

      <rect x="12" y="131" width="272" height="45" rx="7" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
      <text x="148" y="149" text-anchor="middle" font-size="12" font-weight="bold" fill="#7c3aed">计算合法 Token 集合</text>
      <text x="148" y="165" text-anchor="middle" font-size="10" fill="currentColor">结合当前输出前缀和词表</text>

      <rect x="12" y="194" width="272" height="45" rx="7" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
      <text x="148" y="212" text-anchor="middle" font-size="12" font-weight="bold" fill="#d97706">Logit Mask</text>
      <text x="148" y="228" text-anchor="middle" font-size="10" fill="currentColor">屏蔽不合法候选</text>

      <rect x="12" y="257" width="272" height="45" rx="7" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
      <text x="148" y="275" text-anchor="middle" font-size="12" font-weight="bold" fill="#0d9488">采样并生成 Token</text>
      <text x="148" y="291" text-anchor="middle" font-size="10" fill="currentColor">更新输出和解析状态</text>

      <path d="M148 50 V68 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M148 113 V131 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M148 176 V194 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M148 239 V257 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M148 302 V320 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

    <rect x="12" y="320" width="272" height="42" rx="7" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
    <text x="148" y="337" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">完成结构化输出</text>
    <text x="148" y="352" text-anchor="middle" font-size="10" fill="currentColor">仍需检查响应状态和业务规则</text>
    <path d="M284 280 H322 V153 H284" fill="none" stroke="#94a3b8" stroke-dasharray="4 3"></path>
    <text x="316" y="220" font-size="10" fill="currentColor" transform="rotate(-90 316 220)">未完成则循环</text>
  </svg><div class="d-caption">通用约束解码原理示意，不代表所有模型供应商的具体内部实现。</div></div>
```

2023 年 EMNLP 论文《Grammar-Constrained Decoding for Structured NLP Tasks without Finetuning》研究了如何利用形式语法约束语言模型输出，并将其应用于信息抽取、实体消歧和句法分析等任务。

### 5.5 为什么不直接让模型生成任意内容，再解析？

两种方法都可以使用，但成本和可靠性不同。

假设一个模型每次生成合格数据的概率为 80%，且各次尝试独立，那么最多尝试三次，至少成功一次的理论概率为：

$$
1-(1-0.8)^3=99.2\%
$$

但真实模型的错误通常并不独立。如果 Prompt 本身存在歧义，或者模型根本无法理解任务，连续重试可能重复同样的错误。

因此，重试不是万能解决方案。

约束解码能够减少部分格式错误，却仍然不能解决全部语义错误。

---

## 六、结构正确不代表内容正确

这是企业 Agent 开发中必须建立的认知。

假设员工描述的是：

```text
我的电脑无法登录VPN。
```

模型返回：

```json
{
  "category": "vpn",
  "priority": "high",
  "scope": "company",
  "summary": "全公司VPN系统瘫痪",
  "needs_human": true
}
```

这份数据可能通过 JSON Schema 校验，甚至通过我们设计的业务规则校验。

但是，它错误地扩大了故障影响范围。

因此，需要区分四个不同层次的正确性。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:#64748b12;width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><div class="d-title" style="font-size:1.14em">01</div></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>语法正确性</strong></p><div class="d-caption">是否能够解析为合法 JSON？</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:#2563eb12;width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><div class="d-title" style="font-size:1.14em">02</div></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>结构正确性</strong></p><div class="d-caption">是否符合 Schema 和数据类型？</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:#7c3aed12;width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><div class="d-title" style="font-size:1.14em">03</div></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>业务正确性</strong></p><div class="d-caption">是否符合企业业务规则？</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:#0d948812;width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><div class="d-title" style="font-size:1.14em">04</div></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>事实正确性</strong></p><div class="d-caption">内容是否与真实业务数据一致？</div></div></div></div>
```

Structured Outputs 主要解决前两个层次的问题。

业务规则需要传统程序验证，事实正确性则需要原始输入、可信业务系统、知识库或者人工审核来验证。

---

## 七、企业案例：智能 IT 工单分类器

### 7.1 业务流程

我们继续沿用前几节课的企业 IT 服务台项目。

今天的目标不是让 Agent 自动修复故障，而是实现一个可以将员工自然语言转换为工单草稿的模块。

```svg
<svg viewBox="0 0 340 420" width="100%">

      <rect x="10" y="5" width="230" height="43" rx="7" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
      <text x="125" y="22" text-anchor="middle" font-size="12" font-weight="bold" fill="#64748b">员工故障描述</text>
      <text x="125" y="37" text-anchor="middle" font-size="10" fill="currentColor">自然语言输入</text>

      <rect x="10" y="65" width="230" height="43" rx="7" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="125" y="82" text-anchor="middle" font-size="12" font-weight="bold" fill="#2563eb">Prompt 与 Messages</text>
      <text x="125" y="97" text-anchor="middle" font-size="10" fill="currentColor">复用 Day04 消息管理思想</text>

      <rect x="10" y="125" width="230" height="43" rx="7" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
      <text x="125" y="142" text-anchor="middle" font-size="12" font-weight="bold" fill="#7c3aed">LLM / MockModel</text>
      <text x="125" y="157" text-anchor="middle" font-size="10" fill="currentColor">生成工单 JSON</text>

      <rect x="10" y="185" width="230" height="43" rx="7" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
      <text x="125" y="202" text-anchor="middle" font-size="12" font-weight="bold" fill="#d97706">JSON 与 Schema 校验</text>
      <text x="125" y="217" text-anchor="middle" font-size="10" fill="currentColor">检查格式、类型和字段</text>

      <rect x="10" y="245" width="230" height="43" rx="7" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
      <text x="125" y="262" text-anchor="middle" font-size="12" font-weight="bold" fill="#d97706">独立业务规则校验</text>
      <text x="125" y="277" text-anchor="middle" font-size="10" fill="currentColor">检查优先级、人工处理要求</text>

      <path d="M125 48 V65 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M125 108 V125 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M125 168 V185 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M125 228 V245 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M125 288 V305 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

    <rect x="10" y="305" width="230" height="43" rx="7" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
    <text x="125" y="322" text-anchor="middle" font-size="12" font-weight="bold" fill="#0d9488">生成待审核工单</text>
    <text x="125" y="337" text-anchor="middle" font-size="10" fill="currentColor">不直接执行账号或系统操作</text>
    <rect x="252" y="195" width="82" height="55" rx="6" fill="#dc2626" fill-opacity=".08" stroke="#dc2626"></rect>
    <text x="293" y="216" text-anchor="middle" font-size="11" fill="#dc2626">有限重试</text>
    <text x="293" y="233" text-anchor="middle" font-size="10" fill="currentColor">最多3次</text>
    <path d="M240 207 H252 M240 266 H293 V250 M293 195 V146 H240" stroke="#dc2626" stroke-dasharray="4 3" fill="none"></path>
    <path d="M293 250 V380 H240" stroke="#dc2626" fill="none"></path>
    <rect x="10" y="365" width="230" height="43" rx="7" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
    <text x="125" y="382" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">人工处理队列</text>
    <text x="125" y="397" text-anchor="middle" font-size="10" fill="currentColor">保留失败原因，不伪造结果</text>
  </svg>
```

### 7.2 制定业务规则

以下规则是为了课程实践而设计的虚拟企业规则，不代表所有企业的真实工单政策。

| 场景 | 处理规则 |
|---|---|
| 个人 VPN 故障 | 根据情况确定优先级 |
| 部门级故障 | 高优先级，必须人工处理 |
| 公司级故障 | 高优先级，必须人工处理 |
| 账号问题 | 必须人工处理 |
| 故障类型未知 | 必须人工处理 |
| 影响范围未知 | 必须人工处理 |
| 摘要为空 | 拒绝该结果 |
| 连续校验失败 | 进入人工处理队列 |

模型负责理解员工描述、提取字段、提出分类建议。

传统程序负责验证结构、执行规则、控制重试次数和决定是否接受结果。

---

## 八、代码实践：实现结构化输出模块

### 8.1 项目结构

```text
ai-agent-course/
├── day01/
├── day02/
├── day03/
├── day04/
└── day05/
    ├── requirements.txt
    ├── schema.py
    ├── extractor.py
    ├── demo.py
    └── test_day05.py
```

本节采用独立模块设计，不强制依赖前几课的具体文件，避免前期代码尚未完成时无法运行。下一课会将消息管理器和结构化输出模块接入统一的模型客户端。

### 8.2 安装依赖

环境要求：Python 3.11+。

```bash
mkdir -p day05
cd day05

python3 -m venv .venv
source .venv/bin/activate
```

文件：`requirements.txt`

```text
jsonschema==4.26.0
```

安装：

```bash
pip install -r requirements.txt
```

这里选择固定版本，方便复现实验，不声称它是最新版本。

本课不需要模型 API Key。

### 8.3 定义 Schema 与业务校验器

文件：`schema.py`

```python
import json

from jsonschema import Draft202012Validator

TICKET_SCHEMA = {
    "type": "object",
    "properties": {
        "category": {
            "type": "string",
            "enum": [
                "vpn", "network",
                "account", "unknown"
            ],
        },
        "priority": {
            "type": "string",
            "enum": ["low", "medium", "high"],
        },
        "scope": {
            "type": "string",
            "enum": [
                "individual", "department",
                "company", "unknown"
            ],
        },
        "summary": {
            "type": "string",
        },
        "needs_human": {
            "type": "boolean",
        },
    },
    "required": [
        "category",
        "priority",
        "scope",
        "summary",
        "needs_human",
    ],
    "additionalProperties": False,
}

Draft202012Validator.check_schema(
    TICKET_SCHEMA
)

validator = Draft202012Validator(
    TICKET_SCHEMA
)

class OutputError(ValueError):
    pass

def reject_duplicate_keys(pairs):
    result = {}

    for key, value in pairs:
        if key in result:
            raise OutputError(
                f"重复字段: {key}"
            )

        result[key] = value

    return result

def reject_constant(value):
    raise OutputError(
        f"非法JSON常量: {value}"
    )

def parse_ticket(raw):
    if not isinstance(raw, str):
        raise OutputError("输出必须是字符串")

    if len(raw) > 20000:
        raise OutputError("输出超过长度限制")

    try:
        data = json.loads(
            raw,
            object_pairs_hook=reject_duplicate_keys,
            parse_constant=reject_constant,
        )

    except (json.JSONDecodeError, RecursionError) as e:
        raise OutputError("JSON语法错误") from e

    errors = list(
        validator.iter_errors(data)
    )

    if errors:
        raise OutputError(
            "Schema校验失败: "
            + errors[0].message
        )

    validate_business_rules(data)

    return data

def validate_business_rules(data):
    if not data["summary"].strip():
        raise OutputError("摘要不能为空")

    if len(data["summary"]) > 500:
        raise OutputError("摘要超过长度限制")

    if data["scope"] in {
        "department", "company"
    }:
        if data["priority"] != "high":
            raise OutputError(
                "大范围故障必须为高优先级"
            )

        if not data["needs_human"]:
            raise OutputError(
                "大范围故障必须人工处理"
            )

    if (
        data["category"] in {
            "unknown", "account"
        }
        or data["scope"] == "unknown"
    ) and not data["needs_human"]:
        raise OutputError(
            "未知故障或账号问题必须人工处理"
        )
```

### 8.4 为什么要拒绝重复字段？

观察下面的数据：

```json
{
  "priority": "low",
  "priority": "high"
}
```

一些 JSON 解析器会保留最后一个值，一些实现可能有不同的处理方式。

Python 默认的 `json.loads()` 通常会保留最后一个值。

如果不同服务采用不同的解析行为，就可能导致数据理解不一致。

所以，我们在解析阶段主动拒绝重复字段。同时拒绝 Python JSON 解析器默认可能接受的 `NaN`、`Infinity` 等非标准常量。

这属于应用层的防御性编程，而不是依赖大模型保证所有输入都正确。

---

## 九、实现模型适配器与有限重试

文件：`extractor.py`

```python
import json
from dataclasses import dataclass
from typing import Protocol

from schema import (
    TICKET_SCHEMA,
    OutputError,
    parse_ticket,
)

SYSTEM_PROMPT = """
你是企业IT工单分类助手。

根据员工描述提取工单字段，
不要编造故障影响范围。

信息不足时使用unknown。
部门级和公司级故障必须设置high，
并设置needs_human为true。

账号问题和未知问题必须转人工。

仅返回符合指定Schema的JSON。
不要声称已执行任何实际操作。
""".strip()

class ModelClient(Protocol):
    def generate(
        self,
        messages: list[dict],
        schema: dict,
    ) -> str:
        ...

class MockModel:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.calls = 0

    def generate(self, messages, schema):
        self.calls += 1
        return next(self.responses)

@dataclass
class ExtractionResult:
    status: str
    ticket: dict | None
    attempts: int
    errors: list[str]

class TicketExtractor:
    def __init__(self, model, max_attempts=3):
        if not 1 <= max_attempts <= 5:
            raise ValueError("重试次数不合法")

        self.model = model
        self.max_attempts = max_attempts

    def extract(self, description):
        if not isinstance(description, str):
            raise TypeError("描述必须为字符串")

        if not description.strip():
            raise ValueError("故障描述不能为空")

        errors = []

        for attempt in range(
            1, self.max_attempts + 1
        ):
            messages = [
                {
                    "role": "system",
                    "content": (
                        SYSTEM_PROMPT
                        + "\nSchema:\n"
                        + json.dumps(
                            TICKET_SCHEMA,
                            ensure_ascii=False,
                        )
                    ),
                },
                {
                    "role": "user",
                    "content": description,
                },
            ]

            if errors:
                messages.append({
                    "role": "user",
                    "content": (
                        "上一次输出未通过校验。"
                        "请重新生成完整工单JSON，"
                        "严格遵守Schema和业务规则。"
                    ),
                })

            raw = self.model.generate(
                messages,
                TICKET_SCHEMA,
            )

            try:
                ticket = parse_ticket(raw)

                return ExtractionResult(
                    status="validated",
                    ticket=ticket,
                    attempts=attempt,
                    errors=errors,
                )

            except OutputError as e:
                errors.append(str(e))

        return ExtractionResult(
            status="manual_review",
            ticket=None,
            attempts=self.max_attempts,
            errors=errors,
        )
```

### 9.1 为什么要定义 ModelClient？

```text
class ModelClient(Protocol):
    ...
```

它定义了模型客户端需要具备的能力。

业务模块只关心：

```text
输入：Messages + Schema
输出：模型生成的文本
```

至于底层使用 OpenAI、DeepSeek、本地模型还是 MockModel，不应该影响工单校验逻辑。

```svg
<svg viewBox="0 0 340 185" width="100%">
    <rect x="70" y="5" width="200" height="40" rx="7" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
    <text x="170" y="29" font-size="13" text-anchor="middle" font-weight="bold" fill="currentColor">TicketExtractor</text>
    <path d="M170 45 V65" stroke="#94a3b8"></path>
    <rect x="70" y="65" width="200" height="40" rx="7" fill="#7c3aed" fill-opacity=".1" stroke="#7c3aed"></rect>
    <text x="170" y="89" font-size="13" text-anchor="middle" font-weight="bold" fill="currentColor">ModelClient 接口</text>
    <path d="M170 105 V120 H56 V135 M170 120 V135 M170 120 H284 V135" stroke="#94a3b8" fill="none"></path>

      <rect x="3" y="135" width="106" height="43" rx="7" fill="#0d9488" fill-opacity=".07" stroke="#0d9488"></rect>
      <text x="56" y="152" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">MockModel</text>
      <text x="56" y="168" font-size="10" text-anchor="middle" fill="currentColor">本课实现</text>

      <rect x="117" y="135" width="106" height="43" rx="7" fill="#0d9488" fill-opacity=".07" stroke="#0d9488"></rect>
      <text x="170" y="152" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">云端模型</text>
      <text x="170" y="168" font-size="10" text-anchor="middle" fill="currentColor">后续实现</text>

      <rect x="231" y="135" width="106" height="43" rx="7" fill="#0d9488" fill-opacity=".07" stroke="#0d9488"></rect>
      <text x="284" y="152" font-size="11" font-weight="bold" text-anchor="middle" fill="currentColor">本地模型</text>
      <text x="284" y="168" font-size="10" text-anchor="middle" fill="currentColor">后续扩展</text>

  </svg>
```

这实际上就是传统软件开发中的依赖倒置思想。

后续第 06 课，我们会实现真正的模型 API 客户端。

### 9.2 为什么重试必须有限？

假设一个 Agent 无限制地重试：

```python
while True:
    result = model.generate(...)
```

如果模型始终无法产生合法数据，就可能造成 API 费用持续增长、请求超时和服务资源被占用。

因此，每个 Agent 模块都应该具有明确的终止条件。

今天规定最多尝试三次，失败后进入人工处理。

需要注意，本课只实现输出校验失败的重试。网络异常、限流、模型拒绝和响应截断需要真实模型适配器提供额外的状态处理机制，不能直接混为一类。

---

## 十、运行完整案例

文件：`demo.py`

```python
import json
from dataclasses import asdict

from extractor import (
    MockModel,
    TicketExtractor,
)

valid_ticket = {
    "category": "vpn",
    "priority": "high",
    "scope": "department",
    "summary": "财务部门无法连接VPN",
    "needs_human": True,
}

def main():
    description = (
        "今天上午开始，公司VPN连接不上，"
        "整个财务部门都无法访问内部系统。"
    )

    model = MockModel([
        "这是一个VPN故障。",
        json.dumps({
            **valid_ticket,
            "priority": "low",
        }),
        json.dumps(
            valid_ticket,
            ensure_ascii=False,
        ),
    ])

    extractor = TicketExtractor(
        model,
        max_attempts=3,
    )

    result = extractor.extract(
        description
    )

    print(
        json.dumps(
            asdict(result),
            ensure_ascii=False,
            indent=2,
        )
    )

if __name__ == "__main__":
    main()
```

执行：

```bash
python demo.py
```

预期输出：

```json
{
  "status": "validated",
  "ticket": {
    "category": "vpn",
    "priority": "high",
    "scope": "department",
    "summary": "财务部门无法连接VPN",
    "needs_human": true
  },
  "attempts": 3,
  "errors": [
    "JSON语法错误",
    "大范围故障必须为高优先级"
  ]
}
```

整个过程模拟了三次模型调用。

- **第一次生成：自然语言** JSON 语法校验失败 记录错误，重新请求模型。

- **第二次生成：合法 JSON** 业务规则校验失败 部门级故障被错误标记为低优先级。

- **第三次生成：合法工单** 通过语法、结构和业务校验 返回待审核工单，不自动执行操作。

MockModel 只是在按顺序返回预设响应，不是真正的大语言模型。这个实验验证的是我们的应用程序如何处理模型输出，而不是模型本身的理解能力。

---

## 十一、自动化测试

文件：`test_day05.py`

```python
import json
import unittest

from schema import (
    parse_ticket,
    OutputError,
)

from extractor import (
    MockModel,
    TicketExtractor,
)

class TicketTest(unittest.TestCase):

    def setUp(self):
        self.valid = {
            "category": "vpn",
            "priority": "high",
            "scope": "department",
            "summary": "VPN故障",
            "needs_human": True,
        }

    def encode(self, **changes):
        return json.dumps({
            **self.valid,
            **changes,
        })

    def test_valid(self):
        result = parse_ticket(self.encode())
        self.assertEqual(
            result["category"], "vpn"
        )

    def test_invalid_json(self):
        with self.assertRaises(OutputError):
            parse_ticket("普通文本")

    def test_missing_field(self):
        data = self.valid.copy()
        del data["summary"]

        with self.assertRaises(OutputError):
            parse_ticket(json.dumps(data))

    def test_wrong_type(self):
        with self.assertRaises(OutputError):
            parse_ticket(
                self.encode(needs_human="true")
            )

    def test_invalid_enum(self):
        with self.assertRaises(OutputError):
            parse_ticket(
                self.encode(priority="urgent")
            )

    def test_extra_field(self):
        with self.assertRaises(OutputError):
            parse_ticket(
                self.encode(admin=True)
            )

    def test_duplicate_key(self):
        with self.assertRaises(OutputError):
            parse_ticket(
                '{"priority":"low",'
                '"priority":"high"}'
            )

    def test_nonstandard_constant(self):
        with self.assertRaises(OutputError):
            parse_ticket('{"value":NaN}')

    def test_business_priority(self):
        with self.assertRaises(OutputError):
            parse_ticket(
                self.encode(priority="low")
            )

    def test_human_required(self):
        with self.assertRaises(OutputError):
            parse_ticket(
                self.encode(needs_human=False)
            )

    def test_empty_summary(self):
        with self.assertRaises(OutputError):
            parse_ticket(
                self.encode(summary=" ")
            )

    def test_retry_success(self):
        model = MockModel([
            "非法JSON",
            self.encode(priority="low"),
            self.encode(),
        ])

        result = TicketExtractor(
            model
        ).extract("部门VPN故障")

        self.assertEqual(
            result.status, "validated"
        )

        self.assertEqual(result.attempts, 3)
        self.assertEqual(len(result.errors), 2)
        self.assertEqual(model.calls, 3)

    def test_retry_exhausted(self):
        model = MockModel([
            "错误1", "错误2", "错误3"
        ])

        result = TicketExtractor(
            model
        ).extract("VPN故障")

        self.assertEqual(
            result.status, "manual_review"
        )

        self.assertIsNone(result.ticket)
        self.assertEqual(model.calls, 3)

if __name__ == "__main__":
    unittest.main()
```

执行：

```bash
python -m unittest -v
```

预期结果：

```text
Ran 13 tests

OK
```

这 13 项测试覆盖了正常输出、语法错误、结构错误、业务错误和重试终止等情况。

本次确认了执行环境中存在 `jsonschema 4.26.0`，但尚未实际保存并运行上述完整源码，因此测试结果仍属于预期结果，而不是实测结果。

---

## 十二、失败实验：为什么还需要事实校验？

我们来做一个更加重要的实验。

```widget
<div class="d-box d-card" style=""><p class="d-p"><strong>事实一致性实验</strong></p><div class="d-box" style="background:var(--d-code-bg);border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">员工原始描述</div><p class="d-p">我的电脑无法连接 VPN，其他同事是否正常暂不清楚。</p></div><span class="d-label">模型提取的影响范围</span><div class="d-radiogroup" data-rgid="c1" data-value="company" style=""><label class="d-choice d-radio" data-rval="individual"><span class="d-radio-dot"></span><span>个人</span></label><label class="d-choice d-radio" data-rval="department"><span class="d-radio-dot"></span><span>整个部门</span></label><label class="d-choice d-radio" data-rval="company"><span class="d-radio-dot"></span><span>整个公司</span></label><label class="d-choice d-radio" data-rval="unknown"><span class="d-radio-dot"></span><span>未知</span></label></div><span class="d-label">模型建议的优先级</span><div class="d-seg" data-sid="c2"><button class="d-seg-btn" type="button" data-sid="c2" data-val="low">低</button><button class="d-seg-btn" type="button" data-sid="c2" data-val="medium">中</button><button class="d-seg-btn sel" type="button" data-sid="c2" data-val="high">高</button></div><label class="d-choice d-checkbox d-check sel" data-cbid="c3" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>需要人工处理</span></label><hr class="d-divider"/><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><p class="d-p">JSON Schema 校验通过</p></div><div class="d-row" style=""><span class="d-icon" style="color:#16a34a;">✅</span><p class="d-p">业务规则校验通过</p></div><div class="d-row" style=""><span class="d-icon" style="color:#dc2626;">❌</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>事实一致性</strong></p><div class="d-caption">原始描述没有证据支持该影响范围。</div></div></div></div>
```

这个实验揭示了结构化输出的一个根本限制：

模型完全可以在合法的 Schema 中填入错误的信息。

在后续企业 Agent 项目中，我们需要引入证据字段、业务数据查询、来源追踪以及人工审核等机制。

---

## 十三、企业开发中的常见错误

| 错误做法 | 可能产生的问题 | 改进方式 |
|---|---|---|
| 直接解析模型返回文本 | JSON 解析失败 | 捕获异常 |
| 只校验 JSON 语法 | 字段缺失、类型错误 | JSON Schema |
| 只使用 Schema | 违反业务规则 | 独立业务校验 |
| 自动猜测缺失字段 | 产生虚假业务数据 | 使用 unknown 或 null |
| 无限重试 | 成本和延迟失控 | 限制次数 |
| 模型输出直接写数据库 | 错误数据污染业务系统 | 校验与审核 |
| 把模型拒绝当成格式错误 | 无意义地反复调用 | 独立处理拒绝状态 |
| 把模型输出当作可信命令 | 越权操作 | 独立授权机制 |

尤其要记住，`validated` 只表示通过了当前模块实现的校验，不代表工单内容已经得到事实确认，更不代表获得了执行权限。

---

## 十四、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;justify-content:between;"><p class="d-p"><strong>必做作业</strong></p><div class="d-caption">0 / 4</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **完成工单结构化输出模块**

      <span style="font-size:.86em;">创建全部五个文件，运行演示程序和13项单元测试。</span>

      <div class="d-caption">验收标准：测试全部通过，能够正确记录失败原因。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **扩展故障分类**

      <span style="font-size:.86em;">增加 hardware 和 software 两种故障类别。</span>

      <div class="d-caption">验收标准：Schema、Prompt、测试同步修改，原有测试继续通过。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **增加业务规则**

      <span style="font-size:.86em;">规定所有高优先级工单必须进入人工处理流程。</span>

      <div class="d-caption">验收标准：新增至少两个测试，分别覆盖允许和拒绝情况。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **实现重试失败处理**

      <span style="font-size:.86em;">模拟连续三次非法输出。</span>

      <div class="d-caption">验收标准：恰好调用三次模型，返回manual_review，不生成虚假工单。</div>
    </span></label><hr class="d-divider"/><p class="d-p"><strong>选做作业</strong></p><p class="d-p">为工单增加 <code class="il-code">evidence</code> 字段，用于保存支持故障判断的原始文本片段。编写校验函数，检查证据是否确实存在于员工原始描述中。</p></div>
```

### 14.1 作业参考实现

高优先级工单必须人工处理：

```python
if (
    data["priority"] == "high"
    and not data["needs_human"]
):
    raise OutputError(
        "高优先级工单必须人工处理"
    )
```

对应测试：

```python
def test_high_priority_requires_human(self):
    with self.assertRaises(OutputError):
        parse_ticket(
            self.encode(
                scope="individual",
                priority="high",
                needs_human=False,
            )
        )
```

证据校验的简化实现：

```python
def validate_evidence(description, evidence):
    if not isinstance(evidence, str):
        raise OutputError("证据必须是字符串")

    if not evidence.strip():
        raise OutputError("证据不能为空")

    if evidence not in description:
        raise OutputError("证据不在原始描述中")
```

这只能验证证据片段是否存在，不能保证证据足以支持模型得出的结论。

后续 RAG 课程会进一步学习证据与答案之间的关系。

---

## 十五、知识自测

提交并查看答案

---

## 十六、本课知识全景图

```svg
<svg viewBox="0 0 340 440" width="100%">
    <rect x="50" y="5" width="240" height="40" rx="7" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
    <text x="170" y="29" font-size="14" font-weight="bold" text-anchor="middle" fill="currentColor">LLM 结构化输出</text>
    <path d="M170 45 V60 H85 V75 M170 60 H255 V75" fill="none" stroke="#94a3b8"></path>

      <rect x="5" y="75" width="160" height="34" rx="6" fill="#2563eb" fill-opacity=".15" stroke="#2563eb"></rect>
      <text x="85" y="96" text-anchor="middle" font-size="12" font-weight="bold" fill="#2563eb">模型生成侧</text>

      <rect x="175" y="75" width="160" height="34" rx="6" fill="#0d9488" fill-opacity=".15" stroke="#0d9488"></rect>
      <text x="255" y="96" text-anchor="middle" font-size="12" font-weight="bold" fill="#0d9488">应用消费侧</text>

      <rect x="5" y="125" width="160" height="45" rx="6" fill="#2563eb" fill-opacity=".06" stroke="#2563eb"></rect>
      <text x="85" y="142" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Prompt</text>
      <text x="85" y="158" text-anchor="middle" font-size="10" fill="currentColor">引导输出格式</text>

      <rect x="5" y="185" width="160" height="45" rx="6" fill="#2563eb" fill-opacity=".06" stroke="#2563eb"></rect>
      <text x="85" y="202" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">JSON Mode</text>
      <text x="85" y="218" text-anchor="middle" font-size="10" fill="currentColor">限制JSON语法</text>

      <rect x="5" y="245" width="160" height="45" rx="6" fill="#2563eb" fill-opacity=".06" stroke="#2563eb"></rect>
      <text x="85" y="262" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Structured Outputs</text>
      <text x="85" y="278" text-anchor="middle" font-size="10" fill="currentColor">限制数据结构</text>

      <rect x="5" y="305" width="160" height="45" rx="6" fill="#2563eb" fill-opacity=".06" stroke="#2563eb"></rect>
      <text x="85" y="322" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">约束解码</text>
      <text x="85" y="338" text-anchor="middle" font-size="10" fill="currentColor">过滤非法Token</text>

      <rect x="175" y="125" width="160" height="45" rx="6" fill="#0d9488" fill-opacity=".06" stroke="#0d9488"></rect>
      <text x="255" y="142" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">JSON解析</text>
      <text x="255" y="158" text-anchor="middle" font-size="10" fill="currentColor">检查语法合法性</text>

      <rect x="175" y="185" width="160" height="45" rx="6" fill="#0d9488" fill-opacity=".06" stroke="#0d9488"></rect>
      <text x="255" y="202" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Schema校验</text>
      <text x="255" y="218" text-anchor="middle" font-size="10" fill="currentColor">检查字段和类型</text>

      <rect x="175" y="245" width="160" height="45" rx="6" fill="#0d9488" fill-opacity=".06" stroke="#0d9488"></rect>
      <text x="255" y="262" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">业务校验</text>
      <text x="255" y="278" text-anchor="middle" font-size="10" fill="currentColor">执行企业规则</text>

      <rect x="175" y="305" width="160" height="45" rx="6" fill="#0d9488" fill-opacity=".06" stroke="#0d9488"></rect>
      <text x="255" y="322" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">事实验证与审核</text>
      <text x="255" y="338" text-anchor="middle" font-size="10" fill="currentColor">防止错误业务决策</text>

      <path d="M85 109 V124 M255 109 V124" stroke="#94a3b8"></path>

      <path d="M85 170 V185 M255 170 V185" stroke="#94a3b8"></path>

      <path d="M85 230 V245 M255 230 V245" stroke="#94a3b8"></path>

      <path d="M85 290 V305 M255 290 V305" stroke="#94a3b8"></path>

    <path d="M85 350 V370 H170 V385 M255 350 V370 H170" stroke="#94a3b8" fill="none"></path>
    <rect x="15" y="385" width="310" height="46" rx="7" fill="#d97706" fill-opacity=".1" stroke="#d97706"></rect>
    <text x="170" y="404" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">可靠的 LLM 业务数据接口</text>
    <text x="170" y="420" text-anchor="middle" font-size="10" fill="currentColor">结构约束 · 独立校验 · 有限重试 · 人工审核</text>
  </svg>
```

## 十七、企业 Agent 项目累计进度

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-caption">Day 01</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="">AI 与企业应用基础</span></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-caption">Day 02</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="">Bigram 语言模型</span></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-caption">Day 03</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="">Tokenizer 与上下文预算</span></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-caption">Day 04</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="">消息管理与 Chat Template</span></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-caption">Day 05</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-weight:600;">结构化输出与业务校验</span></div><div class="d-caption">本课</div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">○</span><div class="d-caption">Day 06</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="">模型 API 客户端与成本管理</span></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">○</span><div class="d-caption">Day 07</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="">完整 LLM 问答 CLI</span></div></div><hr class="d-divider"/><div class="d-caption">以上为课程内容推送进度，不代表作业已完成或全部代码已经通过实测。</div></div>
```

经过今天的学习，我们已经具备了构建 LLM 应用基础层所需的大部分理论知识。

接下来只需要接入真实模型 API，就能够将这些模块组合成第一个完整的 LLM 应用。

## 十八、参考资料

本课资料检索日期：2026 年 12 月 12 日。

| 官方规范或论文 | 阅读重点 |
|---|---|
| [JSON Schema 官方对象规范](https://json-schema.org/understanding-json-schema/reference/object) | 对象、必填字段、额外属性 |
| [OpenAI Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs) | 结构化输出、拒绝状态、Schema 限制 |
| [OpenAI Responses API Reference](https://developers.openai.com/api/reference/resources/responses/methods/create) | REST API 结构化输出配置 |
| [Grammar-Constrained Decoding，EMNLP 2023](https://aclanthology.org/2023.emnlp-main.674/) | 语法约束解码原理 |
| [JSON Schema Draft 2020-12](https://json-schema.org/draft/2020-12) | 完整规范延伸阅读 |
| [Python jsonschema 文档](https://python-jsonschema.readthedocs.io/) | Python 校验库延伸阅读 |

前四项为本次实际检索的资料，后两项为补充阅读入口，未在本次逐页核验。

---
