---
lesson: 17
week: 3
day: 3
title: "深入理解 Agent Loop：智能体控制循环"
duration: "70分钟"
license: CC-BY-NC-SA-4.0
---
# 第 17 课：深入理解 Agent Loop：智能体控制循环
```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>17 / 84</strong></p></div>
```
上一课，我们学习了 Workflow 与 Agent 的区别，知道了 Agent 可以根据目标和环境反馈动态决定下一步行动。

那么，这种动态决策究竟是怎么实现的？为什么普通的大模型只能回答问题，而 Claude Code、Codex 等智能体却可以不断读取文件、修改代码、执行测试，并根据测试结果继续修复问题？

这背后有一个非常重要的运行机制：**Agent Loop（智能体控制循环）。**

今天，我们开始从应用开发者的视角，逐步理解 Agent Runtime 的内部运行原理。

## 一、学习目标

- 理解 Agent Loop 的完整生命周期，以及模型与宿主程序的职责边界。
- 掌握 Observe、Decide、Act、Update、Stop 五个核心环节。
- 从零实现一个具有工具调用、状态更新、执行日志、预算限制和安全校验能力的 Agent Loop。

| 学习环节 | 时间 |
|---|---|
| 核心理论 | 25分钟 |
| 企业案例 | 10分钟 |
| 编程实践 | 25分钟 |
| 作业与自测 | 10分钟 |

## 二、为什么 Agent 需要控制循环？

### 2.1 普通 LLM 应用的运行方式

我们之前开发的大模型问答程序，通常采用一次请求、一次响应的方式。

```svg
<svg viewBox="0 0 340 160" width="100%">
    <defs><marker id="a17" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker></defs>

      <rect x="5" y="40" width="90" height="65" rx="8" fill="#64748b" fill-opacity=".12" stroke="#64748b"></rect>
      <text x="50" y="65" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">用户</text>
      <text x="50" y="85" text-anchor="middle" font-size="11" fill="currentColor">提出问题</text>

      <rect x="125" y="40" width="90" height="65" rx="8" fill="#7c3aed" fill-opacity=".12" stroke="#7c3aed"></rect>
      <text x="170" y="65" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">LLM</text>
      <text x="170" y="85" text-anchor="middle" font-size="11" fill="currentColor">生成答案</text>

      <rect x="245" y="40" width="90" height="65" rx="8" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
      <text x="290" y="65" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">应用程序</text>
      <text x="290" y="85" text-anchor="middle" font-size="11" fill="currentColor">返回结果</text>

    <path d="M95 72 H122 M215 72 H242" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#a17)"></path>
    <text x="170" y="135" text-anchor="middle" font-size="12" fill="currentColor">一次模型调用，完成一次回答</text>
  </svg>
```

例如用户提出：

> 帮我分析一下订单系统为什么出现大量 HTTP 500 错误。

如果只是把这个问题发送给 LLM，它可能回答：

- 检查服务器日志。
- 检查数据库连接。
- 检查 CPU 和内存使用情况。
- 检查最近的代码发布记录。

这些建议可能很有价值，但模型并没有真正执行调查。

它只是根据已有知识生成了一段文本。

### 2.2 Agent 的运行方式

Agent 不仅可以生成建议，还可以通过宿主程序调用工具、获取真实数据，并根据数据继续决策。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 390" width="100%">
    <defs><marker id="b17" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker></defs>
    <rect x="85" y="4" width="170" height="35" rx="6" fill="#64748b"></rect>
    <text x="170" y="26" text-anchor="middle" fill="white" font-size="12">目标：调查 HTTP 500</text>
    <path d="M170 39 V55" stroke="#94a3b8" marker-end="url(#b17)"></path>
    <rect x="12" y="56" width="316" height="270" rx="12" fill="#7c3aed" fill-opacity=".04" stroke="#7c3aed" stroke-dasharray="5 4"></rect>
    <text x="24" y="76" fill="#7c3aed" font-size="12" font-weight="bold">Agent Loop</text>

      <rect x="48" y="87" width="244" height="34" rx="6" fill="#2563eb"></rect>
      <text x="170" y="108" text-anchor="middle" font-size="12" fill="white">Observe · 读取当前状态</text>
      <path d="M170 121 V136" stroke="#94a3b8" marker-end="url(#b17)"></path>

      <rect x="48" y="137" width="244" height="34" rx="6" fill="#7c3aed"></rect>
      <text x="170" y="158" text-anchor="middle" font-size="12" fill="white">Decide · 模型选择行动</text>
      <path d="M170 171 V186" stroke="#94a3b8" marker-end="url(#b17)"></path>

      <rect x="48" y="187" width="244" height="34" rx="6" fill="#0d9488"></rect>
      <text x="170" y="208" text-anchor="middle" font-size="12" fill="white">Act · 宿主程序执行工具</text>
      <path d="M170 221 V236" stroke="#94a3b8" marker-end="url(#b17)"></path>

      <rect x="48" y="237" width="244" height="34" rx="6" fill="#64748b"></rect>
      <text x="170" y="258" text-anchor="middle" font-size="12" fill="white">Update · 保存观察结果</text>

    <path d="M170 271 V280" stroke="#94a3b8"></path>
    <path d="M170 280 L236 299 L170 318 L104 299Z" fill="#d97706" fill-opacity=".14" stroke="#d97706"></path>
    <text x="170" y="303" text-anchor="middle" fill="currentColor" font-size="11">是否继续？</text>
    <path d="M236 299 H310 V104 H294" fill="none" stroke="#7c3aed" stroke-width="1.5" marker-end="url(#b17)"></path>
    <text x="277" y="290" fill="#7c3aed" font-size="11">继续</text>
    <path d="M170 318 V346" stroke="#94a3b8" marker-end="url(#b17)"></path>
    <rect x="85" y="347" width="170" height="35" rx="6" fill="#0d9488"></rect>
    <text x="170" y="369" text-anchor="middle" font-size="12" fill="white">结束并输出调查报告</text>
  </svg><div class="d-caption">典型 Agent 控制循环的简化示意。终止条件实际上应在多个执行阶段进行检查。</div></div>
```

Agent 与普通 LLM 应用最大的区别之一，就是它建立了一个持续的反馈闭环。

每一次行动的结果，都可能影响下一次行动。

## 三、深入理解 Agent Loop 的五个环节

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 270" width="100%">
    <defs><marker id="c17" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker></defs>

      <rect x="110" y="5" width="115" height="54" rx="8" fill="#2563eb"></rect>
      <text x="167.5" y="27" text-anchor="middle" font-size="14" font-weight="bold" fill="white">Observe</text>
      <text x="167.5" y="45" text-anchor="middle" font-size="12" fill="white">观察</text>

      <rect x="225" y="85" width="115" height="54" rx="8" fill="#7c3aed"></rect>
      <text x="282.5" y="107" text-anchor="middle" font-size="14" font-weight="bold" fill="white">Decide</text>
      <text x="282.5" y="125" text-anchor="middle" font-size="12" fill="white">决策</text>

      <rect x="110" y="165" width="115" height="54" rx="8" fill="#0d9488"></rect>
      <text x="167.5" y="187" text-anchor="middle" font-size="14" font-weight="bold" fill="white">Act</text>
      <text x="167.5" y="205" text-anchor="middle" font-size="12" fill="white">行动</text>

      <rect x="0" y="85" width="115" height="54" rx="8" fill="#64748b"></rect>
      <text x="57.5" y="107" text-anchor="middle" font-size="14" font-weight="bold" fill="white">Update</text>
      <text x="57.5" y="125" text-anchor="middle" font-size="12" fill="white">更新</text>

    <path d="M225 32 H282 V82 M282 139 V192 H228 M110 192 H57 V142 M57 85 V32 H107" fill="none" stroke="#94a3b8" stroke-width="1.5" marker-end="url(#c17)"></path>
    <text x="170" y="106" text-anchor="middle" font-size="14" font-weight="bold" fill="currentColor">Agent</text>
    <text x="170" y="124" text-anchor="middle" font-size="12" fill="currentColor">Runtime</text>
    <path d="M170 219 V233" stroke="#94a3b8" marker-end="url(#c17)"></path>
    <rect x="105" y="234" width="130" height="32" rx="6" fill="#d97706" fill-opacity=".15" stroke="#d97706"></rect>
    <text x="170" y="254" text-anchor="middle" font-size="12" fill="currentColor">Stop · 终止控制</text>
  </svg><div class="d-caption">本课程采用的五环节教学模型，并非所有 Agent 框架都使用相同的术语。</div></div>
```

### 3.1 Observe：观察

Observe 是指 Agent 获取当前任务所需要的信息。

这些信息可能来自用户输入、历史消息、工具返回结果、数据库、任务状态或外部事件。

例如，调查订单系统故障时，Agent 可能已经掌握：

```json
{
  "goal": "调查订单系统HTTP 500错误",
  "observations": {
    "logs": {
      "error": "Database connection timeout"
    }
  }
}
```

此时，Agent 获得了一个重要线索：数据库连接超时。

观察并不等于理解。观察是获得信息，理解和决策则属于下一阶段。

另外，工具返回的数据不一定可信。日志、网页和文件中都可能包含错误信息甚至恶意指令，因此观察结果必须被当作数据处理，而不是无条件执行的命令。

### 3.2 Decide：决策

决策阶段负责根据当前目标、观察结果和可用工具，选择下一步行动。

例如：

```json
{
  "action": "call_tool",
  "tool": "query_database_metrics",
  "arguments": {
    "service": "order-service"
  }
}
```

这里有一个非常重要的概念：

**大模型输出工具调用请求，不代表工具已经被执行。**

模型只是在生成一种结构化的行动建议。真正执行工具的是宿主程序。

这与你熟悉的后端架构有些类似：客户端提交请求，服务端负责校验和执行，而不是客户端直接操作数据库。

### 3.3 Act：行动

宿主程序收到模型的行动建议后，通常需要完成以下工作：

| 执行阶段 | 作用 |
|---|---|
| 工具查找 | 确认工具是否存在 |
| 参数校验 | 确认参数类型与取值合法 |
| 权限检查 | 确认当前用户有权执行 |
| 预算检查 | 确认未超出调用限制 |
| 工具执行 | 调用真实函数或外部服务 |
| 结果处理 | 返回结构化观察结果 |

假设数据库监控工具返回：

```json
{
  "active_connections": 100,
  "max_connections": 100,
  "waiting_requests": 35
}
```

Agent 获得了新的调查证据：数据库连接数已经达到上限。

但这仍然不能直接证明根本原因。例如，连接池配置不合理、慢查询和连接泄漏，都可能造成类似现象。

### 3.4 Update：更新状态

如果工具返回的数据没有保存到状态中，下一轮决策就无法利用之前的调查结果。

更新后的状态可能如下：

```json
{
  "goal": "调查订单系统HTTP 500错误",
  "observations": {
    "logs": {
      "error": "Database connection timeout"
    },
    "database_metrics": {
      "active_connections": 100,
      "max_connections": 100,
      "waiting_requests": 35
    }
  },
  "tool_calls": 2,
  "status": "running"
}
```

这就是 Agent 状态管理的基础。

在实际系统中，需要区分两类状态：

| 类型 | 示例 |
|---|---|
| 业务状态 | 调查目标、已获取证据、待处理任务 |
| 运行状态 | 调用次数、剩余预算、错误记录、执行状态 |

后续学习状态机、记忆系统和持久化时，我们会进一步扩展这个结构。

### 3.5 Stop：终止控制

Agent 不能无限执行下去。

如果一个模型不断认为自己还需要查询更多资料，系统可能持续调用工具，产生大量成本，甚至一直无法结束。

因此，终止控制必须由 Runtime 实施。

| 终止原因 | 示例 |
|---|---|
| 正常完成 | 已获得足够证据 |
| 达到轮数限制 | 最多执行10轮 |
| 达到工具预算 | 最多调用5次工具 |
| 达到时间限制 | 任务超过规定时间 |
| 权限失败 | 请求调用未授权工具 |
| 人工介入 | 下一步需要审批 |
| 用户取消 | 用户主动停止任务 |
| 不可恢复错误 | 外部服务持续不可用 |

其中，模型可以建议任务结束，但是否允许继续执行，最终应由宿主程序控制。

## 四、模型与 Agent Runtime 的职责区别

```svg
<svg viewBox="0 0 340 340" width="100%">
    <defs><marker id="d17" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6Z" fill="#94a3b8"></path></marker></defs>
    <rect x="8" y="4" width="324" height="92" rx="9" fill="#7c3aed" fill-opacity=".08" stroke="#7c3aed"></rect>
    <text x="170" y="25" text-anchor="middle" fill="#7c3aed" font-weight="bold" font-size="14">LLM：决策与语言能力</text>

      <rect x="18" y="43" width="96" height="35" rx="5" fill="#7c3aed"></rect>
      <text x="66" y="65" text-anchor="middle" fill="white" font-size="11">理解目标</text>

      <rect x="122" y="43" width="96" height="35" rx="5" fill="#7c3aed"></rect>
      <text x="170" y="65" text-anchor="middle" fill="white" font-size="11">选择行动</text>

      <rect x="226" y="43" width="96" height="35" rx="5" fill="#7c3aed"></rect>
      <text x="274" y="65" text-anchor="middle" fill="white" font-size="11">生成报告</text>

    <path d="M130 96 V124 M210 124 V96" stroke="#94a3b8" marker-end="url(#d17)"></path>
    <text x="170" y="115" text-anchor="middle" font-size="10" fill="currentColor">消息</text>
    <rect x="8" y="125" width="324" height="125" rx="9" fill="#2563eb" fill-opacity=".07" stroke="#2563eb"></rect>
    <text x="170" y="146" text-anchor="middle" fill="#2563eb" font-weight="bold" font-size="14">Agent Runtime：执行与控制</text>

      <rect x="18" y="159" width="96" height="31" rx="5" fill="#2563eb" fill-opacity=".14"></rect>
      <text x="66" y="179" text-anchor="middle" font-size="11" fill="currentColor">控制循环</text>

      <rect x="122" y="159" width="96" height="31" rx="5" fill="#2563eb" fill-opacity=".14"></rect>
      <text x="170" y="179" text-anchor="middle" font-size="11" fill="currentColor">状态管理</text>

      <rect x="226" y="159" width="96" height="31" rx="5" fill="#2563eb" fill-opacity=".14"></rect>
      <text x="274" y="179" text-anchor="middle" font-size="11" fill="currentColor">权限校验</text>

      <rect x="18" y="199" width="96" height="31" rx="5" fill="#2563eb" fill-opacity=".14"></rect>
      <text x="66" y="219" text-anchor="middle" font-size="11" fill="currentColor">工具执行</text>

      <rect x="122" y="199" width="96" height="31" rx="5" fill="#2563eb" fill-opacity=".14"></rect>
      <text x="170" y="219" text-anchor="middle" font-size="11" fill="currentColor">预算限制</text>

      <rect x="226" y="199" width="96" height="31" rx="5" fill="#2563eb" fill-opacity=".14"></rect>
      <text x="274" y="219" text-anchor="middle" font-size="11" fill="currentColor">日志追踪</text>

    <path d="M170 250 V270" stroke="#94a3b8" marker-end="url(#d17)"></path>
    <rect x="8" y="271" width="324" height="65" rx="9" fill="#0d9488" fill-opacity=".08" stroke="#0d9488"></rect>
    <text x="170" y="290" text-anchor="middle" fill="#0d9488" font-weight="bold" font-size="12">外部环境与工具</text>

      <rect x="18" y="299" width="96" height="26" rx="5" fill="#0d9488" fill-opacity=".15"></rect>
      <text x="66" y="316" text-anchor="middle" font-size="11" fill="currentColor">文件系统</text>

      <rect x="122" y="299" width="96" height="26" rx="5" fill="#0d9488" fill-opacity=".15"></rect>
      <text x="170" y="316" text-anchor="middle" font-size="11" fill="currentColor">企业 API</text>

      <rect x="226" y="299" width="96" height="26" rx="5" fill="#0d9488" fill-opacity=".15"></rect>
      <text x="274" y="316" text-anchor="middle" font-size="11" fill="currentColor">数据库</text>

  </svg>
```

我们可以把 LLM 类比为一个能够提出行动方案的决策模块，而 Runtime 是负责执行这些方案的工程系统。

但这个类比也有边界：模型不是可靠的业务规则引擎，它的输出可能存在错误、不确定性或不符合权限要求的内容。

所以不能将所有控制权交给模型。

| 能力 | LLM | Runtime |
|---|---|---|
| 理解自然语言 | ✓ |  |
| 提出下一步行动 | ✓ |  |
| 执行工具 |  | ✓ |
| 强制权限检查 |  | ✓ |
| 管理任务状态 |  | ✓ |
| 强制成本限制 |  | ✓ |
| 生成自然语言报告 | ✓ |  |
| 保存审计记录 |  | ✓ |

这也是为什么开发 Agent 不等于调用一个大模型 API。

真正的工程复杂度，大量集中在 Runtime 层。

## 五、企业案例：模拟一次故障调查

假设公司的订单服务出现大量 HTTP 500 错误。我们设计一个只读运维 Agent，帮助值班工程师调查故障。

Agent 拥有三个工具：

| 工具 | 功能 |
|---|---|
| `query_logs` | 查询应用错误日志 |
| `query_database` | 查询数据库连接指标 |
| `query_deployments` | 查询最近发布记录 |

Agent 可以收集证据、分析问题并生成调查报告，但不能重启服务、修改数据库配置、删除数据或回滚生产版本。

### 5.1 交互式 Agent Loop 实验

点击下面的按钮，逐轮观察 Agent 的运行过程。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Agent Runtime 模拟器</div><div class="d-caption">使用预设决策与模拟数据，不调用真实模型或生产系统。</div><span class="d-label">故障场景</span><div class="d-radiogroup" data-rgid="c1" data-value="db" style=""><label class="d-choice d-radio" data-rval="db"><span class="d-radio-dot"></span><span>数据库连接异常</span></label><label class="d-choice d-radio" data-rval="api"><span class="d-radio-dot"></span><span>接口参数异常</span></label></div><span class="d-label">最大工具调用次数</span><div class="d-seg" data-sid="c2"><button class="d-seg-btn" type="button" data-sid="c2" data-val="1">1次</button><button class="d-seg-btn" type="button" data-sid="c2" data-val="2">2次</button><button class="d-seg-btn sel" type="button" data-sid="c2" data-val="3">3次</button></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">工具调用</div>
      <div class="d-title" style="font-size:1.28em">0</div>
    </div><div class="d-grid-item">
      <div class="d-caption">剩余预算</div>
      <div class="d-title" style="font-size:1.28em">3</div>
    </div><div class="d-grid-item">
      <div class="d-caption">运行状态</div>
      <span style="color:default;font-weight:600;">待启动</span>
    </div></div><div class="d-box" style="background:var(--d-panel2);border-radius:8px;padding:calc(var(--d-unit) * 3);"><span style="font-weight:600;">任务：调查订单系统 HTTP 500</span><div class="d-caption">等待第一次模型决策。</div></div><div class="d-row" style=""><button class="d-btn d-btn-block" type="button"  data-bsid="b3">启动 Agent</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b4"><span class="d-icon">🔄</span> 重置</button></div></div>
```

建议你分别选择两种故障场景，再将最大工具调用次数设置为1次。

你会发现两个重要现象：

第一，观察结果不同，后续执行路径可能不同。

第二，即使模型希望继续执行，Runtime 也可以通过预算限制强制停止任务。

## 六、Agent Loop 的消息交互原理

在真实 LLM Agent 中，模型通常需要多轮接收消息。

以下是一个抽象的交互时序，不绑定具体模型供应商的 API 格式。

```svg
<svg viewBox="0 0 340 380" width="100%">
    <defs><marker id="e17" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0 0 L5 3 L0 6Z" fill="#94a3b8"></path></marker></defs>

      <rect x="4" y="4" width="78" height="30" rx="5" fill="#2563eb"></rect>
      <text x="43" y="23" text-anchor="middle" fill="white" font-size="12">Runtime</text>
      <path d="M43 34 V375" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="131" y="4" width="78" height="30" rx="5" fill="#7c3aed"></rect>
      <text x="170" y="23" text-anchor="middle" fill="white" font-size="12">LLM</text>
      <path d="M170 34 V375" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="258" y="4" width="78" height="30" rx="5" fill="#0d9488"></rect>
      <text x="297" y="23" text-anchor="middle" fill="white" font-size="12">工具</text>
      <path d="M297 34 V375" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <text x="106.5" y="59" text-anchor="middle" font-size="10" fill="currentColor">目标 + 工具描述</text>
      <path d="M43 67 H170" stroke="#94a3b8" marker-end="url(#e17)"></path>

      <text x="106.5" y="97" text-anchor="middle" font-size="10" fill="currentColor">调用日志工具</text>
      <path d="M170 105 H43" stroke="#94a3b8" marker-end="url(#e17)"></path>

      <text x="170" y="135" text-anchor="middle" font-size="10" fill="currentColor">校验后执行 query_logs</text>
      <path d="M43 143 H297" stroke="#94a3b8" marker-end="url(#e17)"></path>

      <text x="170" y="173" text-anchor="middle" font-size="10" fill="currentColor">返回错误日志</text>
      <path d="M297 181 H43" stroke="#94a3b8" marker-end="url(#e17)"></path>

      <text x="106.5" y="211" text-anchor="middle" font-size="10" fill="currentColor">历史 + 工具结果</text>
      <path d="M43 219 H170" stroke="#94a3b8" marker-end="url(#e17)"></path>

      <text x="106.5" y="249" text-anchor="middle" font-size="10" fill="currentColor">查询数据库指标</text>
      <path d="M170 257 H43" stroke="#94a3b8" marker-end="url(#e17)"></path>

      <text x="170" y="287" text-anchor="middle" font-size="10" fill="currentColor">执行 query_database</text>
      <path d="M43 295 H297" stroke="#94a3b8" marker-end="url(#e17)"></path>

      <text x="170" y="325" text-anchor="middle" font-size="10" fill="currentColor">返回数据库指标</text>
      <path d="M297 333 H43" stroke="#94a3b8" marker-end="url(#e17)"></path>

    <text x="170" y="365" text-anchor="middle" font-size="11" fill="currentColor">继续循环或结束任务</text>
  </svg>
```

为什么 Runtime 要将工具执行结果再次发送给模型？

因为模型本身通常不能直接访问你的程序内存。它只能根据当前调用所提供的上下文，以及服务端可能提供的会话状态，进行下一次推理。

即使 Agent 执行了十轮，模型也不是一直在后台自主思考。通常是 Runtime 组织多次模型推理和工具执行，形成连续的任务过程。

这就是控制循环的本质。

## 七、编程实践：从零实现 Agent Runtime

本次使用 Python 3.11+ 标准库，不使用 LangChain、LangGraph 等框架，也不需要 API Key。

我们先把控制循环实现清楚，后续再将 Mock 模型替换成真实模型。

### 7.1 创建项目

```bash
mkdir day17-agent-loop
cd day17-agent-loop

python3 -m venv .venv
source .venv/bin/activate

touch agent.py
touch test_agent.py
```

项目结构：

```text
day17-agent-loop/
├── agent.py
└── test_agent.py
```

### 7.2 定义任务状态

在 `agent.py` 中写入：

```python
from dataclasses import dataclass, field
from typing import Any
from copy import deepcopy

@dataclass
class AgentState:
    goal: str
    observations: dict = field(default_factory=dict)
    trace: list = field(default_factory=list)
    rounds: int = 0
    tool_calls: int = 0
    status: str = "running"
    report: str = ""
```

使用 `dataclass` 的好处，是能够明确描述 Agent 在运行过程中需要维护的数据。

其中：

- `goal`：当前任务目标。
- `observations`：工具返回的调查证据。
- `trace`：执行过程记录。
- `rounds`：模型决策次数。
- `tool_calls`：工具调用尝试次数。
- `status`：当前任务状态。
- `report`：最终调查报告。

需要注意，模型调用次数与工具调用次数并不是同一个概念。一次模型决策可能选择结束任务，也可能在更复杂的实现中请求多个工具。

### 7.3 定义模拟工具

继续在 `agent.py` 中添加：

```python
def query_logs():
    return {
        "error": "Database connection timeout"
    }

def query_database():
    return {
        "active_connections": 100,
        "max_connections": 100,
        "waiting_requests": 35
    }

def query_deployments():
    return {
        "latest_deployment": "10 minutes before incident"
    }

TOOLS = {
    "query_logs": query_logs,
    "query_database": query_database,
    "query_deployments": query_deployments
}
```

这些工具只返回预设数据，不连接真实生产系统。

工具注册表中也没有任何重启、删除、修改或发布功能，从能力层面限制了 Agent 的操作范围。

### 7.4 定义模型决策接口

```python
@dataclass(frozen=True)
class Action:
    kind: str
    tool: str = ""
    report: str = ""
```

这个类描述模型允许提出的行动。

本课只支持两种行动类型：

| Action.kind | 含义 |
|---|---|
| `call_tool` | 请求调用工具 |
| `finish` | 建议结束任务 |

接下来实现一个 Mock 决策模块。

```python
def mock_policy(state: AgentState) -> Action:
    observations = state.observations

    if "query_logs" not in observations:
        return Action(
            kind="call_tool",
            tool="query_logs"
        )

    logs = observations["query_logs"]

    if "Database" in logs["error"]:
        if "query_database" not in observations:
            return Action(
                kind="call_tool",
                tool="query_database"
            )

    if "query_deployments" not in observations:
        return Action(
            kind="call_tool",
            tool="query_deployments"
        )

    return Action(
        kind="finish",
        report=(
            "已收集错误日志及近期发布证据。"
            "若存在数据库连接异常，"
            "建议人工检查连接池和慢查询。"
            "当前证据尚不足以确认根本原因。"
        )
    )
```

这里的 `mock_policy` 不是一个真正的大模型，而是一个确定性策略，用于模拟模型的输入输出契约。

这样做的价值是：我们可以在没有网络、没有 API Key、没有模型成本的情况下，测试 Runtime 本身是否正确。

### 7.5 实现核心控制循环

下面是本节课最重要的代码。

```python
def run_agent(
    goal: str,
    policy=mock_policy,
    max_rounds: int = 8,
    max_tool_calls: int = 3
) -> AgentState:

    if max_rounds < 1 or max_tool_calls < 0:
        raise ValueError("Invalid budget")

    state = AgentState(goal=goal)

    for _ in range(max_rounds):

        # 1. Observe + Decide
        state.rounds += 1

        try:
            action = policy(deepcopy(state))
        except Exception:
            state.status = "decision_error"
            return state

        if not isinstance(action, Action):
            state.status = "invalid_action"
            return state

        state.trace.append({
            "round": state.rounds,
            "action": action.kind,
            "tool": action.tool
        })

        # 2. Stop：模型建议结束
        if action.kind == "finish":
            state.report = action.report
            state.status = "completed"
            return state

        # 3. 校验行动类型
        if action.kind != "call_tool":
            state.status = "invalid_action"
            return state

        # 4. 权限检查
        if action.tool not in TOOLS:
            state.status = "blocked"
            return state

        # 5. 预算检查
        if state.tool_calls >= max_tool_calls:
            state.status = "budget_exhausted"
            return state

        # 6. Act：执行工具
        state.tool_calls += 1

        try:
            result = TOOLS[action.tool]()
        except Exception:
            state.status = "tool_error"
            return state

        # 7. Update：保存观察结果
        state.observations[action.tool] = result

    # 8. Stop：强制轮数限制
    state.status = "round_limit"
    return state
```

### 7.6 逐段理解这段代码

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span style="font-weight:600;">01</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>读取状态并请求决策</strong></p><span style="color:var(--d-t2);font-size:.86em;">将当前状态的副本交给 policy，避免决策模块直接修改原始状态。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span style="font-weight:600;">02</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>检查是否结束</strong></p><span style="color:var(--d-t2);font-size:.86em;">允许模型提出结束任务的建议。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span style="font-weight:600;">03</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>验证行动与权限</strong></p><span style="color:var(--d-t2);font-size:.86em;">拒绝非法行动类型及未注册工具。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span style="font-weight:600;">04</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>检查剩余预算</strong></p><span style="color:var(--d-t2);font-size:.86em;">即使模型要求继续执行，也不能突破工具调用上限。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span style="font-weight:600;">05</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>执行工具</strong></p><span style="color:var(--d-t2);font-size:.86em;">由 Runtime 调用注册函数，并捕获执行异常。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span style="font-weight:600;">06</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>更新状态</strong></p><span style="color:var(--d-t2);font-size:.86em;">将工具结果保存为下一轮决策的输入。</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:38px;height:38px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span style="font-weight:600;">07</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>进入下一轮或终止</strong></p><span style="color:var(--d-t2);font-size:.86em;">达到最大决策轮数后强制结束。</span></div></div></div>
```

这里有一个值得注意的设计：即使工具预算已经耗尽，我们仍然允许模型在剩余决策轮数内提出 `finish` 行动，但不允许再调用工具。

否则，Agent 刚好用完最后一次工具预算时，可能连最终报告都无法生成。

同时，`max_rounds` 仍然限制模型决策次数，避免模型不断产生新的请求。

### 7.7 运行 Agent

在 `agent.py` 末尾添加：

```python
if __name__ == "__main__":
    import json
    from dataclasses import asdict

    result = run_agent(
        goal="调查订单服务HTTP 500错误"
    )

    print(
        json.dumps(
            asdict(result),
            ensure_ascii=False,
            indent=2
        )
    )
```

执行：

```bash
python agent.py
```

预期核心输出：

```json
{
  "rounds": 4,
  "tool_calls": 3,
  "status": "completed",
  "report": "已收集错误日志及近期发布证据。若存在数据库连接异常，建议人工检查连接池和慢查询。当前证据尚不足以确认根本原因。"
}
```

为什么执行了4轮，却只调用了3次工具？

因为最后一轮模型决策选择了 `finish`，没有执行工具。

这在后续进行模型网关计费、任务成本统计和 Trace 分析时非常重要。

## 八、编写自动化测试

将下面的代码写入 `test_agent.py`。

```python
import unittest
from unittest.mock import patch

from agent import Action, TOOLS, run_agent

class AgentLoopTests(unittest.TestCase):

    def test_normal_completion(self):
        result = run_agent("调查故障")

        self.assertEqual(
            result.status, "completed"
        )
        self.assertEqual(result.tool_calls, 3)
        self.assertEqual(result.rounds, 4)

    def test_tool_budget(self):
        result = run_agent(
            "调查故障",
            max_tool_calls=1
        )

        self.assertEqual(
            result.status, "budget_exhausted"
        )
        self.assertEqual(result.tool_calls, 1)

    def test_round_limit(self):
        result = run_agent(
            "调查故障",
            max_rounds=1
        )

        self.assertEqual(
            result.status, "round_limit"
        )

    def test_permission_denied(self):
        result = run_agent(
            "调查故障",
            policy=lambda state: Action(
                kind="call_tool",
                tool="restart_server"
            )
        )

        self.assertEqual(result.status, "blocked")
        self.assertEqual(result.tool_calls, 0)

    def test_invalid_action(self):
        result = run_agent(
            "调查故障",
            policy=lambda state: Action(
                kind="unknown"
            )
        )

        self.assertEqual(
            result.status, "invalid_action"
        )

    def test_tool_failure(self):
        def failing_tool():
            raise RuntimeError("Service unavailable")

        with patch.dict(
            TOOLS,
            {"query_logs": failing_tool}
        ):
            result = run_agent("调查故障")

        self.assertEqual(
            result.status, "tool_error"
        )
        self.assertEqual(result.tool_calls, 1)

    def test_feedback_changes_path(self):
        with patch.dict(
            TOOLS,
            {
                "query_logs": lambda: {
                    "error": "Invalid request"
                }
            }
        ):
            result = run_agent("调查故障")

        self.assertNotIn(
            "query_database",
            result.observations
        )
        self.assertEqual(result.tool_calls, 2)

    def test_finish_with_zero_tool_budget(self):
        result = run_agent(
            "生成报告",
            max_tool_calls=0,
            policy=lambda state: Action(
                kind="finish",
                report="无需工具"
            )
        )

        self.assertEqual(
            result.status, "completed"
        )
        self.assertEqual(result.tool_calls, 0)

if __name__ == "__main__":
    unittest.main()
```

运行测试：

```bash
python -m unittest -v
```

预期八项测试全部通过。

| 测试项 | 验证目标 |
|---|---|
| 正常完成 | 完整控制循环 |
| 工具预算 | 防止超额调用 |
| 轮数限制 | 防止无限循环 |
| 权限拒绝 | 阻止未注册工具 |
| 非法行动 | 防止异常指令 |
| 工具失败 | 正确处理执行错误 |
| 反馈改变路径 | 验证动态决策接口 |
| 零预算结束 | 允许无工具报告 |

本次没有实际执行这八项测试，因此上述结果属于预期验收结果，不是实测报告。

## 九、如何接入真实大模型？

当前架构已经将决策模块与 Runtime 分离。

```svg
<svg viewBox="0 0 340 215" width="100%">
    <rect x="8" y="5" width="150" height="54" rx="7" fill="#64748b" fill-opacity=".13" stroke="#64748b"></rect>
    <text x="83" y="26" text-anchor="middle" font-size="13" fill="currentColor">Mock Policy</text>
    <text x="83" y="44" text-anchor="middle" font-size="11" fill="currentColor">本地测试</text>
    <rect x="182" y="5" width="150" height="54" rx="7" fill="#7c3aed" fill-opacity=".13" stroke="#7c3aed"></rect>
    <text x="257" y="26" text-anchor="middle" font-size="13" fill="currentColor">LLM Policy</text>
    <text x="257" y="44" text-anchor="middle" font-size="11" fill="currentColor">真实模型 API</text>
    <path d="M83 59 V77 H257 V59 M170 77 V90" stroke="#94a3b8" fill="none"></path>
    <rect x="70" y="90" width="200" height="34" rx="6" fill="#64748b"></rect>
    <text x="170" y="111" text-anchor="middle" fill="white" font-size="12">统一 Action 接口</text>
    <path d="M170 124 V139" stroke="#94a3b8"></path>
    <rect x="30" y="139" width="280" height="65" rx="8" fill="#2563eb"></rect>
    <text x="170" y="162" text-anchor="middle" fill="white" font-size="14" font-weight="bold">Agent Runtime</text>
    <text x="170" y="183" text-anchor="middle" fill="white" font-size="11">循环 · 状态 · 权限 · 预算 · 工具</text>
  </svg>
```

决策模块可以替换，核心执行层保持稳定。

未来，我们只需要实现类似下面的适配器：

```python
def llm_policy(state: AgentState) -> Action:
    # 1. 构造模型上下文
    # 2. 提供可用工具描述
    # 3. 调用模型 API
    # 4. 解析并验证模型输出
    # 5. 转换为 Action 对象
    raise NotImplementedError
```

然后通过依赖注入使用真实模型：

```python
result = run_agent(
    goal="调查订单服务异常",
    policy=llm_policy
)
```

上述适配器是接口设计示例，并非已经实现的模型 API 调用代码。

真实模型接入需要 API Key、模型配置、供应商 SDK 或 HTTP 客户端，以及严格的结构化输出解析。后续课程会逐步完成这些部分。

## 十、Agent Loop 与 ReAct 是什么关系？

学习 Agent 时，你经常会看到 ReAct 这个概念。

ReAct 来自论文《ReAct: Synergizing Reasoning and Acting in Language Models》，其核心思想是让语言模型的推理与外部行动相互结合。

```svg
<svg viewBox="0 0 340 180" width="100%">

      <rect x="5" y="25" width="90" height="65" rx="8" fill="#7c3aed" fill-opacity=".12" stroke="#7c3aed"></rect>
      <text x="50" y="50" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Reason</text>
      <text x="50" y="70" text-anchor="middle" font-size="11" fill="currentColor">分析与决策</text>

      <rect x="125" y="25" width="90" height="65" rx="8" fill="#0d9488" fill-opacity=".12" stroke="#0d9488"></rect>
      <text x="170" y="50" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Act</text>
      <text x="170" y="70" text-anchor="middle" font-size="11" fill="currentColor">执行行动</text>

      <rect x="245" y="25" width="90" height="65" rx="8" fill="#2563eb" fill-opacity=".12" stroke="#2563eb"></rect>
      <text x="290" y="50" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Observe</text>
      <text x="290" y="70" text-anchor="middle" font-size="11" fill="currentColor">获取反馈</text>

    <path d="M95 57 H125 M215 57 H245 M290 90 V120 H50 V90" stroke="#94a3b8" stroke-width="1.5" fill="none"></path>
    <path d="M46 97 L50 90 L54 97" stroke="#94a3b8" fill="none"></path>
    <text x="170" y="143" text-anchor="middle" font-size="12" fill="currentColor">利用行动反馈改善后续决策</text>
  </svg>
```

但是，Agent Loop 与 ReAct 并不完全等价。

| 概念 | 主要关注点 |
|---|---|
| ReAct | 如何结合模型推理、行动与反馈 |
| Agent Loop | 如何持续组织模型决策与工具执行 |
| Agent Runtime | 如何实现循环、状态、安全、预算等工程能力 |

Agent Loop 是更广泛的运行机制，可以支持不同的决策策略。

现代模型也不一定会公开内部推理过程。因此，企业 Agent 的日志设计应记录可观察的行动、工具参数、执行结果、错误和状态变化，而不是依赖获取模型隐藏的思维链。

## 十一、生产级 Agent Loop 还需要哪些能力？

今天的实现只是最小可运行教学版本，距离企业生产系统还有不少差距。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Agent Runtime 能力建设路线</div><div class="d-row" style=""><span class="d-icon" style="font-size:1.25em;color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>基础控制循环</strong></p><div class="d-caption">本课代码覆盖</div></div></div><div class="d-row" style=""><span class="d-icon" style="font-size:1.25em;color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>工具白名单与调用预算</strong></p><div class="d-caption">本课代码覆盖</div></div></div><div class="d-row" style=""><span class="d-icon" style="font-size:1.25em;color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>基础状态与 Trace</strong></p><div class="d-caption">本课代码覆盖</div></div></div><div class="d-row" style=""><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">◌</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>完整状态机</strong></p><div class="d-caption">第18课</div></div></div><div class="d-row" style=""><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">◌</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>工具参数 Schema 校验</strong></p><div class="d-caption">第19课</div></div></div><div class="d-row" style=""><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">◌</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>失败重试与终止策略</strong></p><div class="d-caption">第20课</div></div></div><div class="d-row" style=""><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">◌</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>状态持久化与任务恢复</strong></p><div class="d-caption">后续课程</div></div></div><div class="d-row" style=""><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">◌</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>身份认证与租户隔离</strong></p><div class="d-caption">第8周</div></div></div><div class="d-row" style=""><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">◌</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>安全沙箱与攻击防御</strong></p><div class="d-caption">第9周</div></div></div><div class="d-row" style=""><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">◌</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>评测与生产部署</strong></p><div class="d-caption">第10—12周</div></div></div><div class="d-caption">覆盖表示本课示例涉及该能力，不代表已通过生产级验收。</div></div>
```

当前版本尤其缺少真实工具超时、任务取消、细粒度权限、持久化、模型 Token 预算、结果 Schema 校验以及人工审批机制。

这些能力不能仅通过 Prompt 实现，需要在 Runtime 和业务服务中建立明确的控制逻辑。

## 十二、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第17课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/4 必做</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **运行 Agent Loop 示例（必做）**
      <div class="d-caption">正常场景输出 completed、4轮决策、3次工具调用。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **运行全部单元测试（必做）**
      <div class="d-caption">八项测试全部通过，保存实际测试结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **实现重复工具调用检测（必做）**
      <div class="d-caption">同一个工具连续重复调用达到设定阈值后，Runtime 主动停止。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **画出完整控制循环流程图（必做）**
      <div class="d-caption">包含模型决策、权限检查、预算检查、工具执行、状态更新和终止分支。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **增加任务执行耗时统计（选做）**
      <div class="d-caption">记录任务总耗时与每次工具调用耗时。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **增加 JSON Trace 文件（选做）**
      <div class="d-caption">每轮行动记录能够导出为 JSON，并支持事后查看。</div>
    </span></label><div class="d-caption">尚未收到本课作业，不计入实际学习完成进度。</div></div>
```

第三项作业尤其值得认真思考。

假设模型连续五次请求同一个工具，但每次工具返回的结果都相同，Runtime 应该如何判断 Agent 是否陷入无效循环？

在生产环境中，不能简单地禁止所有重复调用，因为某些工具可能需要定期查询最新状态。你需要考虑工具名称、调用参数、结果变化以及业务场景。

## 十三、本课知识总结

```svg
<svg viewBox="0 0 340 315" width="100%">
    <rect x="90" y="5" width="160" height="43" rx="8" fill="#7c3aed"></rect>
    <text x="170" y="23" text-anchor="middle" font-size="14" font-weight="bold" fill="white">Agent Loop</text>
    <text x="170" y="39" text-anchor="middle" font-size="11" fill="white">智能体运行核心</text>
    <path d="M170 48 V65 H82 V78 M170 65 H258 V78" stroke="#94a3b8" fill="none"></path>
    <rect x="8" y="78" width="148" height="32" rx="6" fill="#2563eb"></rect>
    <text x="82" y="98" text-anchor="middle" fill="white" font-size="12">动态任务执行</text>
    <rect x="184" y="78" width="148" height="32" rx="6" fill="#0d9488"></rect>
    <text x="258" y="98" text-anchor="middle" fill="white" font-size="12">确定性工程控制</text>

      <rect x="8" y="122" width="148" height="27" rx="5" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="82" y="140" text-anchor="middle" font-size="11" fill="currentColor">观察 Observe</text>

      <rect x="8" y="156" width="148" height="27" rx="5" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="82" y="174" text-anchor="middle" font-size="11" fill="currentColor">决策 Decide</text>

      <rect x="8" y="190" width="148" height="27" rx="5" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="82" y="208" text-anchor="middle" font-size="11" fill="currentColor">行动 Act</text>

      <rect x="8" y="224" width="148" height="27" rx="5" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="82" y="242" text-anchor="middle" font-size="11" fill="currentColor">更新 Update</text>

      <rect x="8" y="258" width="148" height="27" rx="5" fill="#2563eb" fill-opacity=".1"></rect>
      <text x="82" y="276" text-anchor="middle" font-size="11" fill="currentColor">结束 Stop</text>

      <rect x="184" y="122" width="148" height="27" rx="5" fill="#0d9488" fill-opacity=".1"></rect>
      <text x="258" y="140" text-anchor="middle" font-size="11" fill="currentColor">状态管理</text>

      <rect x="184" y="156" width="148" height="27" rx="5" fill="#0d9488" fill-opacity=".1"></rect>
      <text x="258" y="174" text-anchor="middle" font-size="11" fill="currentColor">工具权限</text>

      <rect x="184" y="190" width="148" height="27" rx="5" fill="#0d9488" fill-opacity=".1"></rect>
      <text x="258" y="208" text-anchor="middle" font-size="11" fill="currentColor">调用预算</text>

      <rect x="184" y="224" width="148" height="27" rx="5" fill="#0d9488" fill-opacity=".1"></rect>
      <text x="258" y="242" text-anchor="middle" font-size="11" fill="currentColor">异常处理</text>

      <rect x="184" y="258" width="148" height="27" rx="5" fill="#0d9488" fill-opacity=".1"></rect>
      <text x="258" y="276" text-anchor="middle" font-size="11" fill="currentColor">执行追踪</text>

    <rect x="8" y="292" width="324" height="21" rx="5" fill="#d97706" fill-opacity=".14"></rect>
    <text x="170" y="306" text-anchor="middle" font-size="11" fill="currentColor">模型提出行动，Runtime 控制执行</text>
  </svg>
```

今天需要建立的核心认知是：

**Agent 的自主性来自模型参与动态决策，而 Agent 的可靠性来自 Runtime 对执行过程的约束。**

企业级 Agent 开发既需要理解大模型，也需要扎实的软件工程能力。

## 十四、参考资料

| 资料 | 学习内容 |
|---|---|
| [ReAct 原始论文](https://arxiv.org/abs/2210.03629) | 推理与行动反馈机制 |
| [Anthropic：Building Effective Agents](https://www.anthropic.com/research/building-effective-agents) | Agent 架构与环境反馈 |
| [OpenAI：A Practical Guide to Building Agents](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-agents/) | Agent 控制循环与安全机制 |
| [Python 3.11 dataclasses](https://docs.python.org/3.11/library/dataclasses.html) | 结构化状态对象 |
| [Python 3.11 unittest](https://docs.python.org/3.11/library/unittest.html) | 自动化测试 |

本课采用相对稳定的架构原理和 Python 标准库，未使用第三方模型 SDK。上述参考资料本次未进行实时网页核验。

## 十六、课后自测

```widget
<div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第17课知识测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5</div></div>
```

提交并查看答案解析

---
