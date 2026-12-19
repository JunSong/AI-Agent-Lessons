---
lesson: 42
week: 6
day: 7
title: "周实战：构建一个支持多轮交互的企业任务助手"
duration: "75分钟"
license: CC-BY-NC-SA-4.0
---
# 第 42 课：周实战：构建一个支持多轮交互的企业任务助手
```widget
<div class="d-row" style=""><span style="color:var(--d-t2);font-size:.86em;">课程推送进度</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>42 / 84</strong></p></div>
```

课程已推进至50%，实际学习完成度以作业和项目验收为准。

今天是整个课程的一个重要分水岭。前六周，我们分别学习了大模型、工具调用、Agent 控制循环、RAG、记忆、任务规划以及人工审批。

今天，我们将第六周的知识串联起来，实现一个具备持续工作能力的企业任务助手，并理解这些模块为什么需要独立存在、如何协同运行。

## 一、学习目标

- 掌握多轮任务助手的完整架构，理解对话历史、记忆、任务状态和执行计划之间的关系。
- 使用 Python 和 SQLite 实现支持信息补充、任务持久化、人工审批、跨进程恢复的最小任务助手。
- 建立企业 Agent 的工程验收意识，理解模型能力与系统可靠性的区别。

| 学习环节 | 时间 |
|---|---|
| 知识串联与需求分析 | 10分钟 |
| 技术架构与底层原理 | 20分钟 |
| 编程实践 | 30分钟 |
| 测试与项目验收 | 10分钟 |
| 自测与复盘 | 5分钟 |

---

## 二、第六周知识回顾

过去六节课学习的知识，并不是六个彼此独立的功能，而是共同解决了 Agent 如何持续完成复杂任务的问题。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">💬</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Day36 · 短期记忆</strong></p><div class="d-caption">记住当前对话正在讨论什么</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🗄️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Day37 · 持久化记忆</strong></p><div class="d-caption">跨会话保留需要长期使用的信息</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">◆</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Day38 · 上下文压缩</strong></p><div class="d-caption">控制模型输入规模，保留关键事实</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">📚</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Day39 · 会话状态</strong></p><div class="d-caption">知道任务执行到了哪个阶段</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🔀</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Day40 · 任务规划</strong></p><div class="d-caption">将复杂目标拆解成可执行步骤</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🛡️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Day41 · Human-in-the-loop</strong></p><div class="d-caption">在关键节点引入人工判断与授权</div></div></div><hr class="d-divider"/><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Day42 · 多轮任务助手</strong></p><div class="d-caption">将上述能力整合到同一个 Agent Runtime</div></div></div>
```

## 三、项目立项：企业 IT 工单助手

### 3.1 为什么选择这个场景？

企业 IT 工单是一个非常适合学习 Agent 的场景，因为它同时包含自然语言理解、信息补充、知识查询、任务规划、业务系统操作和人工审批。

假设员工向助手提出：

> 我的电脑连不上公司 VPN，帮我处理一下。

传统问答机器人可能直接返回一份 VPN 故障排查教程。

但任务型 Agent 应该进一步理解用户的问题，收集必要信息，查询相关知识库，生成解决方案，并在必要时创建工单。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-code-bg);width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span class="d-icon">👤</span></div><div class="d-box d-col" style="background:var(--d-panel2);border-radius:8px;flex:1 1 0%;padding:calc(var(--d-unit) * 3);"><p class="d-p">我的电脑连不上公司 VPN。</p></div></div><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:#2563eb15;width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span class="d-icon">🤖</span></div><div class="d-box d-border d-col" style="border-radius:8px;flex:1 1 0%;padding:calc(var(--d-unit) * 3);"><p class="d-p">请问你使用的是 Windows 还是 macOS？VPN 客户端有什么错误提示？</p></div></div><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-code-bg);width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span class="d-icon">👤</span></div><div class="d-box d-col" style="background:var(--d-panel2);border-radius:8px;flex:1 1 0%;padding:calc(var(--d-unit) * 3);"><p class="d-p">macOS，提示认证失败。</p></div></div><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:#2563eb15;width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span class="d-icon">🤖</span></div><div class="d-box d-border d-col" style="border-radius:8px;flex:1 1 0%;padding:calc(var(--d-unit) * 3);"><p class="d-p">根据内部知识库，建议先检查账号状态和 MFA 验证。如果问题仍未解决，可以为你创建 IT 工单。</p></div></div><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:var(--d-code-bg);width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span class="d-icon">👤</span></div><div class="d-box d-col" style="background:var(--d-panel2);border-radius:8px;flex:1 1 0%;padding:calc(var(--d-unit) * 3);"><p class="d-p">还是不行，帮我提交工单。</p></div></div><div class="d-row" style="align-items:start;"><div class="d-box d-dot d-center" style="background:#2563eb15;width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;text-align:center;"><span class="d-icon">🤖</span></div><div class="d-box d-border d-col" style="border-radius:8px;flex:1 1 0%;padding:calc(var(--d-unit) * 3);"><p class="d-p">已生成工单草稿，请确认以下信息。</p><hr class="d-divider"/><p class="d-p"><strong>VPN 认证失败</strong></p><span style="font-size:.86em;">设备：macOS</span><span style="font-size:.86em;">错误：认证失败</span><span style="font-size:.86em;">状态：等待提交确认</span></div></div></div>
```

以上是目标交互效果。实际系统必须能够保存任务状态，而不是仅仅生成一段看起来合理的对话。

### 3.2 功能范围

| 功能 | 本期实现 |
|---|---|
| 多轮对话 | 支持 |
| 缺失信息识别 | 支持 |
| 用户偏好持久化 | 支持 |
| 对话上下文压缩 | 简化实现 |
| 知识库查询 | 本地规则模拟 |
| 任务规划 | 确定性流程 |
| 人工确认 | 支持 |
| 工单创建 | SQLite 模拟 |
| 跨进程恢复 | 支持 |
| 重复提交防护 | 支持 |
| 真实企业账号认证 | 暂不实现 |
| 真实工单系统集成 | 暂不实现 |

本项目采用 Mock 模型和模拟业务工具，避免 API 密钥、模型费用及真实业务副作用影响对核心原理的学习。

---

## 四、首先理解四种容易混淆的数据

这是设计多轮 Agent 时非常重要的一部分。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">💬</span>
        <strong>Conversation History</strong>
        <div class="d-caption">对话历史</div>
        <span style="font-size:.86em;">用户说过什么，助手回答过什么。</span>
        <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">用户：我的 VPN 连不上。</span></div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">🧠</span>
        <strong>Memory</strong>
        <div class="d-caption">记忆</div>
        <span style="font-size:.86em;">经过选择、可供未来任务使用的信息。</span>
        <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">用户偏好：中文回复。</span></div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">🗄️</span>
        <strong>Task State</strong>
        <div class="d-caption">任务状态</div>
        <span style="font-size:.86em;">当前任务处于哪个阶段、已获得哪些信息。</span>
        <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">WAITING_APPROVAL</span></div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">📋</span>
        <strong>Execution Plan</strong>
        <div class="d-caption">执行计划</div>
        <span style="font-size:.86em;">为了完成目标，需要执行哪些步骤。</span>
        <div class="d-box" style="background:var(--d-panel2);border-radius:4px;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">查询知识库 → 确认 → 创建工单</span></div>
      </div>
    </div></div></div>
```

### 4.1 对话历史不等于任务状态

假设我们仅保存了以下对话：

```text
用户：帮我创建工单。
助手：请确认是否提交。
用户：确认。
```

系统重启后，如果只将这三条消息交给大模型，模型可能无法准确判断工单是否已经创建。

因为对话历史记录的是语言交互，而任务状态记录的是系统事实。

真正的任务状态应该类似：

```json
{
  "task_id": "task-001",
  "status": "SUCCEEDED",
  "ticket_id": "IT-10086"
}
```

这个状态应该由业务执行结果更新，而不是由模型根据对话内容猜测。

### 4.2 记忆不等于数据库里的所有数据

数据库可以保存大量信息，但并不是所有信息都应该进入模型上下文。

例如，用户的语言偏好可以作为长期记忆使用；用户某一次 VPN 故障的错误提示，通常只需要作为该任务的上下文。

企业 Agent 必须根据用途、权限、时效性和隐私要求决定哪些数据可以被检索和使用。

### 4.3 计划不等于执行结果

模型可以生成：

```json
{
  "steps": [
    "collect_information",
    "search_knowledge",
    "request_approval",
    "create_ticket"
  ]
}
```

但生成计划不代表这些步骤已经执行。

Agent Runtime 必须独立记录每一步的实际执行状态。

**模型生成的是建议，运行时维护的是事实。**

---

## 五、系统技术架构

```svg
<svg viewBox="0 0 350 510" width="100%">
    <rect x="100" y="8" width="150" height="38" rx="7" fill="#64748b15" stroke="#64748b"></rect>
    <text x="175" y="32" font-size="13" text-anchor="middle" fill="currentColor">用户 / CLI / Web</text>
    <rect x="85" y="68" width="180" height="44" rx="7" fill="#2563eb15" stroke="#2563eb"></rect>
    <text x="175" y="86" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Agent Runtime</text>
    <text x="175" y="101" font-size="10" text-anchor="middle" fill="currentColor">统一控制循环</text>
    <rect x="8" y="140" width="158" height="112" rx="7" stroke="#8b5cf6" fill="#8b5cf608"></rect>
    <rect x="184" y="140" width="158" height="112" rx="7" stroke="#0891b2" fill="#0891b208"></rect>
    <g fill="currentColor" text-anchor="middle">
      <text x="87" y="160" font-size="12" font-weight="bold">认知与规划层</text>
      <text x="263" y="160" font-size="12" font-weight="bold">状态与记忆层</text>

        <rect x="18" y="170" width="138" height="20" rx="4" stroke="#8b5cf650" fill="#8b5cf610"></rect>
        <text x="87" y="184" font-size="10">Context Builder</text>

        <rect x="18" y="194" width="138" height="20" rx="4" stroke="#8b5cf650" fill="#8b5cf610"></rect>
        <text x="87" y="208" font-size="10">Model Adapter</text>

        <rect x="18" y="218" width="138" height="20" rx="4" stroke="#8b5cf650" fill="#8b5cf610"></rect>
        <text x="87" y="232" font-size="10">Task Planner</text>

        <rect x="194" y="170" width="138" height="20" rx="4" stroke="#0891b250" fill="#0891b210"></rect>
        <text x="263" y="184" font-size="10">Conversation Store</text>

        <rect x="194" y="194" width="138" height="20" rx="4" stroke="#0891b250" fill="#0891b210"></rect>
        <text x="263" y="208" font-size="10">Memory Store</text>

        <rect x="194" y="218" width="138" height="20" rx="4" stroke="#0891b250" fill="#0891b210"></rect>
        <text x="263" y="232" font-size="10">Task State Store</text>

    </g>
    <rect x="85" y="280" width="180" height="42" rx="7" stroke="#d97706" fill="#d9770615"></rect>
    <text x="175" y="298" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Policy &amp; Approval</text>
    <text x="175" y="313" font-size="10" text-anchor="middle" fill="currentColor">权限、风险、人工确认</text>
    <rect x="85" y="348" width="180" height="40" rx="7" stroke="#16a34a" fill="#16a34a15"></rect>
    <text x="175" y="372" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Tool Executor</text>

      <rect x="8" y="414" width="104" height="36" rx="5" stroke="#16a34a" fill="#16a34a08"></rect>
      <text x="60" y="436" font-size="11" text-anchor="middle" fill="currentColor">知识库</text>

      <rect x="123" y="414" width="104" height="36" rx="5" stroke="#16a34a" fill="#16a34a08"></rect>
      <text x="175" y="436" font-size="11" text-anchor="middle" fill="currentColor">工单系统</text>

      <rect x="238" y="414" width="104" height="36" rx="5" stroke="#16a34a" fill="#16a34a08"></rect>
      <text x="290" y="436" font-size="11" text-anchor="middle" fill="currentColor">业务 API</text>

    <rect x="8" y="475" width="334" height="27" rx="5" fill="#64748b15" stroke="#64748b"></rect>
    <text x="175" y="492" font-size="11" text-anchor="middle" fill="currentColor">Observability · 日志 / Trace / Audit</text>
    <g stroke="#94a3b8" fill="none" stroke-width="1.4">
      <path d="M175 46 V68 M175 112 V126 H87 V140 M175 126 H263 V140"></path>
      <path d="M87 252 V266 H175 V280 M263 252 V266 H175"></path>
      <path d="M175 322 V348 M175 388 V400 H60 V414 M175 400 V414 M175 400 H290 V414"></path>
    </g>
  </svg>
```

### 5.1 模块职责划分

| 模块 | 核心职责 |
|---|---|
| Agent Runtime | 控制任务推进与状态转换 |
| Context Builder | 选择并组装模型需要的信息 |
| Model Adapter | 隔离不同模型供应商 |
| Task Planner | 生成或调整执行计划 |
| Conversation Store | 保存对话历史 |
| Memory Store | 保存可长期使用的信息 |
| Task State Store | 保存任务执行状态 |
| Policy Engine | 判断操作是否允许 |
| Approval Service | 管理人工确认 |
| Tool Executor | 执行经过校验的工具 |
| Observability | 记录运行与业务事件 |

实际开发时，不必一开始就把这些模块部署成独立微服务。完全可以先采用模块化单体架构。

模块边界与部署边界是两回事。

---

## 六、Agent 的完整运行机制

### 6.1 一轮交互究竟发生了什么？

用户发送一条消息之后，系统需要做的不只是调用大模型。

- 识别用户身份，定位当前会话和任务。

- 读取持久化任务状态及相关记忆。

- 保存本轮用户消息。

- 构建上下文，调用模型或规则解析器。

- 提取新的任务信息，判断缺失字段。

- 生成下一步行动，并执行权限与风险校验。

- 执行工具，或者进入等待人工确认状态。

- 持久化执行结果、状态和审计事件。

- 向用户返回真实的任务处理结果。

这个过程会随着用户每次发送消息而重复，直到任务完成或者被终止。

### 6.2 状态机设计

```svg
<svg viewBox="0 0 350 350" width="100%">

      <rect x="85" y="5" width="180" height="40" rx="6" fill="#2563eb12" stroke="#2563eb"></rect>
      <text x="175" y="21" font-size="10" font-weight="bold" text-anchor="middle" fill="currentColor">COLLECTING</text>
      <text x="175" y="36" font-size="10" text-anchor="middle" fill="currentColor">收集任务信息</text>

      <rect x="85" y="70" width="180" height="40" rx="6" fill="#8b5cf612" stroke="#8b5cf6"></rect>
      <text x="175" y="86" font-size="10" font-weight="bold" text-anchor="middle" fill="currentColor">DIAGNOSING</text>
      <text x="175" y="101" font-size="10" text-anchor="middle" fill="currentColor">查询知识与诊断</text>

      <rect x="75" y="135" width="200" height="40" rx="6" fill="#d9770612" stroke="#d97706"></rect>
      <text x="175" y="151" font-size="10" font-weight="bold" text-anchor="middle" fill="currentColor">WAITING_APPROVAL</text>
      <text x="175" y="166" font-size="10" text-anchor="middle" fill="currentColor">等待用户确认</text>

      <rect x="5" y="210" width="110" height="40" rx="6" fill="#64748b12" stroke="#64748b"></rect>
      <text x="60" y="226" font-size="10" font-weight="bold" text-anchor="middle" fill="currentColor">CANCELLED</text>
      <text x="60" y="241" font-size="10" text-anchor="middle" fill="currentColor">取消任务</text>

      <rect x="130" y="210" width="125" height="40" rx="6" fill="#2563eb12" stroke="#2563eb"></rect>
      <text x="192.5" y="226" font-size="10" font-weight="bold" text-anchor="middle" fill="currentColor">EXECUTING</text>
      <text x="192.5" y="241" font-size="10" text-anchor="middle" fill="currentColor">执行业务操作</text>

      <rect x="75" y="285" width="120" height="40" rx="6" fill="#16a34a12" stroke="#16a34a"></rect>
      <text x="135" y="301" font-size="10" font-weight="bold" text-anchor="middle" fill="currentColor">SUCCEEDED</text>
      <text x="135" y="316" font-size="10" text-anchor="middle" fill="currentColor">任务完成</text>

      <rect x="220" y="285" width="120" height="40" rx="6" fill="#dc262612" stroke="#dc2626"></rect>
      <text x="280" y="301" font-size="10" font-weight="bold" text-anchor="middle" fill="currentColor">FAILED</text>
      <text x="280" y="316" font-size="10" text-anchor="middle" fill="currentColor">执行失败</text>

    <g stroke="#94a3b8" stroke-width="1.5" fill="none">
      <path d="M175 45 V70 M175 110 V135 M175 175 V190 H60 V210 M175 190 H192 V210 M192 250 V268 H135 V285 M192 268 H280 V285"></path>
      <path d="M265 25 H320 V5 H265" stroke-dasharray="4 3"></path>
    </g>
    <text x="75" y="185" font-size="10" fill="currentColor">拒绝</text>
    <text x="205" y="200" font-size="10" fill="currentColor">批准</text>
  </svg>
```

在今天的简化实现中，诊断与模拟工单创建属于同步、短时间操作，因此不单独持久化 DIAGNOSING 和 EXECUTING 两个中间状态。

真实业务系统如果存在长时间执行、外部 API 调用或任务队列，就应该进一步实现这些状态以及异常恢复机制。

---

## 七、交互实验：体验多轮任务助手

下面的模拟器可以帮助你直观理解任务状态如何随着用户输入变化。

```widget
<div class="d-row" style=""><div class="d-title" style="font-size:1.14em">IT 工单 Agent 模拟器</div><div style="flex:1;min-width:4px"></div><span class="d-badge"></span></div>
```

当前任务
**VPN 连接故障**

---

**执行事件**

重新开始实验
此模拟器仅演示状态转换，不连接真实工单系统，也不提供持久化存储。

---

## 八、上下文工程：如何避免对话越长，Agent 越不稳定？

一个常见的错误设计，是每次调用模型时都传入所有历史消息。

随着任务持续进行，会话可能积累数百轮消息。这会增加 Token 消耗、推理延迟，也可能让关键事实被大量无关信息干扰。

更合理的方式是构建分层上下文。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border" style="background:#2563eb0D;border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>System Instructions</strong></p><div class="d-caption">系统行为规范与任务边界</div></div><div class="d-box d-border" style="background:#0891b20D;border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Task State</strong></p><div class="d-caption">当前任务的结构化事实</div></div><div class="d-box d-border" style="background:#8b5cf60D;border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Relevant Memory</strong></p><div class="d-caption">与当前任务相关的长期记忆</div></div><div class="d-box d-border" style="background:#64748b0D;border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Conversation Summary</strong></p><div class="d-caption">早期对话摘要</div></div><div class="d-box d-border" style="background:#16a34a0D;border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Recent Messages</strong></p><div class="d-caption">最近几轮原始对话</div></div><div class="d-box d-border" style="background:#d977060D;border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Current User Input</strong></p><div class="d-caption">当前用户的最新要求</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>LLM Context Window</strong></p><div class="d-caption">按需组装，而非无条件拼接所有数据</div></div></div>
```

需要特别注意的是，长期记忆和知识库内容不一定可信。它们不能因为被放入上下文，就自动获得系统指令的权限。

后续第九周，我们会专门学习 Prompt Injection 和工具权限隔离。

### 8.1 Token 成本实验

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">上下文压缩成本模拟器</div><div class="d-row" style=""><span class="d-label">历史对话轮数</span><div style="flex:1;min-width:4px"></div><p class="d-p">50轮</p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">50</span></div><input type="range" class="d-slider-input" min="10" max="200" step="5" value="50" style="--fill:21.05%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">每轮平均 Token</span><div style="flex:1;min-width:4px"></div><p class="d-p">400</p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">400</span></div><input type="range" class="d-slider-input" min="100" max="1000" step="50" value="400" style="--fill:33.33%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">保留最近原始对话</span><div style="flex:1;min-width:4px"></div><p class="d-p">6轮</p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">6</span></div><input type="range" class="d-slider-input" min="2" max="20" step="1" value="6" style="--fill:22.22%" data-sid="c3" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;">完整历史输入</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>20,800</strong></p></div><div class="d-box d-bar" style="background:#94a3b8;height:24px;border-radius:4px;"></div><div class="d-row" style=""><span style="font-size:.86em;">摘要 + 最近消息</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3,800</strong></p></div><div class="d-box d-bar" style="background:var(--d-track);height:24px;border-radius:4px;"><div class="d-box d-bar" style="background:#16a34a;width:18.269230769230766%;height:24px;border-radius:4px;"></div></div></div><div class="d-caption">预计单次输入 Token 节省比例</div><div class="d-title" style="font-size:1.55em">81.7%</div><div class="d-caption">假设固定上下文为800 Token、历史摘要为600 Token。该计算不包含生成摘要本身的成本，也不是实际模型分词测量结果。</div></div>
```

上下文压缩的目标不是一味减少 Token，而是在有限预算内保留足够的信息，使模型能够正确完成任务。

---

## 九、编程实践：从零实现任务助手

### 9.1 技术选型

| 项目 | 方案 |
|---|---|
| Python | 3.11+ |
| 数据库 | SQLite |
| 模型 | Mock Model Adapter |
| 接口 | CLI |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 知识库 | 本地静态知识 |
| 业务工具 | 模拟工单创建 |

项目目录：

```text
day42/
├── agent.py
├── cli.py
├── test_agent.py
└── assistant.db    # 运行时生成
```

### 9.2 数据模型

```svg
<svg viewBox="0 0 350 330" width="100%">

      <rect x="5" y="5" width="165" height="142" rx="6" stroke="#2563eb" fill="#2563eb08"></rect>
      <rect x="5" y="5" width="165" height="28" rx="6" fill="#2563eb20"></rect>
      <text x="87.5" y="23" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">tasks</text>

        <text x="15" y="50" font-size="10" fill="currentColor">id · PK</text>

        <text x="15" y="66" font-size="10" fill="currentColor">user_id</text>

        <text x="15" y="82" font-size="10" fill="currentColor">status</text>

        <text x="15" y="98" font-size="10" fill="currentColor">slots_json</text>

        <text x="15" y="114" font-size="10" fill="currentColor">draft_json</text>

        <text x="15" y="130" font-size="10" fill="currentColor">ticket_id</text>

      <rect x="180" y="5" width="165" height="142" rx="6" stroke="#0891b2" fill="#0891b208"></rect>
      <rect x="180" y="5" width="165" height="28" rx="6" fill="#0891b220"></rect>
      <text x="262.5" y="23" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">messages</text>

        <text x="190" y="50" font-size="10" fill="currentColor">id · PK</text>

        <text x="190" y="66" font-size="10" fill="currentColor">task_id</text>

        <text x="190" y="82" font-size="10" fill="currentColor">role</text>

        <text x="190" y="98" font-size="10" fill="currentColor">content</text>

      <rect x="5" y="180" width="165" height="120" rx="6" stroke="#8b5cf6" fill="#8b5cf608"></rect>
      <rect x="5" y="180" width="165" height="28" rx="6" fill="#8b5cf620"></rect>
      <text x="87.5" y="198" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">memories</text>

        <text x="15" y="225" font-size="10" fill="currentColor">user_id · PK*</text>

        <text x="15" y="241" font-size="10" fill="currentColor">key · PK*</text>

        <text x="15" y="257" font-size="10" fill="currentColor">value</text>

      <rect x="180" y="180" width="165" height="120" rx="6" stroke="#16a34a" fill="#16a34a08"></rect>
      <rect x="180" y="180" width="165" height="28" rx="6" fill="#16a34a20"></rect>
      <text x="262.5" y="198" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">tickets</text>

        <text x="190" y="225" font-size="10" fill="currentColor">id · PK</text>

        <text x="190" y="241" font-size="10" fill="currentColor">task_id · UNIQUE</text>

        <text x="190" y="257" font-size="10" fill="currentColor">payload_json</text>

    <g stroke="#94a3b8" stroke-dasharray="4 3" fill="none"><path d="M170 52 H180 M85 147 V180 M165 100 H175 V165 H263 V180"></path></g>
    <text x="175" y="320" font-size="10" text-anchor="middle" fill="currentColor">* memories 使用 user_id + key 复合主键</text>
  </svg>
```

### 9.3 核心源码

创建 `agent.py`。

```python
import json
import sqlite3
import uuid

from contextlib import contextmanager

class MockModel:
    """教学用规则解析器，不是真实大模型。"""

    def extract(self, text, context):
        result = {}
        lower = text.lower()

        for name in ("macOS", "Windows", "Linux"):
            if name.lower() in lower:
                result["os"] = name
                break

        for error in (
            "认证失败",
            "连接超时",
            "客户端无法启动",
        ):
            if error in text:
                result["error"] = error
                break

        return result

class KnowledgeBase:

    DATA = {
        "认证失败": "检查账号状态及 MFA 验证。",
        "连接超时": "检查网络及 VPN 网关。",
        "客户端无法启动": "检查版本及系统兼容性。",
    }

    def search(self, error):
        return self.DATA.get(
            error, "请联系 IT 支持人员。"
        )

class Assistant:

    def __init__(
        self,
        path="assistant.db",
        model=None,
    ):
        self.path = path
        self.model = model or MockModel()
        self.kb = KnowledgeBase()

        with self.tx() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    slots_json TEXT NOT NULL,
                    draft_json TEXT,
                    ticket_id TEXT
                );

                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS memories (
                    user_id TEXT NOT NULL,
                    key TEXT NOT NULL,
                    value TEXT NOT NULL,
                    PRIMARY KEY (user_id, key)
                );

                CREATE TABLE IF NOT EXISTS tickets (
                    id TEXT PRIMARY KEY,
                    task_id TEXT NOT NULL UNIQUE,
                    payload_json TEXT NOT NULL
                );
            """)

    @contextmanager
    def tx(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row

        try:
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def create_task(self, user_id):
        task_id = str(uuid.uuid4())

        with self.tx() as db:
            db.execute("""
                INSERT INTO tasks (
                    id, user_id, status, slots_json
                )
                VALUES (?, ?, 'COLLECTING', '{}')
            """, (task_id, user_id))

        return task_id

    def remember_language(self, user_id, language):
        if language not in {"zh", "en"}:
            raise ValueError("Unsupported language")

        with self.tx() as db:
            db.execute("""
                INSERT INTO memories
                    (user_id, key, value)
                VALUES (?, 'language', ?)
                ON CONFLICT(user_id, key)
                DO UPDATE SET value = excluded.value
            """, (user_id, language))

    def load_task(self, db, task_id, user_id):
        row = db.execute("""
            SELECT * FROM tasks
            WHERE id = ? AND user_id = ?
        """, (task_id, user_id)).fetchone()

        if row is None:
            raise PermissionError("Task not accessible")

        return row

    def log(self, db, task_id, role, content):
        db.execute("""
            INSERT INTO messages (
                task_id, role, content
            )
            VALUES (?, ?, ?)
        """, (task_id, role, content))

    def build_context(self, db, row):
        recent = db.execute("""
            SELECT role, content
            FROM messages
            WHERE task_id = ?
            ORDER BY id DESC
            LIMIT 6
        """, (row["id"],)).fetchall()

        memories = db.execute("""
            SELECT key, value
            FROM memories
            WHERE user_id = ?
        """, (row["user_id"],)).fetchall()

        return {
            "status": row["status"],
            "summary": json.loads(row["slots_json"]),
            "memory": {
                m["key"]: m["value"]
                for m in memories
            },
            "recent_messages": [
                dict(m) for m in reversed(recent)
            ],
        }

    def chat(self, task_id, user_id, text):
        with self.tx() as db:
            row = self.load_task(
                db, task_id, user_id
            )

            self.log(db, task_id, "user", text)

            reply = self.handle(
                db, row, text.strip()
            )

            self.log(
                db, task_id, "assistant", reply
            )

        return reply

    def handle(self, db, row, text):
        task_id = row["id"]
        status = row["status"]

        if status == "SUCCEEDED":
            return (
                "工单已创建："
                + row["ticket_id"]
            )

        if status == "CANCELLED":
            return "任务已取消，请创建新任务。"

        if text == "取消":
            db.execute("""
                UPDATE tasks
                SET status = 'CANCELLED'
                WHERE id = ?
            """, (task_id,))

            return "任务已取消。"

        if status == "WAITING_APPROVAL":
            if text != "确认提交":
                return (
                    "请输入“确认提交”或“取消”。"
                    "如需修改信息，请取消并创建新任务。"
                )

            return self.create_ticket(db, row)

        slots = json.loads(row["slots_json"])

        if status == "COLLECTING":
            context = self.build_context(db, row)
            extracted = self.model.extract(
                text, context
            )

            # 对模型输出进行确定性校验。
            if extracted.get("os") in {
                "macOS", "Windows", "Linux"
            }:
                slots["os"] = extracted["os"]

            if extracted.get("error") in self.kb.DATA:
                slots["error"] = extracted["error"]

            db.execute("""
                UPDATE tasks
                SET slots_json = ?
                WHERE id = ?
            """, (
                json.dumps(
                    slots, ensure_ascii=False
                ),
                task_id,
            ))

            missing = [
                key for key in ("os", "error")
                if key not in slots
            ]

            if missing:
                names = {
                    "os": "操作系统",
                    "error": "错误提示",
                }
                return "请补充：" + "、".join(
                    names[key] for key in missing
                )

            db.execute("""
                UPDATE tasks
                SET status = 'DIAGNOSED'
                WHERE id = ?
            """, (task_id,))

            advice = self.kb.search(slots["error"])

            return (
                advice
                + " 如果仍未解决，请输入“创建工单”。"
            )

        if status == "DIAGNOSED":
            if text == "已解决":
                db.execute("""
                    UPDATE tasks
                    SET status = 'CANCELLED'
                    WHERE id = ?
                """, (task_id,))

                return "已结束任务，未创建工单。"

            if text != "创建工单":
                return "请输入“创建工单”或“已解决”。"

            draft = {
                "title": "VPN 连接故障",
                "os": slots["os"],
                "error": slots["error"],
            }

            payload = json.dumps(
                draft,
                ensure_ascii=False,
                sort_keys=True,
            )

            db.execute("""
                UPDATE tasks
                SET status = 'WAITING_APPROVAL',
                    draft_json = ?
                WHERE id = ?
            """, (payload, task_id))

            return (
                "工单草稿：" + payload
                + "\n请输入“确认提交”或“取消”。"
            )

        raise ValueError("Unknown task status")

    def create_ticket(self, db, row):
        if row["status"] != "WAITING_APPROVAL":
            raise PermissionError("Approval required")

        # 仅模拟本地工单，不调用外部服务。
        ticket_id = "IT-" + uuid.uuid4().hex

        db.execute("""
            INSERT INTO tickets (
                id, task_id, payload_json
            )
            VALUES (?, ?, ?)
        """, (
            ticket_id,
            row["id"],
            row["draft_json"],
        ))

        db.execute("""
            UPDATE tasks
            SET status = 'SUCCEEDED',
                ticket_id = ?
            WHERE id = ?
        """, (ticket_id, row["id"]))

        return "工单已创建：" + ticket_id

    def inspect(self, task_id, user_id):
        with self.tx() as db:
            return dict(
                self.load_task(db, task_id, user_id)
            )
```

### 9.4 理解核心实现

这个程序的核心不是 `MockModel`，而是 `Assistant`。

MockModel 只负责从用户输入中提取信息。任务是否完成、是否需要人工确认、是否允许创建工单，全部由确定性的程序逻辑决定。

这体现了一个重要的 Agent 架构原则：**模型负责处理不确定性，传统代码负责实施确定性约束。**

此外，本项目使用结构化任务字段 `slots_json` 作为任务事实摘要，并保留最近六条消息。这属于简化的上下文管理，不是完整的 LLM 对话摘要算法。

---

## 十、实现命令行交互入口

创建 `cli.py`。

```python
import argparse
import json

from agent import Assistant

parser = argparse.ArgumentParser()

parser.add_argument(
    "--user",
    default="employee-001"
)

parser.add_argument(
    "--task",
    default=None
)

args = parser.parse_args()
assistant = Assistant()

task_id = (
    args.task
    or assistant.create_task(args.user)
)

print("任务 ID:", task_id)
print("输入 /exit 退出，/state 查看状态。")

while True:
    try:
        text = input("你：").strip()
    except (EOFError, KeyboardInterrupt):
        break

    if text == "/exit":
        break

    if text == "/state":
        state = assistant.inspect(
            task_id, args.user
        )
        print(json.dumps(
            state,
            ensure_ascii=False,
            indent=2
        ))
        continue

    if not text:
        continue

    try:
        result = assistant.chat(
            task_id,
            args.user,
            text
        )
        print("助手：", result)

    except Exception as exc:
        print("处理失败：", exc)
```

这里的 `--user` 只是教学用身份标识，任何调用者都可以自行传入。因此，它不能替代真实身份认证，也不能作为生产环境的安全边界。

---

## 十一、启动项目并进行实验

创建运行环境：

```bash
mkdir day42
cd day42

python3 -m venv .venv
source .venv/bin/activate
```

将上述代码分别保存为 `agent.py` 和 `cli.py`。

启动：

```bash
python cli.py
```

### 实验一：多轮信息收集

```text
你：我的 VPN 连不上。

助手：请补充：操作系统、错误提示

你：macOS

助手：请补充：错误提示

你：认证失败

助手：检查账号状态及 MFA 验证。
如果仍未解决，请输入“创建工单”。
```

### 实验二：人工确认

```text
你：创建工单

助手：工单草稿：
{"error":"认证失败",
 "os":"macOS",
 "title":"VPN 连接故障"}

请输入“确认提交”或“取消”。
```

此时输入 `/state`，预期任务状态为：

```json
{
  "status": "WAITING_APPROVAL",
  "ticket_id": null
}
```

### 实验三：退出进程并恢复任务

复制程序输出的任务 ID，然后退出：

```text
你：/exit
```

重新启动：

```bash
python cli.py --task "你的任务ID"
```

输入：

```text
你：确认提交
```

预期助手返回一个模拟工单编号。

这说明任务状态已经独立于原来的 Python 进程保存下来。

### 实验四：重复确认

再次输入：

```text
你：确认提交
```

预期返回原来的工单编号，而不是创建第二张工单。

SQLite 的 `UNIQUE(task_id)` 约束和事务共同为本地模拟业务提供重复执行防护。

---

## 十二、自动化测试

创建 `test_agent.py`。

```python
import tempfile
import unittest

from pathlib import Path

from agent import Assistant

class AgentTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.path = str(
            Path(self.temp.name) / "test.db"
        )

        self.agent = Assistant(self.path)
        self.user = "employee-001"

        self.task = self.agent.create_task(
            self.user
        )

    def chat(self, text):
        return self.agent.chat(
            self.task, self.user, text
        )

    def state(self):
        return self.agent.inspect(
            self.task, self.user
        )

    def prepare(self):
        self.chat("macOS")
        self.chat("认证失败")
        self.chat("创建工单")

    def test_missing_information(self):
        result = self.chat("VPN 连不上")
        self.assertIn("操作系统", result)
        self.assertIn("错误提示", result)

    def test_multi_turn_collection(self):
        self.chat("macOS")
        self.chat("认证失败")

        self.assertEqual(
            self.state()["status"],
            "DIAGNOSED"
        )

    def test_requires_approval(self):
        self.prepare()

        self.assertEqual(
            self.state()["status"],
            "WAITING_APPROVAL"
        )
        self.assertIsNone(
            self.state()["ticket_id"]
        )

    def test_early_confirmation(self):
        self.chat("确认提交")

        self.assertIsNone(
            self.state()["ticket_id"]
        )

    def test_approved_execution(self):
        self.prepare()
        self.chat("确认提交")

        self.assertEqual(
            self.state()["status"],
            "SUCCEEDED"
        )

    def test_duplicate_submission(self):
        self.prepare()

        first = self.chat("确认提交")
        second = self.chat("确认提交")

        self.assertEqual(first, second)

        with self.agent.tx() as db:
            count = db.execute(
                "SELECT COUNT(*) FROM tickets"
            ).fetchone()[0]

        self.assertEqual(count, 1)

    def test_cancel(self):
        self.prepare()
        self.chat("取消")
        self.chat("确认提交")

        self.assertEqual(
            self.state()["status"],
            "CANCELLED"
        )
        self.assertIsNone(
            self.state()["ticket_id"]
        )

    def test_resume_after_restart(self):
        self.prepare()

        self.agent = Assistant(self.path)
        self.chat("确认提交")

        self.assertEqual(
            self.state()["status"],
            "SUCCEEDED"
        )

    def test_task_isolation(self):
        with self.assertRaises(PermissionError):
            self.agent.chat(
                self.task,
                "employee-002",
                "确认提交"
            )

    def test_persistent_memory(self):
        self.agent.remember_language(
            self.user, "zh"
        )

        new_agent = Assistant(self.path)

        with new_agent.tx() as db:
            row = new_agent.load_task(
                db, self.task, self.user
            )

            context = new_agent.build_context(
                db, row
            )

        self.assertEqual(
            context["memory"]["language"],
            "zh"
        )

if __name__ == "__main__":
    unittest.main()
```

运行测试：

```bash
python -m unittest -v test_agent.py
```

预期结果：

```text
Ran 10 tests

OK
```

本次没有实际执行源码和测试，因此以上是预期结果，不能作为测试已经通过的证明。

---

## 十三、如何将 Mock 替换为真正的大模型？

目前的 Model Adapter 是：

```text
class MockModel:

    def extract(self, text, context):
        ...
```

由于运行时通过统一接口调用模型，因此未来可以实现新的适配器：

```text
class RealModel:

    def extract(self, text, context):
        # 1. 构建模型请求
        # 2. 调用模型 API
        # 3. 解析结构化输出
        # 4. 返回提取结果
        ...
```

然后通过依赖注入替换：

```python
assistant = Assistant(
    model=RealModel()
)
```

```svg
<svg viewBox="0 0 350 175" width="100%">
    <rect x="85" y="5" width="180" height="35" rx="6" fill="#2563eb12" stroke="#2563eb"></rect>
    <text x="175" y="27" font-size="12" text-anchor="middle" fill="currentColor">Agent Runtime</text>
    <rect x="85" y="65" width="180" height="35" rx="6" fill="#8b5cf612" stroke="#8b5cf6"></rect>
    <text x="175" y="87" font-size="12" text-anchor="middle" fill="currentColor">Model Adapter Interface</text>

      <rect x="5" y="130" width="104" height="35" rx="6" fill="#16a34a12" stroke="#16a34a"></rect>
      <text x="57" y="152" font-size="11" text-anchor="middle" fill="currentColor">Mock</text>

      <rect x="123" y="130" width="104" height="35" rx="6" fill="#16a34a12" stroke="#16a34a"></rect>
      <text x="175" y="152" font-size="11" text-anchor="middle" fill="currentColor">云端模型</text>

      <rect x="241" y="130" width="104" height="35" rx="6" fill="#16a34a12" stroke="#16a34a"></rect>
      <text x="293" y="152" font-size="11" text-anchor="middle" fill="currentColor">本地模型</text>

    <path d="M175 40 V65 M175 100 V115 H57 V130 M175 115 V130 M175 115 H293 V130" stroke="#94a3b8" fill="none"></path>
  </svg>
```

替换模型之后，状态机、任务持久化、工单确认和业务工具原则上不需要重新设计。

不过，当前实现为了简化事务控制，将模型解析放在 SQLite 写事务内部。如果换成真正的远程模型 API，就不应直接沿用这一设计。

因为远程推理可能持续数秒甚至更长时间，长期占用数据库写事务会降低并发能力。生产环境应该将模型调用移到事务之外，并通过任务版本号、乐观锁或其他并发控制机制防止状态覆盖。

---

## 十四、从教学原型到企业系统，还有多远？

```widget
<div class="d-box" style=""><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;font-weight:600;">多轮任务交互</span><div style="flex:1;min-width:4px"></div><div class="d-caption">教学实现已编写</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:100%;height:7px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;font-weight:600;">任务状态持久化</span><div style="flex:1;min-width:4px"></div><div class="d-caption">教学实现已编写</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:100%;height:7px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;font-weight:600;">上下文管理</span><div style="flex:1;min-width:4px"></div><div class="d-caption">结构化摘要与最近消息</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#64748b;width:40%;height:7px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;font-weight:600;">长期记忆</span><div style="flex:1;min-width:4px"></div><div class="d-caption">存取能力已编写，未实现自动提取</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#64748b;width:35%;height:7px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;font-weight:600;">任务规划</span><div style="flex:1;min-width:4px"></div><div class="d-caption">固定流程，尚未支持动态规划</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#64748b;width:30%;height:7px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;font-weight:600;">人工确认</span><div style="flex:1;min-width:4px"></div><div class="d-caption">支持本地确认，缺少可信身份认证</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#64748b;width:40%;height:7px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;font-weight:600;">真实业务集成</span><div style="flex:1;min-width:4px"></div><div class="d-caption">未实现</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#64748b;width:0%;height:7px;border-radius:999px;"></div></div></div><div class="d-box" style=""><div class="d-row" style=""><span style="font-size:.86em;font-weight:600;">企业安全与治理</span><div style="flex:1;min-width:4px"></div><div class="d-caption">尚未达到生产标准</div></div><div class="d-box d-bar" style="background:var(--d-track);height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#64748b;width:0%;height:7px;border-radius:999px;"></div></div></div><div class="d-caption">进度条仅表示本课示例的概念性功能覆盖程度，不代表实际测试通过率或生产就绪度。</div></div>
```

本课原型仍存在明确的工程限制：

| 问题 | 后续改进方向 |
|---|---|
| 用户身份可以伪造 | OAuth、可信认证、RBAC |
| 人工确认没有有效期 | 审批记录、TTL、参数绑定 |
| 缺少完整审计日志 | 独立 Audit Store |
| 长期记忆没有自动提取 | 记忆写入策略及用户授权 |
| 模型不是真实 LLM | 接入真实 Model Adapter |
| 固定任务流程 | 动态任务规划与工作流编排 |
| 没有外部系统一致性机制 | 幂等键、可靠消息、对账 |
| 已解决与取消共用状态 | 增加 RESOLVED 状态 |
| 没有真实负载测试 | 并发、故障恢复与压力测试 |

这些限制不是通过更换一个更强的大模型就能解决的，而是需要软件架构和工程治理能力。

---

## 十五、本周项目作业与验收

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第六周项目验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/7</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行完整任务助手**
      <div class="d-caption">验收标准：完成信息收集、知识查询、人工确认及模拟工单创建。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证跨进程恢复**
      <div class="d-caption">验收标准：在等待确认时退出程序，重新启动后成功继续任务。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行10项自动化测试**
      <div class="d-caption">验收标准：提供实际测试日志，并记录失败用例及修复过程。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：绘制系统架构图**
      <div class="d-caption">验收标准：明确模型、运行时、状态存储、审批和工具之间的职责。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：整合第41课审批模块**
      <div class="d-caption">验收标准：增加审批有效期、独立审批记录和操作参数校验。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：增加第二种任务类型**
      <div class="d-caption">验收标准：支持软件安装申请，且复用已有会话、记忆和审批模块。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：接入真实模型**
      <div class="d-caption">验收标准：保留 Mock 测试能力，使用结构化输出和参数校验。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="第42课项目验收记录
- [ ] 运行完整任务助手
验收：完成信息收集、知识查询、人工确认及模拟工单创建。
- [ ] 验证跨进程恢复
验收：在等待确认时退出程序，重新启动后成功继续任务。
- [ ] 运行10项自动化测试
验收：提供实际测试日志，并记录失败用例及修复过程。
- [ ] 绘制系统架构图
验收：明确模型、运行时、状态存储、审批和工具之间的职责。
- [ ] 整合第41课审批模块
验收：增加审批有效期、独立审批记录和操作参数校验。
- [ ] 增加第二种任务类型
验收：支持软件安装申请，且复用已有会话、记忆和审批模块。
- [ ] 接入真实模型
验收：保留 Mock 测试能力，使用结构化输出和参数校验。">复制项目验收记录</button></div>
```

对于有软件开发经验的你，我尤其建议完成“增加第二种任务类型”这个选做项目。

只有当第二种、第三种业务场景接入时，你才会真正发现当前代码中哪些模块具有复用价值，哪些业务逻辑与运行时耦合过深。

这也是下一阶段学习工作流编排的重要基础。

---

## 十六、课后自测

提交自测

---

## 十七、前六周知识体系总览

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box d-border d-dot d-center" style="background:#2563eb15;width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="color:#2563eb;font-weight:600;">W1</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>大模型基础</strong></p><div class="d-caption">LLM、Token、上下文、API</div></div><span class="d-icon" style="color:var(--d-t2);">✅</span></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><svg viewBox="0 0 10 15" width="10px" height="15px"><path d="M5 0 V15" stroke="#94a3b8" stroke-dasharray="3 2"></path></svg></div><div class="d-row" style="align-items:center;"><div class="d-box d-border d-dot d-center" style="background:#0891b215;width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="color:#0891b2;font-weight:600;">W2</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>模型交互与工具</strong></p><div class="d-caption">Prompt、Few-shot、Tool Calling</div></div><span class="d-icon" style="color:var(--d-t2);">✅</span></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><svg viewBox="0 0 10 15" width="10px" height="15px"><path d="M5 0 V15" stroke="#94a3b8" stroke-dasharray="3 2"></path></svg></div><div class="d-row" style="align-items:center;"><div class="d-box d-border d-dot d-center" style="background:#8b5cf615;width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="color:#8b5cf6;font-weight:600;">W3</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Agent 核心原理</strong></p><div class="d-caption">控制循环、状态机、工具注册</div></div><span class="d-icon" style="color:var(--d-t2);">✅</span></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><svg viewBox="0 0 10 15" width="10px" height="15px"><path d="M5 0 V15" stroke="#94a3b8" stroke-dasharray="3 2"></path></svg></div><div class="d-row" style="align-items:center;"><div class="d-box d-border d-dot d-center" style="background:#64748b15;width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="color:#64748b;font-weight:600;">W4</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Agent 工程实现</strong></p><div class="d-caption">API 服务、SDK、日志、测试</div></div><span class="d-icon" style="color:var(--d-t2);">✅</span></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><svg viewBox="0 0 10 15" width="10px" height="15px"><path d="M5 0 V15" stroke="#94a3b8" stroke-dasharray="3 2"></path></svg></div><div class="d-row" style="align-items:center;"><div class="d-box d-border d-dot d-center" style="background:#d9770615;width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="color:#d97706;font-weight:600;">W5</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>企业知识库 RAG</strong></p><div class="d-caption">Embedding、检索、引用溯源</div></div><span class="d-icon" style="color:var(--d-t2);">✅</span></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><svg viewBox="0 0 10 15" width="10px" height="15px"><path d="M5 0 V15" stroke="#94a3b8" stroke-dasharray="3 2"></path></svg></div><div class="d-row" style="align-items:center;"><div class="d-box d-border d-dot d-center" style="background:#16a34a15;width:42px;height:42px;display:inline-flex;align-items:center;justify-content:center;border-radius:6px;text-align:center;"><span style="color:#16a34a;font-weight:600;">W6</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>记忆与持续任务</strong></p><div class="d-caption">记忆、状态、规划、人工审批</div></div><span class="d-icon" style="color:var(--d-t2);">✅</span></div><hr class="d-divider"/><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>下一阶段：企业级 Agent 工程</strong></p><div class="d-caption">W7—W12 · 编排、业务集成、安全、评测、部署与最终项目</div></div></div>
```

前半程的核心任务，是理解一个 Agent 如何运行。

后半程的核心任务，是理解如何让 Agent 在真实企业环境中安全、稳定、持续地运行。

两者之间存在非常大的区别。能够运行一个 Demo，并不代表已经具备交付企业 AI 系统的能力。

---

## 十八、参考资料

本课以稳定的 Python 标准库和 SQLite 事务机制为基础，不依赖持续变化的模型 SDK。

| 资料 | 阅读重点 |
|---|---|
| [Building effective agents — Anthropic](https://www.anthropic.com/research/building-effective-agents) | Agent 与工作流设计 |
| [Python 3.11 sqlite3](https://docs.python.org/3.11/library/sqlite3.html) | 数据持久化与事务 |
| [SQLite Transaction](https://www.sqlite.org/lang_transaction.html) | 事务和并发控制 |
| [Python unittest](https://docs.python.org/3.11/library/unittest.html) | 自动化测试 |
| [NIST AI RMF 1.0](https://doi.org/10.6028/NIST.AI.100-1) | AI 系统风险治理 |
| [LangGraph Persistence](https://docs.langchain.com/oss/python/langgraph/persistence) | Agent 状态持久化 |

上述资料是本课建议阅读的原始资料，本次未进行实时网页核验。涉及 LangGraph 的具体 API 应以官方当前文档为准。

## 参考答案

| 题号 | 答案 | 知识点 |
|---|---|---|
| 1 | B | 对话历史与业务事实分离 |
| 2 | C | 确定性策略控制 |
| 3 | A | 持久化与任务恢复 |
| 4 | B | 数据库事务与并发控制 |
| 5 | D | 模型能力与运行时职责分离 |
