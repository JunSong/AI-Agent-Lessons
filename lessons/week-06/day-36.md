---
lesson: 36
week: 6
day: 1
title: "Agent 短期记忆：为什么 AI 会忘记刚才发生的事情？"
duration: "65分钟"
license: CC-BY-NC-SA-4.0
---
# 第 36 课：Agent 短期记忆：为什么 AI 会忘记刚才发生的事情？
```widget
<div class="d-row" style=""><div class="d-caption">第6周 · Day1 · Agent 记忆与任务管理</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计65分钟</div></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;">课程推送进度</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>36 / 84</strong></p></div>
```

42.86% · 推送进度不等于实际学习完成度

上一周，我们解决了如何让 Agent 获取企业知识的问题，通过 RAG 让大模型能够利用外部知识回答问题。

从今天开始，我们进入 Agent 开发中另一个非常重要的领域：**Memory（记忆系统）**。

如果说大模型提供了理解、推理和生成能力，工具提供了操作外部世界的能力，那么记忆系统提供的就是维持任务连续性的能力。

没有记忆管理的 Agent，很难可靠地完成复杂的多轮任务。

## 一、学习目标

- 理解大模型为什么能够进行多轮对话，以及为什么会遗忘历史信息。
- 掌握上下文窗口、消息历史、短期记忆、任务状态之间的区别与联系。
- 使用 Python 实现一个具有会话隔离、短期记忆、容量限制和自动化测试的对话模块。

| 学习安排 | 时间 |
|---|---|
| 基础原理 | 20分钟 |
| 记忆系统设计 | 15分钟 |
| 企业案例 | 5分钟 |
| 代码实践 | 20分钟 |
| 自测与复盘 | 5分钟 |

---

## 二、为什么大模型需要记忆系统？

### 2.1 从一个简单的对话开始

假设你正在开发一个企业内部的 IT 运维助手。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="justify-content:end;"><div class="d-box" style="background:var(--d-code-bg);border-radius:12px;padding:calc(var(--d-unit) * 3);"><p class="d-p">我叫张三，负责订单系统。</p></div></div><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;">🤖</span><div class="d-box d-border d-col" style="background:var(--d-panel);border-radius:8px;flex:1 1 0%;padding:calc(var(--d-unit) * 3);"><p class="d-p">你好，张三。请问有什么可以帮助你的？</p></div></div><div class="d-row" style="justify-content:end;"><div class="d-box" style="background:var(--d-code-bg);border-radius:12px;padding:calc(var(--d-unit) * 3);"><p class="d-p">帮我检查一下我负责的系统。</p></div></div><div class="d-row" style="align-items:start;"><span class="d-icon" style="font-size:1.5em;">🤖</span><div class="d-box d-border d-col" style="background:var(--d-panel);border-radius:8px;flex:1 1 0%;padding:calc(var(--d-unit) * 3);"><p class="d-p">好的，我将检查订单系统。</p></div></div></div>
```

这个过程看起来很自然，但从软件开发的角度来看，有一个值得思考的问题：

第二次调用大模型时，用户并没有明确提到订单系统，那么大模型是如何知道的？

答案通常是：应用程序将之前的对话历史作为上下文，再次提供给了模型，或者由模型服务端管理并恢复了相关上下文。

并不是模型在第一次对话后自动修改了自己的神经网络参数。

### 2.2 大模型推理通常不等于持久化记忆

我们先看一个不具备记忆管理能力的模型调用程序。

```python
def chat(user_input):
    return model.generate(user_input)
```

第一次调用：

```python
chat("我叫张三，负责订单系统")
```

第二次调用：

```python
chat("我负责什么系统？")
```

如果两次请求完全独立，并且服务端没有提供任何会话状态，第二次调用就缺少回答问题所需的信息。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">无状态调用与有记忆调用</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <strong>无状态调用</strong>
        <div class="d-box d-border" style="width:100%;border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-caption">请求1</div>
          <span style="font-size:.86em;">我负责订单系统</span>
        </div>
        <span class="d-icon">↓</span>
        <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">LLM</div>
        <span class="d-icon">↓</span>
        <div class="d-box d-border" style="width:100%;border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">收到</span>
        </div>
        <hr class="d-divider"/>
        <div class="d-box d-border" style="width:100%;border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-caption">请求2</div>
          <span style="font-size:.86em;">我负责什么系统？</span>
        </div>
        <span class="d-icon">↓</span>
        <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">LLM</div>
        <span class="d-icon">↓</span>
        <div class="d-box d-border" style="width:100%;border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <span style="color:#dc2626;font-size:.86em;">缺少必要信息</span>
        </div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <strong>有记忆调用</strong>
        <div class="d-box d-border" style="width:100%;border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-caption">请求1</div>
          <span style="font-size:.86em;">我负责订单系统</span>
        </div>
        <span class="d-icon">↓</span>
        <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">LLM</div>
        <span class="d-icon">↓</span>
        <div class="d-box d-border" style="width:100%;border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:0.9em;color:#16a34a;">🗄️</span> <span style="font-size:.86em;">保存消息历史</span>
        </div>
        <hr class="d-divider"/>
        <div class="d-box d-border" style="width:100%;border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-caption">请求2</div>
          <span style="font-size:.86em;">历史：负责订单系统</span>
          <span style="font-size:.86em;">当前：我负责什么系统？</span>
        </div>
        <span class="d-icon">↓</span>
        <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">LLM</div>
        <span class="d-icon">↓</span>
        <div class="d-box d-border" style="width:100%;border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <span style="color:#16a34a;font-size:.86em;">你负责订单系统</span>
        </div>
      </div>
    </div></div></div>
```

部分模型 API 提供会话对象、历史响应引用等服务端状态管理机制，但这并不意味着模型本身在普通推理过程中完成了持续训练。

对于 Agent 开发者来说，仍然需要考虑历史信息如何保存、选择、恢复和清理。

---

## 三、深入理解 Agent 的记忆

### 3.1 什么是短期记忆？

Agent 短期记忆（Short-term Memory），通常指为了维持当前会话或任务连续性，而保存和使用的相关信息。

它可以包含用户最近的消息、模型此前的回答、工具调用结果、当前任务涉及的实体、用户临时提供的约束条件等。

例如，用户正在让 Agent 分析订单系统故障：

| 信息 | 示例 |
|---|---|
| 当前目标 | 分析订单系统响应缓慢 |
| 对话历史 | 用户表示故障从上午开始 |
| 工具结果 | 数据库连接池使用率较高 |
| 临时约束 | 不允许重启生产服务 |
| 待确认信息 | 是否存在慢查询 |

短期记忆中的信息不一定全部来自用户的聊天消息，也可以来自工具和 Agent 自身的执行过程。

### 3.2 四个容易混淆的概念

```svg
<svg viewBox="0 0 340 300" width="100%">
    <rect x="5" y="5" width="330" height="290" rx="12" fill="#64748b" fill-opacity=".05" stroke="#94a3b8"></rect>
    <text x="20" y="28" font-size="12" font-weight="bold" fill="currentColor">Agent 应用系统</text>
    <rect x="17" y="42" width="145" height="110" rx="8" fill="#3b82f6" fill-opacity=".09" stroke="#3b82f6"></rect>
    <text x="89" y="63" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">消息历史</text>
    <text x="29" y="86" font-size="10" fill="currentColor">User: 用户问题</text>
    <text x="29" y="104" font-size="10" fill="currentColor">Assistant: 模型回答</text>
    <text x="29" y="122" font-size="10" fill="currentColor">Tool: 工具结果</text>
    <rect x="178" y="42" width="145" height="110" rx="8" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
    <text x="250" y="63" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">任务状态</text>
    <text x="190" y="86" font-size="10" fill="currentColor">task_id: T001</text>
    <text x="190" y="104" font-size="10" fill="currentColor">step: 查询日志</text>
    <text x="190" y="122" font-size="10" fill="currentColor">status: running</text>
    <path d="M89 152 V168 H170 M250 152 V168 H170 V181" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>
    <rect x="45" y="181" width="250" height="40" rx="7" fill="#16a34a" fill-opacity=".09" stroke="#16a34a"></rect>
    <text x="170" y="197" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">短期记忆管理器</text>
    <text x="170" y="212" font-size="10" text-anchor="middle" fill="currentColor">选择 · 裁剪 · 组织相关信息</text>
    <path d="M170 221 V238" stroke="#94a3b8" stroke-width="1.5"></path>
    <path d="M166 233 L170 239 L174 233" fill="none" stroke="#94a3b8"></path>
    <rect x="45" y="240" width="250" height="40" rx="7" fill="#8b5cf6" fill-opacity=".09" stroke="#8b5cf6"></rect>
    <text x="170" y="256" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">模型上下文窗口</text>
    <text x="170" y="271" text-anchor="middle" font-size="10" fill="currentColor">本次推理能够使用的信息范围</text>
  </svg>
```

逻辑关系示意：消息历史和任务状态是信息来源，记忆管理器选择信息，最终形成模型输入。

| 概念 | 本质 | 主要职责 |
|---|---|---|
| Context Window | 模型上下文容量 | 限制单次推理的信息范围 |
| Message History | 历史消息记录 | 保存对话发生过什么 |
| Short-term Memory | 当前任务相关信息及管理机制 | 维持任务连续性 |
| Task State | 结构化执行状态 | 记录任务实际进行到哪一步 |

从传统软件开发的角度理解，消息历史有点类似事件记录，任务状态类似业务状态对象，记忆管理器类似上下文构建服务。

但上下文窗口不是数据库，它只是模型在一次推理过程中能够处理的信息范围。

### 3.3 短期记忆与长期记忆的区别

| 对比维度 | 短期记忆 | 长期记忆 |
|---|---|---|
| 主要用途 | 当前会话与任务 | 跨会话知识与经验 |
| 信息生命周期 | 通常较短 | 通常较长 |
| 典型内容 | 最近消息、工具结果 | 用户偏好、历史经验 |
| 常见存储 | 内存、Redis、数据库 | SQL、文档库、向量库 |
| 检索方式 | 会话ID、时间、任务ID | 关键词、语义、结构化查询 |
| 主要风险 | 上下文溢出、状态丢失 | 过期记忆、隐私、错误累积 |

这里特别需要注意：**短期记忆和长期记忆的区别，并不完全取决于存储介质。**

将当前会话消息保存到 SQLite 中，依然可以属于短期记忆；将长期用户偏好临时加载到内存中，也不会因此变成短期记忆。

真正的区别是信息的用途、生命周期和访问策略。

---

## 四、记忆在大模型内部是如何发挥作用的？

### 4.1 Transformer 如何利用历史信息？

在典型的自回归 Transformer 模型中，输入文本首先被转换成 Token，再经过向量表示和多层神经网络计算。

Self-Attention（自注意力）机制允许当前位置结合可访问的前序 Token 信息，形成与上下文相关的内部表示。

例如：

> 张三负责订单系统。他需要检查数据库连接。

模型可以利用前面的文字，建立“他”与“张三”之间的关联。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">上下文信息关联示意</div><svg viewBox="0 0 340 210" width="100%">

      <rect x="12" y="140" width="48" height="36" rx="6" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="36" y="162" text-anchor="middle" font-size="10" fill="currentColor">张三</text>

      <rect x="79" y="140" width="48" height="36" rx="6" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="103" y="162" text-anchor="middle" font-size="10" fill="currentColor">负责</text>

      <rect x="146" y="140" width="48" height="36" rx="6" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="170" y="162" text-anchor="middle" font-size="10" fill="currentColor">订单系统</text>

      <rect x="213" y="140" width="48" height="36" rx="6" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="237" y="162" text-anchor="middle" font-size="10" fill="currentColor">他</text>

      <rect x="280" y="140" width="48" height="36" rx="6" fill="#64748b" fill-opacity=".09" stroke="#94a3b8"></rect>
      <text x="304" y="162" text-anchor="middle" font-size="10" fill="currentColor">检查</text>

    <path d="M237 140 Q237 25 36 140" fill="none" stroke="#3b82f6" stroke-width="3"></path>
    <path d="M237 140 Q237 65 170 140" fill="none" stroke="#16a34a" stroke-width="2"></path>
    <path d="M237 140 Q237 95 103 140" fill="none" stroke="#94a3b8" stroke-width="1" stroke-dasharray="4 3"></path>
    <rect x="85" y="12" width="170" height="32" rx="6" fill="#3b82f6" fill-opacity=".09"></rect>
    <text x="170" y="32" text-anchor="middle" font-size="11" fill="currentColor">结合前序上下文形成表示</text>
    <text x="170" y="199" text-anchor="middle" font-size="10" fill="currentColor">文字单元仅用于教学示意</text>
  </svg><div class="d-caption">连线不是实际模型的注意力权重。真实模型具有多层、多注意力头及更复杂的内部计算。</div></div>
```

这就是为什么历史信息进入上下文之后，模型可以表现出类似记忆的能力。

但注意力机制只能利用模型当前能够访问的信息，并不能自动读取企业数据库或所有过去的聊天记录。

### 4.2 KV Cache 是不是 Agent 记忆？

KV Cache（键值缓存）是 Transformer 推理中的一种计算优化机制。

生成下一个 Token 时，模型通常可以复用之前 Token 对应的部分 Key 和 Value 计算结果，从而减少重复计算。

| 技术 | 解决的问题 |
|---|---|
| KV Cache | 减少推理过程中的重复计算 |
| Prompt Cache | 在支持的实现中复用重复前缀的计算 |
| Message History | 保存历史对话 |
| Agent Memory | 管理和使用任务相关信息 |

KV Cache 可能保留上下文相关的内部计算状态，但它不能直接替代 Agent 的业务记忆系统。

例如，Agent 服务重启后如何恢复一个尚未完成的采购任务，仍然需要应用层的状态持久化与恢复机制。

---

## 五、为什么上下文越长，不一定越好？

假设一个模型具有32,768 Token 的上下文容量。这里使用的是假设值，并非某个具体模型的最新规格。

应用程序不能简单地将全部容量用于保存聊天记录。

它还需要容纳系统提示词、工具定义、RAG 检索结果、用户当前问题，以及模型输出所需的空间。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">上下文预算模拟器</div><div class="d-caption">假设模型采用输入与输出共享总容量的限制方式。</div><span class="d-label">上下文容量</span><div class="d-radiogroup" data-rgid="c1" data-value="32768" style="display:flex;flex-direction:row;gap:8px;flex-wrap:wrap;"><label class="d-choice d-radio" data-rval="8192"><span class="d-radio-dot"></span><span>8K</span></label><label class="d-choice d-radio" data-rval="32768"><span class="d-radio-dot"></span><span>32K</span></label><label class="d-choice d-radio" data-rval="131072"><span class="d-radio-dot"></span><span>128K</span></label></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">系统提示词与工具定义</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">2,000</span></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">2000</span></div><input type="range" class="d-slider-input" min="0" max="8000" step="500" value="2000" style="--fill:25.00%" data-sid="c2" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">历史消息</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">16,000</span></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">16000</span></div><input type="range" class="d-slider-input" min="0" max="64000" step="500" value="16000" style="--fill:25.00%" data-sid="c3" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">当前问题与检索证据</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">6,000</span></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">6000</span></div><input type="range" class="d-slider-input" min="0" max="24000" step="500" value="6000" style="--fill:25.00%" data-sid="c4" aria-label="滑块"/></div></div><div class="d-box" style=""><div class="d-row" style=""><span class="d-label">预留输出空间</span><div style="flex:1;min-width:4px"></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">4,000</span></div><div class="d-slider-wrap" data-slider="c5"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c5">4000</span></div><input type="range" class="d-slider-input" min="0" max="16000" step="500" value="4000" style="--fill:25.00%" data-sid="c5" aria-label="滑块"/></div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><div class="d-caption">总预算占用</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>85.4%</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:24px;border-radius:6px;display:flex;flex-direction:row;overflow:hidden;"><div class="d-box" style="background:#3b82f6;width:6.103515625%;"></div><div class="d-box" style="background:#8b5cf6;width:48.828125%;"></div><div class="d-box" style="background:#16a34a;width:18.310546875%;"></div><div class="d-box" style="background:#d97706;width:12.20703125%;"></div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
          <div class="d-box d-dot" style="background:#3b82f6;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div>
          <div class="d-caption">系统与工具</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
          <div class="d-box d-dot" style="background:#8b5cf6;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div>
          <div class="d-caption">历史消息</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
          <div class="d-box d-dot" style="background:#16a34a;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div>
          <div class="d-caption">问题与证据</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
          <div class="d-box d-dot" style="background:#d97706;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div>
          <div class="d-caption">预留输出</div>
        </div>
      </div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">总预算</div>
      <div class="d-title" style="font-size:1.28em">28,000</div>
    </div><div class="d-grid-item">
      <div class="d-caption">剩余容量</div>
      <div class="d-title" style="font-size:1.28em">4,768</div>
    </div></div><span style="color:#16a34a;font-size:.86em;">当前预算未超过假设的上下文容量。</span></div>
```

上下文过长主要会带来四类问题：模型调用成本增加、推理延迟增加、无关信息干扰，以及超过模型或服务端限制。

此外，《Lost in the Middle》研究发现，在部分长上下文任务和模型中，相关信息位于上下文中间时，模型的利用效果可能下降。

这意味着，即使一条历史信息仍然位于上下文窗口内，也不能保证模型一定能够正确使用它。

**上下文容量不等于有效记忆能力。**

---

## 六、短期记忆有哪些管理策略？

### 6.1 全量历史策略

每次调用模型，都传入当前会话的所有历史消息。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">第一次调用</div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box" style="background:#64748b18;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">System</span></div><div class="d-box" style="background:#3b82f620;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">U1</span></div></div><div class="d-caption">第二次调用</div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box" style="background:#64748b18;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">System</span></div><div class="d-box" style="background:#3b82f620;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">U1</span></div><div class="d-box" style="background:#16a34a20;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">A1</span></div><div class="d-box" style="background:#3b82f620;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">U2</span></div></div><div class="d-caption">第三次调用</div><div class="d-row" style="flex-wrap:wrap;gap:calc(var(--d-unit)*1);"><div class="d-box" style="background:#64748b18;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">System</span></div><div class="d-box" style="background:#3b82f620;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">U1</span></div><div class="d-box" style="background:#16a34a20;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">A1</span></div><div class="d-box" style="background:#3b82f620;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">U2</span></div><div class="d-box" style="background:#16a34a20;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">A2</span></div><div class="d-box" style="background:#3b82f620;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">U3</span></div></div><div class="d-caption">U = 用户消息，A = 助手消息。历史输入随轮数不断增长。</div></div>
```

这种方式实现简单、信息保留较完整，适合短对话原型。

但假设每轮新增500 Token，进行100轮对话后，仅历史消息就可能达到约50,000 Token。若每轮都重新发送历史，累计输入量会随着轮数近似二次增长。

### 6.2 滑动窗口策略

只保留最近 N 轮完整对话。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">滑动窗口记忆实验</div><div class="d-row" style=""><span class="d-label">已经完成的对话轮数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>8</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">8</span></div><input type="range" class="d-slider-input" min="1" max="12" step="1" value="8" style="--fill:63.64%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">最多保留的历史轮数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">3</span></div><input type="range" class="d-slider-input" min="1" max="8" step="1" value="3" style="--fill:28.57%" data-sid="c2" aria-label="滑块"/></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-box d-center" style="background:#64748b18;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">System Prompt · 独立保留</span></div><div class="d-grid" style="grid-template-columns:repeat(4,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
          <div class="d-box d-border d-center" style="background:var(--d-code-bg);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;font-weight:600;">第1轮</span>
            <span style="color:var(--d-t2);font-size:.86em;">移出</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-border d-center" style="background:var(--d-code-bg);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;font-weight:600;">第2轮</span>
            <span style="color:var(--d-t2);font-size:.86em;">移出</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-border d-center" style="background:var(--d-code-bg);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;font-weight:600;">第3轮</span>
            <span style="color:var(--d-t2);font-size:.86em;">移出</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-border d-center" style="background:var(--d-code-bg);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;font-weight:600;">第4轮</span>
            <span style="color:var(--d-t2);font-size:.86em;">移出</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-border d-center" style="background:var(--d-code-bg);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;font-weight:600;">第5轮</span>
            <span style="color:var(--d-t2);font-size:.86em;">移出</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-border d-center" style="background:#16a34a16;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;font-weight:600;">第6轮</span>
            <span style="color:#16a34a;font-size:.86em;">保留</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-border d-center" style="background:#16a34a16;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;font-weight:600;">第7轮</span>
            <span style="color:#16a34a;font-size:.86em;">保留</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-border d-center" style="background:#16a34a16;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;font-weight:600;">第8轮</span>
            <span style="color:#16a34a;font-size:.86em;">保留</span>
          </div>
        </div></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">下一条用户消息</span></div></div><div class="d-row" style=""><div class="d-caption">保留历史轮数</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3</strong></p></div><div class="d-row" style=""><div class="d-caption">移出历史轮数</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>5</strong></p></div><span style="color:#d97706;font-size:.86em;">第一轮提供的关键信息已不在窗口内。如果没有其他记忆机制，模型可能无法继续使用它。</span></div>
```

滑动窗口适合普通客服聊天、短期咨询等场景。

但对于复杂任务，如果用户在第一轮明确要求“禁止修改生产数据库”，这个约束不能因为滑动窗口向前移动就失效。

这类约束应该保存在可信的结构化任务状态或权限系统中。

### 6.3 基于 Token 预算的窗口

固定轮数存在一个问题：不同消息的长度可能差异很大。

一条用户消息可能只有10个 Token，而一次日志查询结果可能包含10,000个 Token。

因此，实际系统经常根据 Token 预算决定保留哪些消息，而不是单纯根据消息数量。

### 6.4 摘要记忆与混合策略

当历史过长时，可以将较早的对话压缩成摘要，再与最近几轮消息组合。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="background:#64748b18;border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>早期历史</strong></p><div class="d-caption">第1至20轮</div></div><span class="d-icon">→</span><div class="d-box d-border d-col" style="background:#8b5cf616;border-radius:6px;flex:1 1 0%;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>摘要记忆</strong></p><div class="d-caption">提取相关事实</div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">下一次模型调用</div><div class="d-box" style="background:#64748b18;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">系统规则与权限约束</span></div><div class="d-box" style="background:#d9770618;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">结构化任务状态</span></div><div class="d-box" style="background:#8b5cf618;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">早期对话摘要</span></div><div class="d-box" style="background:#16a34a18;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">最近几轮完整消息</span></div><div class="d-box" style="background:#3b82f618;border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">当前用户输入</span></div></div></div>
```

摘要可以降低上下文占用，但也可能遗漏关键细节，甚至引入新的错误。

因此，摘要不能直接作为授权凭证，也不能代替原始审计记录。

我们将在第38课深入研究上下文压缩。

### 6.5 四种策略对比

| 策略 | 实现难度 | 信息保留 | 成本控制 |
|---|---|---|---|
| 全量历史 | 低 | 原始信息较完整 | 较弱 |
| 滑动窗口 | 低 | 容易丢失早期信息 | 较好 |
| Token 窗口 | 中 | 取决于预算 | 较好 |
| 摘要与混合记忆 | 较高 | 可保留重要事实，但存在压缩损失 | 较好 |

企业 Agent 通常需要根据任务特点组合使用这些策略，而不是选择一种策略解决所有问题。

---

## 七、企业案例：多轮 IT 运维助手

假设我们要开发一个只读运维助手，协助工程师分析生产环境故障。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">运维 Agent 的任务演进</div><ul class="d-list"><li><p class="d-p"><strong>用户描述故障</strong></p><p class="d-p">订单系统最近响应缓慢，不允许执行重启操作。</p><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-caption">记录目标与约束</div><span style="font-size:.86em;">系统：订单系统</span><span style="font-size:.86em;">权限：只读诊断</span></div></li><li><p class="d-p"><strong>Agent 查询监控指标</strong></p><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-caption">模拟工具结果</div><span style="font-size:.86em;">CPU 使用率：35%</span><span style="font-size:.86em;">数据库连接池使用率：98%</span></div></li><li><p class="d-p"><strong>用户继续提问</strong></p><p class="d-p">那接下来应该检查什么？</p></li><li><p class="d-p"><strong>Agent 结合记忆生成建议</strong></p><p class="d-p">建议检查数据库连接等待时间、慢查询以及连接泄漏情况。</p></li><li><p class="d-p"><strong>用户要求处理故障</strong></p><p class="d-p">Agent 可以继续执行授权范围内的只读查询，但不能自行重启服务或修改数据库。</p></li></ul></div>
```

这个案例中，至少存在三类需要分别管理的信息。

| 信息类型 | 管理方式 |
|---|---|
| 用户与 Agent 的历史对话 | 短期消息历史 |
| 已查询指标和诊断进度 | 工具结果与任务状态 |
| 是否允许重启服务 | 可信权限策略与执行层校验 |

特别是最后一类信息，不能仅依赖 Prompt 提醒模型遵守规则。

即使模型忘记了限制，工具执行层也必须拒绝未授权的操作。

这就是企业 Agent 与普通聊天机器人之间的重要工程区别。

---

## 八、实践项目：从零实现短期记忆模块

今天先不使用 LangGraph、LangChain、Redis 或真实模型 API。

我们使用 Python 标准库实现最小版本，重点掌握消息存储、会话隔离、上下文构建和模型调用之间的关系。

### 8.1 技术架构

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">用户 / CLI</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>ChatService</strong></p><div class="d-caption">组织对话请求</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <strong>MemoryStore</strong>
        <div class="d-caption">保存会话历史</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <strong>ContextBuilder</strong>
        <div class="d-caption">构建模型上下文</div>
      </div>
    </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Model Adapter</strong></p><div class="d-caption">统一模型调用接口</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="color:#16a34a;">✅</span>
        Mock Model
        <div class="d-caption">本课实现</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">☁️</span>
        Real Model
        <div class="d-caption">后续替换</div>
      </div>
    </div></div></div>
```

### 8.2 环境准备

使用 Python 3.11 或更高版本。

```bash
mkdir day36
cd day36

python3 -m venv .venv
source .venv/bin/activate
```

本课没有第三方依赖，不需要 API Key，也不产生模型 API 调用费用。

### 8.3 完整实践源码

将以下代码保存为 `day36.py`。

```python
from collections import deque
from dataclasses import dataclass
from typing import Protocol

@dataclass(frozen=True)
class Message:
    role: str
    content: str

class Model(Protocol):
    def generate(
        self, messages: list[Message]
    ) -> str:
        ...

class MemoryStore:

    def __init__(self, max_turns: int = 3):
        if max_turns < 1:
            raise ValueError("max_turns must be >= 1")

        self.max_turns = max_turns
        self.sessions = {}

    def append_turn(
        self,
        session_key: tuple[str, str, str],
        user: str,
        assistant: str
    ):
        history = self.sessions.setdefault(
            session_key,
            deque(maxlen=self.max_turns)
        )

        history.append((
            Message("user", user),
            Message("assistant", assistant)
        ))

    def history(self, session_key):
        turns = self.sessions.get(session_key, ())

        return [
            message
            for turn in turns
            for message in turn
        ]

    def clear(self, session_key):
        self.sessions.pop(session_key, None)

class ContextBuilder:

    def __init__(self, system_prompt):
        self.system_prompt = system_prompt

    def build(self, history, user_input):
        return [
            Message("system", self.system_prompt),
            *history,
            Message("user", user_input)
        ]

class MockModel:
    """
    教学用模型：
    仅通过规则读取上下文，
    不具备真实LLM的推理能力。
    """

    def generate(self, messages):
        current = messages[-1].content

        if current == "我负责什么系统？":
            for msg in reversed(messages[:-1]):
                if (
                    msg.role == "user"
                    and msg.content.startswith("我负责")
                ):
                    system = msg.content.removeprefix(
                        "我负责"
                    )
                    return f"你负责{system}"

            return "当前上下文中没有相关信息。"

        if current.startswith("我负责"):
            return "已收到你的系统信息。"

        return "已收到。"

class ChatService:

    def __init__(self, memory, builder, model):
        self.memory = memory
        self.builder = builder
        self.model = model

    def chat(self, session_key, user_input):
        if not user_input.strip():
            raise ValueError("empty input")

        history = self.memory.history(session_key)

        messages = self.builder.build(
            history, user_input
        )

        answer = self.model.generate(messages)

        if not isinstance(answer, str):
            raise TypeError("invalid model output")

        # 模型调用成功后才保存完整对话轮次
        self.memory.append_turn(
            session_key,
            user_input,
            answer
        )

        return answer

def run_tests():
    memory = MemoryStore(max_turns=2)

    service = ChatService(
        memory,
        ContextBuilder("你是只读运维助手。"),
        MockModel()
    )

    # tenant_id, user_id, session_id
    a = ("tenant-A", "user-1", "session-1")
    b = ("tenant-B", "user-1", "session-1")
    c = ("tenant-A", "user-2", "session-1")

    # 1. 多轮记忆
    service.chat(a, "我负责订单系统")

    assert service.chat(
        a, "我负责什么系统？"
    ) == "你负责订单系统"

    # 2. 租户隔离
    assert service.chat(
        b, "我负责什么系统？"
    ) == "当前上下文中没有相关信息。"

    # 3. 用户隔离
    assert service.chat(
        c, "我负责什么系统？"
    ) == "当前上下文中没有相关信息。"

    # 4. 窗口裁剪
    service.chat(a, "继续检查")
    service.chat(a, "查看日志")

    assert len(memory.history(a)) == 4

    assert service.chat(
        a, "我负责什么系统？"
    ) == "当前上下文中没有相关信息。"

    # 5. 清除指定会话
    memory.clear(a)

    assert memory.history(a) == []
    assert len(memory.history(b)) > 0

    # 6. 系统提示词独立保留
    messages = service.builder.build(
        memory.history(a), "你好"
    )

    assert messages[0].role == "system"
    assert messages[0].content == "你是只读运维助手。"

    # 7. 模型失败时不保存半轮消息
    class FailingModel:
        def generate(self, messages):
            raise RuntimeError("model unavailable")

    failed_service = ChatService(
        memory,
        service.builder,
        FailingModel()
    )

    before = memory.history(b)

    try:
        failed_service.chat(b, "测试异常")
    except RuntimeError:
        pass
    else:
        raise AssertionError("expected failure")

    assert memory.history(b) == before

    print("7 test scenarios passed")

if __name__ == "__main__":
    run_tests()
```

### 8.4 启动与测试

```bash
python3 day36.py
```

预期输出：

```text
7 test scenarios passed
```

这七个测试场景分别覆盖多轮记忆、租户隔离、用户隔离、窗口裁剪、记忆清除、系统提示词保留，以及模型异常时的消息完整性。

本次运行环境未能执行源码，因此上述结果为预期输出，尚未标记为实际测试通过。

### 8.5 实现交互式 CLI

新建 `demo.py`：

```python
from day36 import (
    MemoryStore,
    ContextBuilder,
    MockModel,
    ChatService
)

memory = MemoryStore(max_turns=3)

service = ChatService(
    memory,
    ContextBuilder("你是只读运维助手。"),
    MockModel()
)

key = ("demo-tenant", "demo-user", "demo-session")

while True:
    text = input("You: ").strip()

    if text == "/exit":
        break

    if text == "/clear":
        memory.clear(key)
        print("会话已清除")
        continue

    if text == "/history":
        for msg in memory.history(key):
            print(msg.role, msg.content)
        continue

    if not text:
        continue

    print("Agent:", service.chat(key, text))
```

运行：

```bash
python3 demo.py
```

建议输入：

```text
You: 我负责订单系统
Agent: 已收到你的系统信息。

You: 我负责什么系统？
Agent: 你负责订单系统

You: /history

You: /clear

You: 我负责什么系统？
Agent: 当前上下文中没有相关信息。
```

Mock 模型只支持源码中定义的规则，不要将其表现理解为真实大模型的语义理解能力。

---

## 九、深入理解实践代码

### 9.1 为什么按完整对话轮次保存？

如果直接使用：

```python
deque(maxlen=5)
```

保存单条消息，那么裁剪历史时可能留下不完整的对话。

例如，一条助手回答对应的用户问题已经被删除，模型可能无法理解这条回答的背景。

本课使用：

```python
history.append((user_message, assistant_message))
```

将一轮对话作为整体进行保存和裁剪。

对于支持工具调用的 Agent，还需要进一步考虑工具调用请求和对应工具结果的完整性，不能任意删除其中一部分。

### 9.2 为什么使用复合会话标识？

本课的会话标识由三个字段组成：

```python
session_key = (
    tenant_id,
    user_id,
    session_id
)
```

如果只使用 `session_id`，不同租户或用户之间可能发生标识冲突，进而导致记忆串线。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">多租户记忆隔离</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <strong>企业 A</strong>
        <div class="d-box" style="background:#3b82f612;border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-caption">用户1 · Session 001</div>
          订单系统
        </div>
        <div class="d-box" style="background:#3b82f612;border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-caption">用户2 · Session 001</div>
          支付系统
        </div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <strong>企业 B</strong>
        <div class="d-box" style="background:#16a34a12;border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-caption">用户1 · Session 001</div>
          库存系统
        </div>
        <div class="d-box" style="background:#16a34a12;border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-caption">用户2 · Session 001</div>
          物流系统
        </div>
      </div>
    </div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Memory Store</strong></p><div class="d-caption">tenant_id + user_id + session_id</div></div><div class="d-caption">即使 Session ID 相同，也应访问不同的记忆空间。</div></div>
```

不过，复合标识只能解决存储层面的命名隔离，不能代替身份认证和访问授权。

生产环境中的 `tenant_id` 和 `user_id` 必须从经过验证的身份上下文获取，而不能任由客户端指定。

### 9.3 为什么模型调用成功后才保存？

考虑下面的情况：

```text
保存用户消息
    ↓
调用模型
    ↓
网络异常
    ↓
未保存模型回答
```

如果应用没有明确处理这种中间状态，下一次调用可能获得不完整的消息历史。

本课采用简化的成功后提交策略。

但对于真实 Agent，工具可能已经产生外部副作用，模型失败并不代表所有操作都可以重新执行。届时需要引入任务状态、幂等键、检查点和恢复机制。

### 9.4 当前实现有哪些局限？

| 问题 | 当前实现 |
|---|---|
| 服务重启 | 内存中的历史全部丢失 |
| 多实例部署 | 实例之间不共享记忆 |
| 同一会话并发请求 | 尚未实现并发控制 |
| Token 容量管理 | 仅限制历史轮数 |
| 会话过期 | 尚未实现 TTL |
| 总内存容量 | 会话数量没有上限 |
| 工具消息 | 尚未支持 |
| 真实身份认证 | 尚未实现 |
| 敏感信息治理 | 尚未实现 |

这也是接下来几节课程要逐步解决的问题。

---

## 十、记忆系统与模型调用成本

假设每轮对话新增的用户消息和助手消息合计500 Token，每轮模型调用还有固定1000 Token 的输入。

我们暂时不考虑缓存折扣、不同轮次的输出长度和其他上下文来源。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">短期记忆 Token 消耗模拟器</div><div class="d-row" style=""><span class="d-label">总对话轮数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>50</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">50</span></div><input type="range" class="d-slider-input" min="5" max="200" step="5" value="50" style="--fill:23.08%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">每轮新增 Token</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>500</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">500</span></div><input type="range" class="d-slider-input" min="100" max="2000" step="100" value="500" style="--fill:21.05%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">滑动窗口保留轮数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>5</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">5</span></div><input type="range" class="d-slider-input" min="1" max="20" step="1" value="5" style="--fill:21.05%" data-sid="c3" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-caption">全量历史 · 累计输入 Token</div><div class="d-title" style="font-size:1.28em">662,500</div><div class="d-box d-bar" style="background:#64748b;height:16px;border-radius:4px;"></div><div class="d-caption">滑动窗口 · 累计输入 Token</div><div class="d-title" style="font-size:1.28em">167,500</div><div class="d-box d-bar" style="background:var(--d-track);height:16px;border-radius:4px;"><div class="d-box d-bar" style="background:#16a34a;width:25.28301886792453%;height:16px;border-radius:4px;"></div></div><hr class="d-divider"/><div class="d-caption">累计输入 Token 减少比例</div><div class="d-title" style="font-size:1.55em">74.7%</div><div class="d-caption">这是教学估算，不代表真实 API 账单。未考虑输出计费、缓存及模型内部计算。</div></div>
```

这个实验说明，记忆管理不仅是功能设计问题，也是 Agent 系统的成本治理问题。

未来开发大模型网关时，可以分别监控系统提示词、历史消息、工具结果、RAG 证据等上下文来源的消耗，帮助定位 Token 成本增长的原因。

---

## 十一、企业 Agent 记忆系统的设计原则

对于企业级应用，记忆系统不能只是一个保存聊天记录的数组。

| 设计原则 | 工程要求 |
|---|---|
| 最小权限 | 只加载当前用户有权访问的记忆 |
| 会话隔离 | 防止用户及租户之间串线 |
| 数据最小化 | 不保存不必要的敏感信息 |
| 容量控制 | 限制消息长度、Token、会话数量 |
| 生命周期 | 支持过期、清理与保留策略 |
| 可观测性 | 记录记忆读取、裁剪和容量指标 |
| 可测试性 | 覆盖隔离、遗忘、异常恢复 |
| 可信状态 | 业务权限不能由模型记忆决定 |

尤其需要区分两种数据：

**模型可以参考的信息**，例如历史对话、用户描述、工具返回文本；以及**系统必须遵守的可信状态**，例如真实审批结果、用户权限和业务数据库中的订单状态。

前者可能包含错误信息甚至恶意指令，后者必须通过可信的应用逻辑维护。

---

## 十二、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第36课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行短期记忆模块**
      <div class="d-caption">验收标准：执行 day36.py，七个测试场景全部通过，保留实际终端输出。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证滑动窗口的遗忘行为**
      <div class="d-caption">验收标准：分别设置 max_turns 为1、3、5，记录第一轮信息在何时被移出。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加会话隔离测试**
      <div class="d-caption">验收标准：构造相同租户、相同用户、不同 session_id 的两个会话，确保不会共享消息。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：实现会话记忆统计接口**
      <div class="d-caption">验收标准：提供会话数、指定会话轮数和消息数，测试清除会话后的统计结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：实现基于 Token 预算的裁剪**
      <div class="d-caption">验收标准：允许注入 Token 计数器；预算不足时移除最早的完整轮次，系统提示词独立保留。Mock 计数不冒充真实 Token。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：实现会话 TTL**
      <div class="d-caption">验收标准：支持会话过期清理，并通过可注入时钟测试过期行为。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="第36课作业记录
- [ ] 运行短期记忆模块
执行 day36.py，七个测试场景全部通过，保留实际终端输出。
- [ ] 验证滑动窗口的遗忘行为
分别设置 max_turns 为1、3、5，记录第一轮信息在何时被移出。
- [ ] 增加会话隔离测试
构造相同租户、相同用户、不同 session_id 的两个会话，确保不会共享消息。
- [ ] 实现会话记忆统计接口
提供会话数、指定会话轮数和消息数，测试清除会话后的统计结果。
- [ ] 实现基于 Token 预算的裁剪
允许注入 Token 计数器；预算不足时移除最早的完整轮次，系统提示词独立保留。Mock 计数不冒充真实 Token。
- [ ] 实现会话 TTL
支持会话过期清理，并通过可注入时钟测试过期行为。">复制作业记录</button></div>
```

建议你特别关注第三项作业。会话隔离是未来开发多租户企业 Agent 时非常重要的基础能力。

---

## 十三、课后自测

提交自测

---

## 十四、本课知识结构图

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Agent Short-term Memory</strong></p><div class="d-caption">维持当前任务的连续性</div></div><svg viewBox="0 0 340 28" width="100%" height="28px">
    <path d="M170 0 V14 H85 V28 M170 14 H255 V28" fill="none" stroke="currentColor" opacity=".4"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **模型基础**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">上下文窗口</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">Self-Attention</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">KV Cache</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **信息组织**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">消息历史</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">工具结果</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">任务状态</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **记忆策略**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">全量历史</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">滑动窗口</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">Token 预算</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">摘要记忆</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **工程实现**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">MemoryStore</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">ContextBuilder</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">Model Adapter</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **安全治理**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">租户隔离</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">用户隔离</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">可信权限状态</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
          **运行治理**

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">容量控制</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">生命周期</span>
            </div>

            <div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);">
              <span class="d-icon" style="color:var(--d-t2);">○</span>
              <span style="font-size:.86em;">成本与测试</span>
            </div>

        </div>
      </div></div></div>
```

今天最重要的知识点是：**Agent 记忆不是简单地让模型记住更多文字，而是由应用系统管理信息的保存、选择、使用和遗忘。**

## 十五、参考资料

| 论文与技术文档 | 学习重点 |
|---|---|
| [Attention Is All You Need（2017）](https://arxiv.org/abs/1706.03762) | Transformer 与注意力机制 |
| [Lost in the Middle（2023）](https://arxiv.org/abs/2307.03172) | 长上下文信息利用问题 |
| [MemGPT（2023）](https://arxiv.org/abs/2310.08560) | 分层记忆管理思想 |
| [Hugging Face KV Cache 文档](https://huggingface.co/docs/transformers/en/kv_cache) | 推理缓存机制 |
| [LangGraph Memory 文档](https://docs.langchain.com/oss/python/langgraph/memory) | Agent 记忆工程实现 |
| [Python collections 文档](https://docs.python.org/3/library/collections.html#collections.deque) | deque 与滑动窗口 |

本课主要基于经典论文和稳定的 Python 标准库知识进行讲解，没有引入频繁变化的模型 SDK。上述资料本次未进行实时在线核验。

## 参考答案

| 题号 | 答案 | 核心知识点 |
|---|---|---|
| 1 | B | 历史上下文与多轮对话 |
| 2 | C | KV Cache 推理优化 |
| 3 | B | 滑动窗口的信息遗忘 |
| 4 | D | 权限系统与可信状态 |
| 5 | A | 记忆生命周期与用途 |
