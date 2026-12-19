---
lesson: 7
week: 1
day: 7
title: "从零实现 LLM 问答 CLI"
license: CC-BY-NC-SA-4.0
---
# 第 07 课：从零实现 LLM 问答 CLI
```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">W1 · Day 7 · 第一周综合实践</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>7 / 84 课</strong></p></div>
```

```widget
<div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:8.33%;height:6px;border-radius:999px;"></div></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">预计学习时间</div>
      <strong>75 分钟</strong>
    </div><div class="d-grid-item">
      <div class="d-caption">开发语言</div>
      <strong>Python</strong>
    </div><div class="d-grid-item">
      <div class="d-caption">实际单元测试</div>
      <div class="d-title" style="font-size:1.14em">7 / 7 通过</div>
    </div></div>
```

今天是第一周的最后一节课。我们将前六节课的知识整合起来，开发一个真正可以运行、具备基础工程能力的大模型应用。

这个项目不是简单地调用一次模型 API，而是要解决多轮对话、上下文管理、模型适配、费用控制、数据持久化等问题。

它将成为后续开发企业 Agent 的基础。

## 一、学习目标

- 理解大模型应用的完整工程架构，以及模型与应用程序之间的职责划分。
- 独立实现支持多轮对话、上下文预算、成本统计和会话持久化的 CLI。
- 掌握模型适配器与 Mock 测试的设计方法，为后续接入工具调用和 Agent 控制循环做好准备。

## 二、第一周知识回顾

| 课程 | 学习内容 | 在今天项目中的作用 |
|---|---|---|
| Day 01 | AI 基础概念 | 确定模型能力边界 |
| Day 02 | LLM 生成原理 | 理解模型响应 |
| Day 03 | Token 与上下文 | 管理历史消息 |
| Day 04 | Prompt 与角色 | 构建模型请求 |
| Day 05 | 结构化输出 | 统一应用响应格式 |
| Day 06 | 模型 API 与成本 | 模型适配、费用管理 |
| Day 07 | 综合实践 | 将上述能力整合 |

学习 AI Agent 并不是从学习某个 Agent 框架开始，而是先理解这些基础能力如何组合成一个可靠的软件系统。

---

## 三、理解 LLM 应用的本质

### 3.1 普通软件与 LLM 应用的区别

传统软件通常由开发者明确编写业务规则。

例如，一个 IT 工单分类程序：

```python
if "VPN" in question:
    category = "network"
elif "密码" in question:
    category = "account"
else:
    category = "other"
```

这类程序的行为由代码直接决定。

但在 LLM 应用中，我们可以将部分语义理解任务交给模型：

```python
messages = [
    {
        "role": "developer",
        "content": "判断用户问题属于哪种IT故障。"
    },
    {
        "role": "user",
        "content": "在家办公时无法访问公司内网。"
    }
]
```

模型有可能根据语义判断这属于网络访问问题，即使用户没有明确说出 VPN。

不过，模型的灵活性也带来了新的问题：输出可能不稳定、判断可能错误、调用需要费用、执行时间可能变化。

因此，企业 LLM 应用不能只包含模型调用，还必须包含确定性的工程控制逻辑。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 245" width="100%">
    <text x="85" y="20" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">传统软件</text>
    <text x="255" y="20" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">LLM 应用</text>

      <rect x="10" y="35" width="150" height="35" rx="6" fill="#64748b" fill-opacity=".09" stroke="#64748b"></rect>
      <text x="85" y="57" font-size="11" text-anchor="middle" fill="currentColor">用户输入</text>

      <rect x="10" y="100" width="150" height="35" rx="6" fill="#2563eb" fill-opacity=".09" stroke="#2563eb"></rect>
      <text x="85" y="122" font-size="11" text-anchor="middle" fill="currentColor">确定性业务规则</text>

      <rect x="10" y="185" width="150" height="35" rx="6" fill="#0d9488" fill-opacity=".09" stroke="#0d9488"></rect>
      <text x="85" y="207" font-size="11" text-anchor="middle" fill="currentColor">程序输出</text>

      <rect x="180" y="35" width="150" height="35" rx="6" fill="#64748b" fill-opacity=".09" stroke="#64748b"></rect>
      <text x="255" y="57" font-size="11" text-anchor="middle" fill="currentColor">用户输入</text>

      <rect x="180" y="85" width="150" height="35" rx="6" fill="#2563eb" fill-opacity=".09" stroke="#2563eb"></rect>
      <text x="255" y="107" font-size="11" text-anchor="middle" fill="currentColor">确定性控制逻辑</text>

      <rect x="180" y="135" width="150" height="35" rx="6" fill="#7c3aed" fill-opacity=".09" stroke="#7c3aed"></rect>
      <text x="255" y="157" font-size="11" text-anchor="middle" fill="currentColor">概率性模型推理</text>

      <rect x="180" y="185" width="150" height="35" rx="6" fill="#0d9488" fill-opacity=".09" stroke="#0d9488"></rect>
      <text x="255" y="207" font-size="11" text-anchor="middle" fill="currentColor">校验与程序输出</text>

    <path d="M85 70 V100 M85 135 V185 M255 70 V85 M255 120 V135 M255 170 V185" stroke="#94a3b8" stroke-width="1.5"></path>
  </svg><div class="d-caption">LLM 应用不是用模型替代全部业务代码，而是将模型推理纳入软件系统。</div></div>
```

### 3.2 哪些事情应该交给模型？

| 任务 | 负责方 |
|---|---|
| 理解用户自然语言 | LLM |
| 总结与生成建议 | LLM |
| 用户身份认证 | 应用程序 |
| 数据库读写 | 应用程序 |
| 费用预算检查 | 应用程序 |
| 权限判断 | 应用程序 |
| 输出格式校验 | 应用程序 |
| 会话历史管理 | 应用程序 |
| 高风险操作审批 | 应用程序与人工 |

一个重要的企业开发原则：

**模型负责语义理解和推理，程序负责规则、权限、状态和执行控制。**

例如，即使模型回答“用户有权重置管理员密码”，应用程序也不能据此认定用户真的具有管理员权限。

---

## 四、今天要开发什么？

我们将开发一个企业 IT 服务台问答 CLI。

CLI 是 Command Line Interface，即命令行界面。

最终运行效果如下：

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-dot" style="background:#ef4444;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div class="d-box d-dot" style="background:#eab308;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div class="d-box d-dot" style="background:#22c55e;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div style="flex:1;min-width:4px"></div><div class="d-caption">IT Assistant · Mock 演示</div></div>
```

---

$ python cli.py --provider mock
你&gt; VPN
请检查网络连接。
输入：97 · 输出：24 · $0.000386
你&gt; 然后呢
请继续检查VPN客户端配置。
输入：162 · 输出：36 · $0.000612
你&gt; /exit

以上数据来自本次实际执行的 Mock 程序。Mock Token 数量为教学估算值，不是真实模型的 Tokenizer 统计结果，也不会产生实际费用。

### 4.1 功能范围

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>本课实现</strong></p><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✅</span><span style="font-size:.86em;">命令行多轮问答</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✅</span><span style="font-size:.86em;">真实模型与 Mock 模型切换</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✅</span><span style="font-size:.86em;">上下文窗口预算检查</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✅</span><span style="font-size:.86em;">历史消息自动裁剪</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✅</span><span style="font-size:.86em;">SQLite 会话持久化</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✅</span><span style="font-size:.86em;">结构化应用响应</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✅</span><span style="font-size:.86em;">Token 与教学成本统计</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✅</span><span style="font-size:.86em;">异常处理与自动化测试</span></div><hr class="d-divider"/><p class="d-p"><strong>暂不实现</strong></p><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">○</span><span style="font-size:.86em;">自主调用外部工具</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">○</span><span style="font-size:.86em;">自动执行企业业务操作</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">○</span><span style="font-size:.86em;">多用户权限与租户隔离</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">○</span><span style="font-size:.86em;">生产级并发额度控制</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">○</span><span style="font-size:.86em;">企业知识库检索</span></div></div>
```

暂时不加入 LangChain、LangGraph 等框架，因为现阶段最重要的是理解这些框架将来会帮我们解决什么问题。

---

## 五、系统技术架构

```svg
<svg viewBox="0 0 340 530" width="100%">
    <rect x="65" y="5" width="210" height="38" rx="7" fill="#64748b" fill-opacity=".1" stroke="#64748b"></rect>
    <text x="170" y="29" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">用户 / 命令行 CLI</text>
    <path d="M170 43 V65" stroke="#94a3b8"></path>
    <rect x="20" y="65" width="300" height="70" rx="8" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
    <text x="170" y="88" text-anchor="middle" font-size="13" font-weight="bold" fill="#2563eb">应用控制层 Session</text>
    <text x="170" y="108" text-anchor="middle" font-size="11" fill="currentColor">请求校验 · 调用流程 · 状态管理</text>
    <text x="170" y="123" text-anchor="middle" font-size="10" fill="currentColor">确定性程序逻辑</text>
    <path d="M170 135 V151 H85 V165 M170 151 H255 V165" stroke="#94a3b8" fill="none"></path>

      <rect x="10" y="165" width="150" height="60" rx="6" fill="#2563eb" fill-opacity=".07" stroke="#2563eb"></rect>
      <text x="85" y="188" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">上下文管理</text>
      <text x="85" y="208" font-size="10" text-anchor="middle" fill="currentColor">历史裁剪与角色消息</text>

      <rect x="180" y="165" width="150" height="60" rx="6" fill="#2563eb" fill-opacity=".07" stroke="#2563eb"></rect>
      <text x="255" y="188" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">成本管理</text>
      <text x="255" y="208" font-size="10" text-anchor="middle" fill="currentColor">预算检查与费用计算</text>

    <path d="M85 225 V240 H170 V255 M255 225 V240 H170" stroke="#94a3b8" fill="none"></path>
    <rect x="30" y="255" width="280" height="45" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
    <text x="170" y="282" text-anchor="middle" font-size="13" font-weight="bold" fill="#7c3aed">统一模型调用接口</text>
    <path d="M170 300 V315 H85 V330 M170 315 H255 V330" stroke="#94a3b8" fill="none"></path>
    <rect x="10" y="330" width="150" height="45" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
    <text x="85" y="357" text-anchor="middle" font-size="12" fill="currentColor">Mock Provider</text>
    <rect x="180" y="330" width="150" height="45" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
    <text x="255" y="357" text-anchor="middle" font-size="12" fill="currentColor">OpenAI Provider</text>
    <path d="M85 375 V390 H170 V405 M255 375 V390 H170" stroke="#94a3b8" fill="none"></path>
    <rect x="30" y="405" width="280" height="43" rx="6" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
    <text x="170" y="431" text-anchor="middle" font-size="12" fill="currentColor">结构化响应与用量记录</text>
    <path d="M170 448 V470" stroke="#94a3b8"></path>
    <rect x="30" y="470" width="280" height="48" rx="6" fill="#d97706" fill-opacity=".08" stroke="#d97706"></rect>
    <text x="170" y="489" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">SQLite 持久化</text>
    <text x="170" y="505" text-anchor="middle" font-size="10" fill="currentColor">历史问答 · 输入输出用量</text>
  </svg>
```

这里采用的是分层设计思想。

虽然为了方便学习，今天的代码仍集中在一个 Python 文件中，但各个函数已经具有独立职责。后续可以逐步将其拆分成不同模块，而不必重写整个系统。

---

## 六、核心原理一：多轮会话如何实现？

### 6.1 模型为什么能记住上一句话？

假设用户第一次问：

> 公司 VPN 连接不上怎么办？

模型回答：

> 请检查网络连接。

用户第二次问：

> 然后呢？

如果我们只将“然后呢”发送给模型，它可能不知道用户在问什么。

对于本课采用的无状态调用方式，应用程序需要重新构建上下文。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>第一次调用</strong></p><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-caption">Developer</div><p class="d-p">你是企业 IT 服务台助手。</p><hr class="d-divider"/><div class="d-caption">User</div><p class="d-p">公司 VPN 连接不上怎么办？</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-caption">Assistant</div><p class="d-p">请检查网络连接。</p></div><hr class="d-divider"/><p class="d-p"><strong>第二次调用</strong></p><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-caption">Developer</div><p class="d-p">你是企业 IT 服务台助手。</p><hr class="d-divider"/><div class="d-caption">User · 历史消息</div><p class="d-p">公司 VPN 连接不上怎么办？</p><hr class="d-divider"/><div class="d-caption">Assistant · 历史消息</div><p class="d-p">请检查网络连接。</p><hr class="d-divider"/><div class="d-caption">User · 当前问题</div><p class="d-p">然后呢？</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-caption">Assistant</div><p class="d-p">请继续检查 VPN 客户端配置。</p></div></div>
```

这就是应用层实现多轮对话的基本原理。

部分模型服务也提供服务端会话管理能力，但即便如此，企业应用仍需要考虑会话归属、权限、历史保留策略以及数据治理。

### 6.2 为什么不能无限保存并发送历史消息？

因为模型具有上下文窗口限制。

而且，每次重复发送历史消息，都可能增加推理成本。

假设每轮用户输入为 100 Token，模型回答为 200 Token，系统指令为 500 Token。

```chart
{"chartType":"line","xKey":"turn","series":[{"dataKey":"input","label":"当前请求输入 Token"},{"dataKey":"cumulative","label":"累计输入 Token"}],"data":[{"turn":"第1轮","input":600,"cumulative":600},{"turn":"第2轮","input":900,"cumulative":1500},{"turn":"第3轮","input":1200,"cumulative":2700},{"turn":"第4轮","input":1500,"cumulative":4200},{"turn":"第5轮","input":1800,"cumulative":6000},{"turn":"第6轮","input":2100,"cumulative":8100},{"turn":"第7轮","input":2400,"cumulative":10500},{"turn":"第8轮","input":2700,"cumulative":13200},{"turn":"第9轮","input":3000,"cumulative":16200},{"turn":"第10轮","input":3300,"cumulative":19500}]}
```

在不裁剪、不压缩历史的情况下，第十轮输入已经达到 3,300 Token，十轮累计输入达到 19,500 Token。

这里还没有计入消息封装开销和缓存折扣。

如果每轮增加的历史长度基本固定，累计输入量将呈近似二次增长。

---

## 七、核心原理二：上下文预算管理

### 7.1 上下文窗口如何分配？

一个常见的预算关系是：

$$
T_{system}+T_{history}+T_{user}+T_{output}
\leq T_{context}
$$

其中输出部分是提前预留的预算。

```widget
<div class="d-box d-card" style=""><p class="d-p"><strong>上下文窗口实验室</strong></p><span class="d-label">模型上下文容量</span><div class="d-seg" data-sid="c1"><button class="d-seg-btn" type="button" data-sid="c1" data-val="4096">4K</button><button class="d-seg-btn sel" type="button" data-sid="c1" data-val="8192">8K</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="16384">16K</button></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot" style="background:#2563eb;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><span class="d-label">系统指令</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>500</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">500</span></div><input type="range" class="d-slider-input" min="100" max="2000" step="100" value="500" style="--fill:21.05%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot" style="background:#7c3aed;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><span class="d-label">历史消息</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>4,000</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">4000</span></div><input type="range" class="d-slider-input" min="100" max="14000" step="100" value="4000" style="--fill:28.06%" data-sid="c3" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot" style="background:#0d9488;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><span class="d-label">当前问题</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>500</strong></p></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">500</span></div><input type="range" class="d-slider-input" min="100" max="3000" step="100" value="500" style="--fill:13.79%" data-sid="c4" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot" style="background:#d97706;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><span class="d-label">输出预留</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>1,000</strong></p></div><div class="d-slider-wrap" data-slider="c5"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c5">1000</span></div><input type="range" class="d-slider-input" min="100" max="4000" step="100" value="1000" style="--fill:23.08%" data-sid="c5" aria-label="滑块"/></div><div class="d-box d-bar" style="background:var(--d-track);height:26px;border-radius:4px;display:flex;flex-direction:row;overflow:hidden;"><div class="d-box" style="background:#2563eb;width:6.103515625%;"></div><div class="d-box" style="background:#7c3aed;width:48.828125%;"></div><div class="d-box" style="background:#0d9488;width:6.103515625%;"></div><div class="d-box" style="background:#d97706;width:12.20703125%;"></div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">总预算需求</div>
      <div class="d-title" style="font-size:1.28em">6,000</div>
    </div><div class="d-grid-item">
      <div class="d-caption">剩余容量</div>
      <div class="d-title" style="font-size:1.28em">2,192</div>
    </div></div><span style="color:#16a34a;font-size:.86em;">当前请求处于模拟上下文预算内。</span></div>
```

### 7.2 历史消息裁剪策略

最简单的策略是保留最近的完整对话轮次。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">裁剪前</div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-col" style="background:#2563eb;border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="color:#ffffff;font-size:.86em;">系统</span></div><div class="d-box d-col" style="background:#7c3aed;border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="color:#ffffff;font-size:.86em;">第1轮</span></div><div class="d-box d-col" style="background:#7c3aed;border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="color:#ffffff;font-size:.86em;">第2轮</span></div><div class="d-box d-col" style="background:#7c3aed;border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="color:#ffffff;font-size:.86em;">第3轮</span></div><div class="d-box d-col" style="background:#0d9488;border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="color:#ffffff;font-size:.86em;">当前</span></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span><div class="d-caption">移除最早的完整问答</div></div><div class="d-caption">裁剪后</div><div class="d-row" style="gap:calc(var(--d-unit)*1);"><div class="d-box d-col" style="background:#2563eb;border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="color:#ffffff;font-size:.86em;">系统</span></div><div class="d-box d-col" style="background:#7c3aed;border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="color:#ffffff;font-size:.86em;">第2轮</span></div><div class="d-box d-col" style="background:#7c3aed;border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="color:#ffffff;font-size:.86em;">第3轮</span></div><div class="d-box d-col" style="background:#0d9488;border-radius:4px;flex:1 1 0%;padding:calc(var(--d-unit) * 2);"><span style="color:#ffffff;font-size:.86em;">当前</span></div></div></div>
```

为什么按照完整轮次裁剪，而不是任意删除单条消息？

因为如果删除了用户问题，却保留对应的模型回答，可能导致剩余上下文失去语义关联。

今天的实现保留系统指令、当前问题和最近的完整问答轮次。

这种策略也有局限：如果用户在很早之前提供了重要信息，裁剪后模型可能无法使用这些信息。第六周将学习上下文压缩和持久化记忆，以解决部分此类问题。

---

## 八、核心原理三：模型适配器

假设企业最初使用 OpenAI，后来希望接入其他模型供应商或本地部署模型。

如果每个业务模块都直接调用供应商 API，那么切换模型时就需要修改大量业务代码。

更好的方式是让业务层依赖统一的调用约定。

```svg
<svg viewBox="0 0 340 200" width="100%">
    <rect x="70" y="5" width="200" height="38" rx="6" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
    <text x="170" y="28" text-anchor="middle" font-size="12" fill="currentColor">企业业务逻辑</text>
    <path d="M170 43 V65" stroke="#94a3b8"></path>
    <rect x="35" y="65" width="270" height="45" rx="6" fill="#7c3aed" fill-opacity=".1" stroke="#7c3aed"></rect>
    <text x="170" y="83" text-anchor="middle" font-size="12" font-weight="bold" fill="#7c3aed">统一调用约定</text>
    <text x="170" y="99" text-anchor="middle" font-size="10" fill="currentColor">provider(messages, output)</text>
    <path d="M170 110 V130 H55 V145 M170 130 V145 M170 130 H285 V145" stroke="#94a3b8" fill="none"></path>

      <rect x="5" y="145" width="100" height="45" rx="6" fill="#0d9488" fill-opacity=".08" stroke="#0d9488" stroke-dasharray="none"></rect>
      <text x="55" y="164" text-anchor="middle" font-size="11" fill="currentColor">Mock</text>
      <text x="55" y="180" text-anchor="middle" font-size="10" fill="currentColor">本课实现</text>

      <rect x="120" y="145" width="100" height="45" rx="6" fill="#0d9488" fill-opacity=".08" stroke="#0d9488" stroke-dasharray="none"></rect>
      <text x="170" y="164" text-anchor="middle" font-size="11" fill="currentColor">OpenAI</text>
      <text x="170" y="180" text-anchor="middle" font-size="10" fill="currentColor">本课实现</text>

      <rect x="235" y="145" width="100" height="45" rx="6" fill="#0d9488" fill-opacity=".08" stroke="#0d9488" stroke-dasharray="4 3"></rect>
      <text x="285" y="164" text-anchor="middle" font-size="11" fill="currentColor">其他模型</text>
      <text x="285" y="180" text-anchor="middle" font-size="10" fill="currentColor">未来扩展</text>

  </svg>
```

本课采用函数注入来实现这种设计：

```python
session = Session(db, provider=mock)
```

切换真实模型：

```python
session = Session(db, provider=real)
```

这其实就是依赖注入的一种简单形式。

不需要引入复杂的框架，Python 函数本身就可以作为可替换的依赖。

---

## 九、核心原理四：会话状态与持久化

### 9.1 为什么不能只把历史消息放在内存中？

假设使用一个 Python 列表保存历史：

```python
history = []
```

当程序退出后，这些数据就会丢失。

企业应用通常需要跨进程、跨请求甚至跨设备恢复会话，因此必须引入持久化存储。

今天使用 SQLite，因为它不需要独立数据库服务，Python 标准库已经提供了访问能力。

### 9.2 数据库结构

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">turns · 对话轮次表</div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">🔑</span><span style="font-size:.86em;font-weight:600;">id</span><div style="flex:1;min-width:4px"></div><div class="d-caption">INTEGER</div><div class="d-box" style="width:80px;padding:0;margin:0;"><span style="font-size:.86em;">主键</span></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">🗄️</span><span style="font-size:.86em;font-weight:600;">question</span><div style="flex:1;min-width:4px"></div><div class="d-caption">TEXT</div><div class="d-box" style="width:80px;padding:0;margin:0;"><span style="font-size:.86em;">用户问题</span></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">🗄️</span><span style="font-size:.86em;font-weight:600;">answer</span><div style="flex:1;min-width:4px"></div><div class="d-caption">TEXT</div><div class="d-box" style="width:80px;padding:0;margin:0;"><span style="font-size:.86em;">模型回答</span></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">🗄️</span><span style="font-size:.86em;font-weight:600;">input</span><div style="flex:1;min-width:4px"></div><div class="d-caption">INTEGER</div><div class="d-box" style="width:80px;padding:0;margin:0;"><span style="font-size:.86em;">输入用量</span></div></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">🗄️</span><span style="font-size:.86em;font-weight:600;">output</span><div style="flex:1;min-width:4px"></div><div class="d-caption">INTEGER</div><div class="d-box" style="width:80px;padding:0;margin:0;"><span style="font-size:.86em;">输出用量</span></div></div></div>
```

当前数据库文件对应一个教学会话。

它不是生产级多用户会话表。后续需要增加 `session_id`、`user_id`、`tenant_id`、请求标识和时间字段等信息。

### 9.3 为什么只有成功的完整回答才写入数据库？

因为历史消息会成为下一次模型调用的输入。

如果将失败请求产生的空回答或者不完整内容直接写入历史，就可能污染后续对话。

本课采用完整问答一起写入数据库的方式。

需要注意：模型调用和 SQLite 事务并不处于同一个原子事务中。远端调用成功、本地写入失败时，仍然可能产生费用。这需要后续引入请求流水和对账机制。

---

## 十、企业案例：一次 IT 问答的完整执行过程

假设员工询问：“公司 VPN 连接不上怎么办？”

```svg
<svg viewBox="0 0 340 470" width="100%">

      <rect x="35" y="5" width="270" height="34" rx="6" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
      <text x="170" y="26" font-size="12" text-anchor="middle" fill="currentColor">接收用户问题</text>

      <rect x="35" y="55" width="270" height="34" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="170" y="76" font-size="12" text-anchor="middle" fill="currentColor">从 SQLite 读取历史</text>

      <rect x="35" y="105" width="270" height="34" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="170" y="126" font-size="12" text-anchor="middle" fill="currentColor">构建角色消息并裁剪历史</text>

      <rect x="35" y="155" width="270" height="34" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb"></rect>
      <text x="170" y="176" font-size="12" text-anchor="middle" fill="currentColor">计算预计费用</text>

      <rect x="35" y="265" width="270" height="34" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
      <text x="170" y="286" font-size="12" text-anchor="middle" fill="currentColor">调用模型 Provider</text>

      <rect x="35" y="315" width="270" height="34" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
      <text x="170" y="336" font-size="12" text-anchor="middle" fill="currentColor">检查响应与实际用量</text>

      <rect x="35" y="365" width="270" height="34" rx="6" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
      <text x="170" y="386" font-size="12" text-anchor="middle" fill="currentColor">保存完整问答</text>

      <rect x="35" y="415" width="270" height="34" rx="6" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
      <text x="170" y="436" font-size="12" text-anchor="middle" fill="currentColor">输出 JSON 响应</text>

      <path d="M170 39 v16 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M170 89 v16 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M170 139 v16 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M170 299 v16 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M170 349 v16 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M170 399 v16 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

    <path d="M170 189 V198" stroke="#94a3b8"></path>
    <path d="M170 198 L240 222 L170 246 L100 222 Z" fill="#d97706" fill-opacity=".08" stroke="#d97706"></path>
    <text x="170" y="226" font-size="11" text-anchor="middle" fill="currentColor">预算充足？</text>
    <path d="M170 246 V265 M240 222 H260" stroke="#94a3b8" fill="none"></path>
    <text x="180" y="258" font-size="10" fill="#0d9488">是</text>
    <rect x="260" y="206" width="75" height="32" rx="5" fill="#dc2626" fill-opacity=".1" stroke="#dc2626"></rect>
    <text x="297" y="226" text-anchor="middle" font-size="10" fill="#dc2626">拒绝调用</text>
    <text x="247" y="216" font-size="9" fill="#dc2626">否</text>
  </svg>
```

这套流程中，模型只负责生成建议。

是否允许调用模型、使用多少上下文、是否超过预算、是否保存结果，全部由程序决定。

---

## 十一、动手实践

### 11.1 实践源码说明
```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>cli.py</strong></p><div class="d-caption">完整可运行的 CLI 主程序</div></div><button class="d-btn d-btn-outline" type="button" >下载</button></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>test_cli.py</strong></p><div class="d-caption">7 项自动化测试</div></div><button class="d-btn d-btn-outline" type="button" >下载</button></div></div>
```

### 11.2 项目目录

```text
ai-agent-course/
└── day07/
    ├── cli.py
    ├── test_cli.py
    └── session.db    # 运行后自动生成
```

环境要求：

- Python 3.11 或更高版本。
- 无需安装第三方依赖。
- Mock 模式无需 API Key。
- 真实模型模式需要 API Key 和有效模型 ID。

本次实际测试环境为 Python 3.13.5。

### 11.3 实现上下文管理

以下是主程序中的核心代码。

```python
SYSTEM = "你是IT服务台助手。只提供建议，不执行操作。"

def estimate(messages):
    return sum(
        len(m["content"].encode("utf-8")) + 16
        for m in messages
    )

def build(history, question, limit=4096, output=256):
    base = [
        {"role": "developer", "content": SYSTEM}
    ]

    tail = [
        {"role": "user", "content": question}
    ]

    if estimate(base + tail) + output > limit:
        raise ValueError("上下文预算不足")

    for user, answer in reversed(history):
        pair = [
            {"role": "user", "content": user},
            {"role": "assistant", "content": answer},
        ]

        if estimate(base + pair + tail) + output > limit:
            break

        tail = pair + tail

    return base + tail
```

这段代码值得仔细理解。

`reversed(history)` 从最近一轮历史开始遍历。

`tail = pair + tail` 将历史问答插入当前消息之前，从而保持正确的时间顺序。

一旦超过预算，就停止添加更早的历史。

这里的 `estimate()` 使用 UTF-8 字节长度加固定消息开销作为教学代理值。它不是精确 Tokenizer，也不能保证对所有模型形成严格的 Token 上界。真实企业系统需要使用目标模型对应的计量机制。

### 11.4 实现 Mock 模型

```python
def mock(messages, output):
    text = (
        "请检查网络连接。"
        if len(messages) == 2
        else "请继续检查VPN客户端配置。"
    )

    return (
        text,
        estimate(messages),
        len(text.encode("utf-8")),
    )
```

Mock 的目的是验证程序逻辑，而不是模拟真实模型的智能程度。

它只根据消息数量返回预设文本。

因此，Mock 测试通过不能证明真实模型能够正确解决 VPN 故障，只能证明我们的上下文构建和调用流程符合预期。

### 11.5 实现成本计算

```python
from decimal import Decimal

def cost(i, o):
    return (
        Decimal(i) * 2
        + Decimal(o) * 8
    ) / 1000000
```

本课采用教学假设价格：

| 类型 | 每百万 Token |
|---|---|
| 输入 | $2 |
| 输出 | $8 |

为了简化第一周综合项目，这里没有区分缓存输入价格。因此，这是 Day 06 计费模型的简化版本，而不是完整的生产级计费实现。

---

## 十二、实现核心会话控制器

下面是今天最重要的一段代码。

```python
class Session:

    def __init__(self, db, provider=mock):
        self.db = db
        self.provider = provider

        db.execute("""
            CREATE TABLE IF NOT EXISTS turns(
                id INTEGER PRIMARY KEY,
                question TEXT,
                answer TEXT,
                input INTEGER,
                output INTEGER
            )
        """)

    def ask(
        self,
        question,
        limit=4096,
        budget=Decimal("0.05"),
    ):
        if not question.strip():
            raise ValueError("问题不能为空")

        rows = self.db.execute("""
            SELECT question, answer, input, output
            FROM turns ORDER BY id
        """).fetchall()

        history = [(r[0], r[1]) for r in rows]

        messages = build(
            history,
            question,
            limit,
        )

        spent = sum(
            (cost(r[2], r[3]) for r in rows),
            Decimal(0),
        )

        if spent + cost(
            estimate(messages), 256
        ) > budget:
            raise ValueError("费用预算不足")

        text, i, o = self.provider(messages, 256)

        with self.db:
            self.db.execute(
                """
                INSERT INTO turns(
                    question, answer, input, output
                ) VALUES (?, ?, ?, ?)
                """,
                (question, text, i, o),
            )

        return {
            "answer": text,
            "input_tokens": i,
            "output_tokens": o,
            "estimated_usd": str(cost(i, o)),
        }
```

### 12.1 这段代码包含了哪些工程思想？

| 代码 | 对应工程能力 |
|---|---|
| `provider=mock` | 依赖注入 |
| `question.strip()` | 输入校验 |
| `SELECT ...` | 状态恢复 |
| `build()` | 上下文管理 |
| `spent + cost()` | 调用前预算检查 |
| `self.provider()` | 模型能力抽象 |
| `with self.db` | 本地事务管理 |
| SQL `?` 参数 | 参数化查询 |
| `return {...}` | 结构化应用响应 |

这里的结构化响应由应用程序构建，而不是由模型直接生成 JSON。它与 Day 05 的模型结构化输出属于两个不同层次。

本课暂未将 Day 05 的工单 Schema 校验完整集成进来，这会作为选做扩展。

---

## 十三、运行程序

将两个 Python 文件放到同一目录。

```bash
cd day07

python3 --version

python3 cli.py --provider mock
```

输入：

```text
VPN
然后呢
/exit
```

本次实际运行结果：

```json
{
  "answer": "请检查网络连接。",
  "input_tokens": 97,
  "output_tokens": 24,
  "estimated_usd": "0.000386"
}
```

第二轮：

```json
{
  "answer": "请继续检查VPN客户端配置。",
  "input_tokens": 162,
  "output_tokens": 36,
  "estimated_usd": "0.000612"
}
```

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
    <div class="d-box d-card" style="">
      <div class="d-caption">两轮累计模拟用量</div>
      <div class="d-title" style="font-size:1.55em">319 Token</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-card" style="">
      <div class="d-caption">两轮累计教学费用</div>
      <div class="d-title" style="font-size:1.55em">$0.000998</div>
    </div>
  </div></div>
```

### 13.1 验证持久化

退出程序后，再次执行：

```bash
python3 cli.py --provider mock
```

此时程序将从 `session.db` 恢复历史消息。

如果希望创建新的独立会话，可以指定新的数据库文件：

```bash
python3 cli.py --db another-session.db
```

查看数据库内容：

```bash
python3 -c "import sqlite3; print(sqlite3.connect('session.db').execute('SELECT * FROM turns').fetchall())"
```

---

## 十四、连接真实模型

上文给出的主程序已经包含 OpenAI Responses API 适配器。

其核心实现如下：

```python
def real(messages, output):
    payload = dict(
        model=os.environ["MODEL_ID"],
        input=messages,
        max_output_tokens=output,
        store=False,
    )

    req = urllib.request.Request(
        "https://api.openai.com/v1/responses",
        json.dumps(payload).encode(),
        {
            "Authorization":
                "Bearer " + os.environ["OPENAI_API_KEY"],
            "Content-Type": "application/json",
        },
    )

    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)

    if data["status"] != "completed":
        raise ValueError("响应未完成，用量待对账")

    parts = [
        p
        for m in data["output"]
        if m["type"] == "message"
        for p in m["content"]
    ]

    if any(p["type"] == "refusal" for p in parts):
        raise ValueError("模型拒绝，用量待对账")

    text = "".join(
        p["text"]
        for p in parts
        if p["type"] == "output_text"
    )

    u = data["usage"]
    i, o = u["input_tokens"], u["output_tokens"]

    if not text.strip() or any(
        type(n) != int or n < 0 for n in (i, o)
    ):
        raise ValueError("无效响应")

    return text, i, o
```

本次已核对 OpenAI Responses API 的官方接口说明，包括输入消息、输出 Token 限制、响应内容和 Usage 字段。

### 14.1 在 Mac 上运行真实模型

以下步骤适用于 macOS 默认的 zsh：

```bash
read -s "OPENAI_API_KEY?请输入API Key: "
export OPENAI_API_KEY

export MODEL_ID="你的实际模型ID"

python3 cli.py \
  --provider openai \
  --db real-session.db
```

使用单独的数据库，是为了避免将 Mock 的估算用量与真实模型的返回用量混在一起。

**注意：真实模型调用可能产生实际费用。** 本次没有使用真实 API Key 进行在线测试，因此真实模型适配器属于已编写、已核对接口文档，但尚未完成端到端联调的状态。

---

## 十五、自动化测试

执行：

```bash
python3 -m unittest -v
```

本次已经实际执行测试，结果如下。

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-title" style="font-size:1.28em">7 项测试全部通过</div><div class="d-caption">Python 3.13.5 · SQLite 内存数据库</div></div></div>
```

---

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✓</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;font-weight:600;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✓</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;font-weight:600;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✓</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;font-weight:600;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✓</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;font-weight:600;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✓</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;font-weight:600;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✓</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;font-weight:600;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;color:#16a34a;">✓</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;font-weight:600;"></span><div class="d-caption"></div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div>
```

### 15.1 为什么测试比模型回答更重要？

假设我们修改了上下文管理代码。

如果没有自动化测试，每次修改后都需要人工调用模型来验证是否正常。

这不仅慢，而且可能产生费用。

通过 Mock，我们可以在不访问模型服务的情况下验证：

- 预算不足时是否阻止调用。
- 历史消息是否正确裁剪。
- 模型调用失败后是否污染数据库。
- 成本计算是否正确。
- 应用是否能够恢复会话状态。

后续第十周会进一步学习模型评测与回归测试。届时将区分两种测试：确定性的程序逻辑测试，以及具有概率性的模型能力评测。

---

## 十六、交互实验：多轮对话的成本增长

```widget
<div class="d-box d-card" style=""><p class="d-p"><strong>会话成本模拟器</strong></p><div class="d-row" style="align-items:center;"><span class="d-label">对话轮数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>10</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">10</span></div><input type="range" class="d-slider-input" min="1" max="100" step="1" value="10" style="--fill:9.09%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><span class="d-label">系统指令 Token</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>500</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">500</span></div><input type="range" class="d-slider-input" min="100" max="3000" step="100" value="500" style="--fill:13.79%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><span class="d-label">每轮用户 Token</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>100</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">100</span></div><input type="range" class="d-slider-input" min="50" max="1000" step="50" value="100" style="--fill:5.26%" data-sid="c3" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><span class="d-label">每轮回答 Token</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>200</strong></p></div><div class="d-slider-wrap" data-slider="c4"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c4">200</span></div><input type="range" class="d-slider-input" min="50" max="2000" step="50" value="200" style="--fill:7.69%" data-sid="c4" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><span class="d-label">最多保留历史轮数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3</strong></p></div><div class="d-slider-wrap" data-slider="c5"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c5">3</span></div><input type="range" class="d-slider-input" min="0" max="20" step="1" value="3" style="--fill:15.00%" data-sid="c5" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">保留全部历史</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>19,500 Token</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:15px;border-radius:4px;"><div class="d-box d-bar" style="background:#64748b;width:100%;height:15px;border-radius:4px;"></div></div><div class="d-row" style="align-items:center;"><span style="font-size:.86em;">裁剪历史</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>13,200 Token</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:15px;border-radius:4px;"><div class="d-box d-bar" style="background:#0d9488;width:67.6923076923077%;height:15px;border-radius:4px;"></div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">完整历史费用</div>
      <div class="d-title" style="font-size:1.28em">$0.0550</div>
    </div><div class="d-grid-item">
      <div class="d-caption">裁剪历史费用</div>
      <div class="d-title" style="font-size:1.28em">$0.0424</div>
    </div></div><span style="color:#16a34a;font-weight:600;">模拟费用降低 22.9%</span><div class="d-caption">假设每轮长度固定，输入 $2/M、输出 $8/M，不考虑缓存、消息封装开销和其他费用。</div></div>
```

建议将对话轮数调整到 100，再观察保留全部历史与仅保留最近三轮历史的成本差异。

但要记住：减少成本不等于提升系统质量。如果裁剪掉了完成任务所需的重要信息，模型回答的质量可能下降。

---

## 十七、距离真正的 Agent 还有多远？

今天完成的程序已经是一个基础 LLM 应用，但还不是具备自主任务执行能力的完整 Agent。

```svg
<svg viewBox="0 0 340 300" width="100%">

      <rect x="10" y="5" width="320" height="44" rx="6" fill="#64748b" fill-opacity=".08" stroke="#64748b" stroke-dasharray="none"></rect>
      <text x="22" y="22" font-size="12" font-weight="bold" fill="#64748b">LLM</text>
      <text x="22" y="38" font-size="10" fill="currentColor">生成文字与语义推理</text>

      <rect x="10" y="65" width="320" height="44" rx="6" fill="#0d9488" fill-opacity=".08" stroke="#0d9488" stroke-dasharray="none"></rect>
      <text x="22" y="82" font-size="12" font-weight="bold" fill="#0d9488">LLM 应用</text>
      <text x="22" y="98" font-size="10" fill="currentColor">上下文、会话、成本管理</text>

        <rect x="247" y="72" width="73" height="21" rx="4" fill="#0d9488"></rect>
        <text x="283.5" y="86" font-size="10" text-anchor="middle" fill="#ffffff">当前位置</text>

      <rect x="10" y="125" width="320" height="44" rx="6" fill="#2563eb" fill-opacity=".08" stroke="#2563eb" stroke-dasharray="4 3"></rect>
      <text x="22" y="142" font-size="12" font-weight="bold" fill="#2563eb">工具型 AI 助手</text>
      <text x="22" y="158" font-size="10" fill="currentColor">选择工具、获取外部数据</text>

      <rect x="10" y="185" width="320" height="44" rx="6" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed" stroke-dasharray="4 3"></rect>
      <text x="22" y="202" font-size="12" font-weight="bold" fill="#7c3aed">AI Agent</text>
      <text x="22" y="218" font-size="10" fill="currentColor">任务规划、控制循环、执行反馈</text>

      <rect x="10" y="245" width="320" height="44" rx="6" fill="#d97706" fill-opacity=".08" stroke="#d97706" stroke-dasharray="4 3"></rect>
      <text x="22" y="262" font-size="12" font-weight="bold" fill="#d97706">企业 Agent 系统</text>
      <text x="22" y="278" font-size="10" fill="currentColor">权限、安全、评测、部署与治理</text>

      <path d="M170 49 v16 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M170 109 v16 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M170 169 v16 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <path d="M170 229 v16 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

  </svg>
```

例如，用户问：

> 帮我查询公司 VPN 服务是否发生故障。

今天的程序只能根据模型已有知识生成建议。

它没有能力主动查询企业监控系统，也无法根据查询结果决定下一步操作。

第二周我们将引入 Tool Calling，让模型可以请求程序调用外部工具。

第三周将引入 Agent 控制循环，使系统具备根据执行结果继续决策的能力。

---

## 十八、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;"><p class="d-p"><strong>必做作业</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0 / 5</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **运行完整 CLI**

      <span style="font-size:.86em;">使用 Mock 模式完成至少三轮问答。</span>

      <div class="d-caption">验收标准：程序正常返回结构化 JSON，并记录用量。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **验证会话持久化**

      <span style="font-size:.86em;">退出程序后重新启动，检查 SQLite 历史。</span>

      <div class="d-caption">验收标准：此前问答记录仍然存在。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **执行全部测试**

      <span style="font-size:.86em;">运行 python3 -m unittest -v。</span>

      <div class="d-caption">验收标准：7 项测试全部通过。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **验证预算拒绝**

      <span style="font-size:.86em;">将 Session.ask 的 budget 设置为 Decimal('0')。</span>

      <div class="d-caption">验收标准：调用被拒绝，数据库不增加记录。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **增加会话统计功能**

      <span style="font-size:.86em;">实现 /stats 命令，输出历史轮数、累计输入、输出与费用。</span>

      <div class="d-caption">验收标准：统计结果与数据库记录一致。</div>
    </span></label></div>
```

### 18.1 `/stats` 功能参考实现

在 `Session` 类中增加：

```python
def stats(self):
    rows = self.db.execute(
        "SELECT input, output FROM turns"
    ).fetchall()

    total_input = sum(r[0] for r in rows)
    total_output = sum(r[1] for r in rows)

    return {
        "turns": len(rows),
        "input_tokens": total_input,
        "output_tokens": total_output,
        "total_tokens": total_input + total_output,
        "estimated_usd": str(
            cost(total_input, total_output)
        ),
    }
```

然后在命令行循环中增加：

```python
if q == "/stats":
    print(
        json.dumps(
            s.stats(),
            ensure_ascii=False,
        )
    )
    continue
```

使用本课实际演示的两轮 Mock 数据，预期统计结果为：

```json
{
  "turns": 2,
  "input_tokens": 259,
  "output_tokens": 60,
  "total_tokens": 319,
  "estimated_usd": "0.000998"
}
```

此扩展为作业参考实现，尚未合入本次已经测试的主程序。

### 18.2 选做作业

将 Day 05 的结构化工单输出能力集成进 CLI。

要求模型返回故障分类、问题描述、处理建议以及是否需要人工介入等字段，并在应用层进行类型和业务规则校验。

验收标准是：合法工单可以保存，非法字段和不完整输出被拒绝，不允许模型直接触发高风险操作。

---

## 十九、知识自测

提交并查看答案

---

## 二十、第一周学习总结

```svg
<svg viewBox="0 0 340 355" width="100%">
    <rect x="55" y="5" width="230" height="40" rx="7" fill="#2563eb" fill-opacity=".1" stroke="#2563eb"></rect>
    <text x="170" y="29" font-size="14" font-weight="bold" text-anchor="middle" fill="currentColor">大模型应用基础</text>
    <path d="M170 45 V60 H85 V75 M170 60 H255 V75" stroke="#94a3b8" fill="none"></path>

      <rect x="5" y="75" width="160" height="45" rx="6" fill="#2563eb" fill-opacity=".06" stroke="#2563eb"></rect>
      <text x="85" y="93" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">AI 基础</text>
      <text x="85" y="109" text-anchor="middle" font-size="10" fill="currentColor">能力与边界</text>

      <rect x="175" y="75" width="160" height="45" rx="6" fill="#2563eb" fill-opacity=".06" stroke="#2563eb"></rect>
      <text x="255" y="93" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">生成原理</text>
      <text x="255" y="109" text-anchor="middle" font-size="10" fill="currentColor">预测后续Token</text>

      <rect x="5" y="140" width="160" height="45" rx="6" fill="#2563eb" fill-opacity=".06" stroke="#2563eb"></rect>
      <text x="85" y="158" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">上下文管理</text>
      <text x="85" y="174" text-anchor="middle" font-size="10" fill="currentColor">Token与窗口</text>

      <rect x="175" y="140" width="160" height="45" rx="6" fill="#2563eb" fill-opacity=".06" stroke="#2563eb"></rect>
      <text x="255" y="158" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Prompt</text>
      <text x="255" y="174" text-anchor="middle" font-size="10" fill="currentColor">角色与指令</text>

      <rect x="5" y="205" width="160" height="45" rx="6" fill="#2563eb" fill-opacity=".06" stroke="#2563eb"></rect>
      <text x="85" y="223" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">结构化输出</text>
      <text x="85" y="239" text-anchor="middle" font-size="10" fill="currentColor">JSON与校验</text>

      <rect x="175" y="205" width="160" height="45" rx="6" fill="#2563eb" fill-opacity=".06" stroke="#2563eb"></rect>
      <text x="255" y="223" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">模型 API</text>
      <text x="255" y="239" text-anchor="middle" font-size="10" fill="currentColor">适配与成本</text>

    <path d="M85 120 V140 M255 120 V140 M85 185 V205 M255 185 V205 M85 250 V275 H170 V295 M255 250 V275 H170" stroke="#94a3b8" fill="none"></path>
    <rect x="20" y="295" width="300" height="50" rx="7" fill="#0d9488" fill-opacity=".1" stroke="#0d9488"></rect>
    <text x="170" y="315" font-size="13" font-weight="bold" text-anchor="middle" fill="#0d9488">第一个完整 LLM 应用</text>
    <text x="170" y="333" font-size="10" text-anchor="middle" fill="currentColor">会话 · 模型适配 · 预算 · 持久化 · 测试</text>
  </svg>
```

```widget
<div class="d-row" style="align-items:center;"><p class="d-p"><strong>12 周课程推送进度</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">8.33%</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;">○</span><div class="d-caption">W</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption"></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;">○</span><div class="d-caption">W</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption"></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;">○</span><div class="d-caption">W</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption"></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;">○</span><div class="d-caption">W</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption"></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;">○</span><div class="d-caption">W</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption"></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;">○</span><div class="d-caption">W</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption"></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;">○</span><div class="d-caption">W</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption"></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;">○</span><div class="d-caption">W</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption"></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;">○</span><div class="d-caption">W</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption"></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;">○</span><div class="d-caption">W</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption"></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;">○</span><div class="d-caption">W</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption"></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:0.9em;">○</span><div class="d-caption">W</div><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption"></div></div>
```

第一周课程内容已全部推送，但这不代表第一周的学习和作业已经完成。

## 二十一、参考资料

官方 API 文档核对日期：2026 年 12 月 12 日。

| 资料 | 阅读重点 |
|---|---|
| [OpenAI Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create) | 请求、响应、Usage |
| [Python sqlite3](https://docs.python.org/3/library/sqlite3.html) | 数据库连接、事务、参数化查询 |
| [Python argparse](https://docs.python.org/3/library/argparse.html) | 命令行参数 |
| [Python unittest](https://docs.python.org/3/library/unittest.html) | 自动化测试 |
| [Python decimal](https://docs.python.org/3/library/decimal.html) | 十进制金额计算 |
| [Python urllib.request](https://docs.python.org/3/library/urllib.request.html) | HTTP 请求 |

OpenAI API 文档为本次实际检索核对的资料。Python 文档为延伸阅读入口，相关标准库代码已实际运行，但未逐篇重新检索文档。
