---
lesson: 51
week: 8
day: 2
title: "企业业务 API：如何让 Agent 调用真实业务系统"
duration: "70分钟"
license: CC-BY-NC-SA-4.0
---
# 第 51 课：企业业务 API：如何让 Agent 调用真实业务系统
```widget
<div class="d-row" style=""><div class="d-caption">第8周 · Day 2 · 企业业务系统集成</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计学习时间：70分钟</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><p class="d-p"><strong>51 / 84</strong></p></div>
```

课程推送进度为60.71%，不代表实际学习完成度。

上一节课，我们解决了 Agent 如何安全访问企业数据库的问题。今天进一步解决如何让 Agent 与企业现有业务系统交互的问题。

你有软件开发经验，因此今天不会花大量时间介绍 HTTP 和 REST API 的基础语法，而是重点讲解传统业务 API 接入 Agent 后，为什么需要重新设计调用边界、权限控制、异常处理和执行机制。

**企业 Agent 的价值不仅在于能够回答问题，还在于能够在授权范围内完成真实的业务任务。**

## 一、学习目标

- 理解企业业务 API、Agent Tool、API Gateway 和 Tool Gateway 之间的关系。
- 理解 Agent 调用业务 API 时的身份传递、幂等性、异常重试和人工确认机制。
- 使用 Python 和 SQLite 实现一个可重复测试、能够防止重复创建工单的业务工具。

| 学习环节 | 时间 |
|---|---|
| 基础原理 | 15分钟 |
| 企业集成架构 | 15分钟 |
| 幂等性与异常处理 | 15分钟 |
| 代码实践 | 20分钟 |
| 知识自测 | 5分钟 |

## 二、为什么有了数据库，还需要业务 API？

假设我们正在为一家企业开发 IT 运维 Agent。

员工告诉 Agent：

> 我的办公电脑无法连接公司 VPN，帮我提交一个故障工单。

从技术上来说，我们可以让 Agent 直接向数据库的 `tickets` 表插入一条记录。

但是，创建工单在真实企业中通常不仅仅是插入数据库。

它还可能涉及工单编号生成、员工身份验证、部门权限检查、优先级计算、服务等级协议（SLA）、运维人员分配以及消息通知。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 350 310" width="100%">
    <text x="82" y="20" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">直接操作数据库</text>
    <text x="260" y="20" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">通过业务 API</text>

      <rect x="8" y="40" width="148" height="40" rx="6" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
      <text x="82" y="65" text-anchor="middle" font-size="12" fill="currentColor">Agent</text>
      <path d="M82 80 v35 l-4 -6 m4 6 l4 -6" stroke="#64748b" fill="none"></path>

      <rect x="8" y="115" width="148" height="40" rx="6" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
      <text x="82" y="140" text-anchor="middle" font-size="12" fill="currentColor">INSERT SQL</text>
      <path d="M82 155 v35 l-4 -6 m4 6 l4 -6" stroke="#64748b" fill="none"></path>

      <rect x="8" y="190" width="148" height="40" rx="6" fill="#64748b" fill-opacity=".08" stroke="#64748b"></rect>
      <text x="82" y="215" text-anchor="middle" font-size="12" fill="currentColor">工单数据库</text>

    <rect x="180" y="40" width="160" height="40" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".08"></rect>
    <text x="260" y="65" font-size="12" text-anchor="middle" fill="currentColor">Agent</text>
    <path d="M260 80 V100" stroke="#64748b"></path>
    <rect x="180" y="100" width="160" height="145" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".06"></rect>
    <text x="260" y="120" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">工单业务 API</text>

      <rect x="190" y="130" width="140" height="18" rx="3" fill="#0d9488" fill-opacity=".12"></rect>
      <text x="260" y="143" font-size="10" text-anchor="middle" fill="currentColor">身份与权限校验</text>

      <rect x="190" y="151" width="140" height="18" rx="3" fill="#0d9488" fill-opacity=".12"></rect>
      <text x="260" y="164" font-size="10" text-anchor="middle" fill="currentColor">工单业务规则</text>

      <rect x="190" y="172" width="140" height="18" rx="3" fill="#0d9488" fill-opacity=".12"></rect>
      <text x="260" y="185" font-size="10" text-anchor="middle" fill="currentColor">编号与 SLA 计算</text>

      <rect x="190" y="193" width="140" height="18" rx="3" fill="#0d9488" fill-opacity=".12"></rect>
      <text x="260" y="206" font-size="10" text-anchor="middle" fill="currentColor">数据持久化</text>

      <rect x="190" y="214" width="140" height="18" rx="3" fill="#0d9488" fill-opacity=".12"></rect>
      <text x="260" y="227" font-size="10" text-anchor="middle" fill="currentColor">通知与事件处理</text>

    <path d="M260 245 V260" stroke="#64748b"></path>
    <rect x="180" y="260" width="160" height="35" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
    <text x="260" y="282" font-size="11" text-anchor="middle" fill="currentColor">工单创建成功</text>
    <text x="82" y="255" text-anchor="middle" font-size="11" fill="#dc2626">可能绕过业务规则</text>
    <text x="82" y="272" text-anchor="middle" font-size="10" fill="#dc2626">破坏业务数据一致性</text>
  </svg><div class="d-caption">图1：直接修改数据库与调用业务 API 的区别。</div></div>
```

企业 API 的重要价值，是将数据操作封装成具有明确业务语义的能力。

| 操作 | 数据库层 | 业务 API 层 |
|---|---|---|
| 创建工单 | INSERT | 创建并分配工单 |
| 取消订单 | UPDATE | 校验取消条件并释放库存 |
| 发起退款 | 修改退款记录 | 校验支付状态并发起退款流程 |
| 审批报销 | 修改审批状态 | 校验审批权限并推进流程 |
| 查询库存 | SELECT | 返回符合业务口径的可用库存 |

因此，在企业 Agent 系统中，通常应该优先复用已有的业务 API，而不是重新实现企业已经存在的业务逻辑。

## 三、业务 API 和 Agent Tool 有什么区别？

### 3.1 业务 API 是软件系统的能力接口

传统的工单系统可能提供如下接口：

```http
POST /api/v1/tickets
Content-Type: application/json
Authorization: Bearer <access_token>
```

请求体：

```json
{
  "title": "VPN 无法连接",
  "description": "办公电脑连接 VPN 失败",
  "category": "network",
  "priority": "normal"
}
```

这是业务系统向其他软件系统提供的接口。

但是，大模型不能仅凭知道这个 URL 就自动、安全地完成调用。

它还需要知道什么时候应该调用、参数代表什么、哪些参数是必填项，以及调用是否会产生副作用。

### 3.2 Agent Tool 是面向模型的能力描述

我们可以将上述 API 封装成一个工具：

```json
{
  "name": "create_it_ticket",
  "description": "为当前员工创建IT故障工单",
  "parameters": {
    "type": "object",
    "properties": {
      "title": {
        "type": "string"
      },
      "description": {
        "type": "string"
      },
      "category": {
        "type": "string",
        "enum": [
          "network",
          "hardware",
          "software"
        ]
      }
    },
    "required": [
      "title",
      "description",
      "category"
    ],
    "additionalProperties": false
  }
}
```

注意，我们没有将 API URL、访问密钥、员工身份、租户 ID 和任意优先级控制全部暴露给模型。

这是因为模型需要的是完成任务的业务能力，而不是控制底层系统的全部权限。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 300" width="100%">

      <rect x="30" y="5" width="280" height="45" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".07"></rect>
      <text x="170" y="23" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">LLM</text>
      <text x="170" y="39" font-size="10.5" text-anchor="middle" fill="currentColor">理解用户意图，选择工具</text>
      <path d="M170 50 v15 l-4 -5 m4 5 l4 -5" stroke="#64748b" fill="none"></path>

      <rect x="30" y="65" width="280" height="45" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".07"></rect>
      <text x="170" y="83" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Tool Definition</text>
      <text x="170" y="99" font-size="10.5" text-anchor="middle" fill="currentColor">名称、描述、参数 Schema</text>
      <path d="M170 110 v15 l-4 -5 m4 5 l4 -5" stroke="#64748b" fill="none"></path>

      <rect x="30" y="125" width="280" height="45" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".07"></rect>
      <text x="170" y="143" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Tool Handler</text>
      <text x="170" y="159" font-size="10.5" text-anchor="middle" fill="currentColor">校验、授权、参数转换</text>
      <path d="M170 170 v15 l-4 -5 m4 5 l4 -5" stroke="#64748b" fill="none"></path>

      <rect x="30" y="185" width="280" height="45" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".07"></rect>
      <text x="170" y="203" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">API Client</text>
      <text x="170" y="219" font-size="10.5" text-anchor="middle" fill="currentColor">认证、HTTP 请求、异常处理</text>
      <path d="M170 230 v15 l-4 -5 m4 5 l4 -5" stroke="#64748b" fill="none"></path>

      <rect x="30" y="245" width="280" height="45" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".07"></rect>
      <text x="170" y="263" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">Enterprise API</text>
      <text x="170" y="279" font-size="10.5" text-anchor="middle" fill="currentColor">执行业务规则与数据操作</text>

  </svg><div class="d-caption">图2：Agent Tool 到企业业务 API 的分层关系。</div></div>
```

一个 Agent Tool 可以调用一个 API，也可以组合多个 API。反过来，一个业务 API 也可以被多个不同的 Agent Tool 使用。

Tool 是面向智能体的能力抽象，API 是面向软件系统的通信与业务接口。

## 四、API Gateway 与 Agent Tool Gateway

这一部分对于理解企业 Agent 的整体架构非常重要。

### 4.1 为什么传统 API Gateway 不够？

传统 API Gateway 通常解决：

- API 路由、负载均衡和协议转换。
- 身份认证、访问控制与流量限制。
- 服务监控、请求日志和异常处理。

这些能力在 Agent 系统中仍然需要。

但是，Agent 与传统应用存在一个重要区别：传统应用的业务调用路径通常由程序员提前编写，而 Agent 的部分调用决策由模型动态生成。

这意味着企业还需要控制模型能看到哪些工具、能调用哪些工具、哪些操作必须人工确认，以及单个任务最多能执行多少次业务操作。

### 4.2 三类网关的职责

| 对比维度 | 模型网关 | Tool Gateway | API Gateway |
|---|---|---|---|
| 管理对象 | LLM | Agent 工具 | 企业 API |
| 主要调用方 | Agent Runtime | Agent Runtime | 应用与服务 |
| 路由依据 | 模型、供应商 | 工具名称、版本 | URL、服务 |
| 成本控制 | Token、模型费用 | 工具调用预算 | 请求配额 |
| 安全控制 | 模型访问权限 | 工具权限、审批 | API 访问权限 |
| 主要风险 | 成本失控 | 越权执行任务 | 非法服务访问 |

Tool Gateway 是一种架构职责，不是所有企业都必须部署一个独立的网关产品。小型项目可以先在 Agent Runtime 内部实现工具注册、授权和执行控制，随着系统规模扩大再拆分。

```svg
<svg viewBox="0 0 350 355" width="100%">
    <rect x="100" y="5" width="150" height="35" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="175" y="27" text-anchor="middle" font-size="12" fill="currentColor">用户 / 企业应用</text>
    <path d="M175 40 V60" stroke="#64748b"></path>
    <rect x="65" y="60" width="220" height="40" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".09"></rect>
    <text x="175" y="85" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Agent Runtime</text>
    <path d="M175 100 V120 H82 V140 M175 120 H268 V140" stroke="#64748b" fill="none"></path>
    <rect x="5" y="140" width="155" height="65" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".09"></rect>
    <text x="82" y="162" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Model Gateway</text>
    <text x="82" y="180" text-anchor="middle" font-size="10" fill="currentColor">模型路由 / Token 额度</text>
    <text x="82" y="193" text-anchor="middle" font-size="10" fill="currentColor">模型调用审计</text>
    <rect x="190" y="140" width="155" height="65" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".09"></rect>
    <text x="267" y="162" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">Tool Gateway</text>
    <text x="267" y="180" text-anchor="middle" font-size="10" fill="currentColor">工具授权 / 人工审批</text>
    <text x="267" y="193" text-anchor="middle" font-size="10" fill="currentColor">执行预算 / 幂等控制</text>
    <path d="M82 205 V225 M267 205 V225" stroke="#64748b"></path>
    <rect x="5" y="225" width="155" height="40" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".07"></rect>
    <text x="82" y="250" text-anchor="middle" font-size="12" fill="currentColor">LLM Providers</text>
    <rect x="190" y="225" width="155" height="40" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".07"></rect>
    <text x="267" y="250" text-anchor="middle" font-size="12" fill="currentColor">API Gateway</text>
    <path d="M267 265 V285" stroke="#64748b"></path>
    <rect x="190" y="285" width="155" height="60" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
    <text x="267" y="307" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">企业业务系统</text>
    <text x="267" y="325" text-anchor="middle" font-size="10" fill="currentColor">ERP / CRM / OA / ITSM</text>
  </svg>
```

图3：模型网关、工具网关和传统 API 网关的协作架构。

你之前研究 SuperAgent 模型网关时涉及的 Token 额度管理，与这里的工具执行预算实际上属于不同层面的资源治理。

即使一个用户拥有充足的模型 Token 额度，也不代表他可以无限制地创建工单、发送邮件或者调用企业支付接口。

## 五、Agent 调用 API 最大的风险：副作用

在编程中，Side Effect（副作用）指函数除了返回结果之外，还改变了外部状态。

Agent 的工具也可以按照副作用进行分类。

| 工具 | 是否改变业务状态 | 示例风险 |
|---|---|---|
| 查询知识库 | 否 | 敏感信息泄露 |
| 查询订单 | 否 | 越权查询 |
| 创建工单 | 是 | 重复创建 |
| 发送邮件 | 是 | 错误发送 |
| 修改订单 | 是 | 数据不一致 |
| 发起退款 | 是 | 资金损失 |
| 删除文件 | 是 | 数据丢失 |

只读工具并不意味着没有风险，但写入型工具通常需要额外的执行控制。

### 5.1 为什么 Agent 更容易重复调用？

传统程序通常有相对明确的调用路径。

而 Agent 可能因为模型重新规划任务、工具调用超时、网络异常、任务恢复、工作流重试等原因，再次执行同一个工具。

例如：

```python
try:
    create_ticket()
except TimeoutError:
    create_ticket()
```

对于普通查询，这样重试可能没有问题。

对于创建工单，却可能产生两张完全相同的工单。

原因在于客户端超时不等于服务端执行失败。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 280" width="100%">

      <rect x="5" y="5" width="100" height="32" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="55" y="25" text-anchor="middle" font-size="12" fill="currentColor">Agent</text>
      <path d="M55 37 V270" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="120" y="5" width="100" height="32" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="170" y="25" text-anchor="middle" font-size="12" fill="currentColor">工单 API</text>
      <path d="M170 37 V270" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <rect x="235" y="5" width="100" height="32" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="285" y="25" text-anchor="middle" font-size="12" fill="currentColor">数据库</text>
      <path d="M285 37 V270" stroke="#94a3b8" stroke-dasharray="4 4"></path>

      <path d="M55 65 H170 l-5 -4 m5 4 l-5 4" stroke="#64748b" fill="none"></path>
      <text x="112.5" y="58" text-anchor="middle" font-size="10" fill="currentColor">创建工单</text>

      <path d="M170 100 H285 l-5 -4 m5 4 l-5 4" stroke="#64748b" fill="none"></path>
      <text x="227.5" y="93" text-anchor="middle" font-size="10" fill="currentColor">INSERT</text>

      <path d="M285 130 H170 l5 -4 m-5 4 l5 4" stroke="#64748b" fill="none"></path>
      <text x="227.5" y="123" text-anchor="middle" font-size="10" fill="currentColor">提交成功</text>

      <path d="M55 195 H170 l-5 -4 m5 4 l-5 4" stroke="#64748b" fill="none"></path>
      <text x="112.5" y="188" text-anchor="middle" font-size="10" fill="currentColor">超时后重试</text>

      <path d="M170 225 H285 l-5 -4 m5 4 l-5 4" stroke="#64748b" fill="none"></path>
      <text x="227.5" y="218" text-anchor="middle" font-size="10" fill="currentColor">再次 INSERT</text>

    <path d="M170 155 H55" stroke="#dc2626" stroke-dasharray="5 4"></path>
    <text x="112" y="147" text-anchor="middle" font-size="10" fill="#dc2626">响应丢失</text>
    <rect x="235" y="242" width="100" height="27" rx="4" stroke="#dc2626" fill="#dc2626" fill-opacity=".08"></rect>
    <text x="285" y="259" text-anchor="middle" font-size="10" fill="#dc2626">产生两张工单</text>
  </svg><div class="d-caption">图4：服务端已执行成功，但客户端没有收到响应，重试导致重复操作。</div></div>
```

这就是为什么企业 Agent 必须理解幂等性。

## 六、幂等性（Idempotency）

### 6.1 什么是幂等性？

对于同一个逻辑操作，执行一次与执行多次，预期的业务效果相同，这种性质称为幂等性。

用数学形式表达：

$$
f(f(x))=f(x)
$$

例如，将工单状态设置为 `closed`，重复设置通常不会改变最终状态。

但每调用一次创建工单接口就生成一张新工单，则不具备这种性质。

HTTP 方法本身也有相关语义。

| HTTP 方法 | 标准语义下是否幂等 |
|---|---|
| GET | 是 |
| HEAD | 是 |
| PUT | 是 |
| DELETE | 是 |
| POST | 不保证 |
| PATCH | 不保证 |

幂等不代表每次响应必须完全一样，也不代表没有日志等附带影响。关键是重复请求的预期业务效果。

### 6.2 如何让创建工单具备幂等性？

一种常见方案是使用 Idempotency Key，即幂等键。

```http
POST /api/v1/tickets
Idempotency-Key: action-20261214-001
```

服务端需要保存幂等键与业务执行结果之间的对应关系。

第一次请求创建工单并保存结果；第二次收到相同幂等键、相同业务参数的请求时，返回已有结果，而不是重新创建工单。

如果相同幂等键对应不同参数，则应拒绝请求，避免错误复用。

### 6.3 交互实验：理解幂等机制

工单 API 重试模拟器

- 启用幂等键校验

固定业务操作标识
`action-001`

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">API 请求次数</div>
      <div class="d-title" style="font-size:1.55em"></div>
    </div><div class="d-grid-item">
      <div class="d-caption">实际创建工单数量</div>
      <div class="d-title" style="font-size:1.55em"></div>
    </div></div>
```

```widget
<div class="d-row" style=""><button class="d-btn d-btn-block" type="button"  data-bsid="b1">发送 / 重试请求</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b2"><span class="d-icon">🔄</span> 重置</button></div>
```

这是教学模拟器，不会调用真实企业系统。

分别开启和关闭幂等机制，连续发送五次请求，观察实际创建的工单数量。

### 6.4 幂等键、Turn ID、Trace ID 的区别

| 标识 | 主要用途 |
|---|---|
| Session ID | 标识整个会话 |
| Turn ID | 标识一轮任务或对话 |
| Trace ID | 串联分布式调用链 |
| Tool Call ID | 标识一次工具调用 |
| Idempotency Key | 标识需要去重的逻辑业务操作 |

一个 Turn 中可能需要创建两张不同的工单，因此不能简单地使用 Turn ID 作为所有业务操作的幂等键。

合理的设计是为每个逻辑业务操作分配独立的 Action ID，并在网络重试或任务恢复时复用该标识。

```text
turn-001
├── action-001：创建网络故障工单
│   ├── attempt-001：响应超时
│   └── attempt-002：返回已有工单
└── action-002：创建硬件故障工单
    └── attempt-001：执行成功
```

如果每次重试都重新生成一个 UUID 作为幂等键，那么服务端无法识别这是同一个业务操作，幂等机制也就失去了作用。

## 七、API 调用失败后，应该如何重试？

不能简单地捕获所有异常然后重新执行。

| 异常情况 | 处理方式 |
|---|---|
| 400 参数错误 | 修正参数，不直接重试 |
| 401 身份认证失败 | 检查认证状态或刷新凭证 |
| 403 权限不足 | 停止执行 |
| 404 资源不存在 | 检查资源标识 |
| 409 状态冲突 | 检查业务状态 |
| 429 请求过多 | 遵守 Retry-After 等限制 |
| 502 / 503 / 504 | 在满足安全重试条件时有限重试 |
| 网络超时 | 判断是否存在未知执行结果 |

对于写入型操作，尤其需要关注最后一种情况。

### 7.1 指数退避

假设我们需要重试三次，不应该在极短时间内连续发送大量请求。

指数退避（Exponential Backoff）会逐渐延长等待时间。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">指数退避计算器</div><div class="d-row" style=""><span class="d-label">初始等待时间</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>1 秒</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">1</span></div><input type="range" class="d-slider-input" min="1" max="5" step="1" value="1" style="--fill:0.00%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style=""><span class="d-label">最大重试次数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>4 次</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">4</span></div><input type="range" class="d-slider-input" min="1" max="6" step="1" value="4" style="--fill:60.00%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><div class="d-caption">第 1 次</div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:3.3333333333333335%;height:18px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">1 秒</span></div><div class="d-row" style="align-items:center;"><div class="d-caption">第 2 次</div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:6.666666666666667%;height:18px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">2 秒</span></div><div class="d-row" style="align-items:center;"><div class="d-caption">第 3 次</div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:13.333333333333334%;height:18px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">4 秒</span></div><div class="d-row" style="align-items:center;"><div class="d-caption">第 4 次</div><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-box d-bar" style="background:#0d9488;width:26.666666666666668%;height:18px;border-radius:4px;"></div></div><span style="font-size:.86em;font-variant-numeric:tabular-nums;">8 秒</span></div><hr class="d-divider"/><div class="d-caption">累计等待时间（不含请求执行时间）</div><div class="d-title" style="font-size:1.28em">15 秒</div><div class="d-caption">本例将单次等待上限设置为30秒，未加入随机抖动。</div></div>
```

实际生产系统还会加入 Jitter（随机抖动），避免大量客户端在相同时间重新请求，形成新的流量高峰。

但需要记住：指数退避解决的是重试频率问题，幂等性解决的是重复业务效果问题。两者不能互相替代。

## 八、企业身份应该如何传递？

假设 Agent 同时服务于财务人员、运维人员、普通员工和部门经理。

如果所有 Agent 工具都使用同一个拥有管理员权限的 API Key，那么任何用户都可能间接获得管理员权限。

这种问题与安全领域中的 Confused Deputy（混淆代理）风险有关：具有较高权限的组件被低权限调用者利用，执行了调用者本身无权执行的操作。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 250" width="100%">
    <text x="80" y="18" text-anchor="middle" font-size="12" font-weight="bold" fill="#dc2626">危险设计</text>
    <text x="260" y="18" text-anchor="middle" font-size="12" font-weight="bold" fill="#0d9488">受控设计</text>

      <rect x="5" y="32" width="150" height="37" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="80" y="55" text-anchor="middle" font-size="11" fill="currentColor">普通员工</text>
      <path d="M80 69 v18" stroke="#64748b"></path>

      <rect x="5" y="87" width="150" height="37" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="80" y="110" text-anchor="middle" font-size="11" fill="currentColor">Agent</text>
      <path d="M80 124 v18" stroke="#64748b"></path>

      <rect x="5" y="142" width="150" height="37" rx="5" stroke="#dc2626" fill="#dc2626" fill-opacity=".07"></rect>
      <text x="80" y="165" text-anchor="middle" font-size="11" fill="currentColor">管理员凭证</text>
      <path d="M80 179 v18" stroke="#64748b"></path>

      <rect x="5" y="197" width="150" height="37" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="80" y="220" text-anchor="middle" font-size="11" fill="currentColor">企业 API</text>

      <rect x="180" y="32" width="155" height="37" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="257" y="55" text-anchor="middle" font-size="11" fill="currentColor">普通员工</text>
      <path d="M257 69 v18" stroke="#64748b"></path>

      <rect x="180" y="87" width="155" height="37" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="257" y="110" text-anchor="middle" font-size="11" fill="currentColor">Agent + 可信身份</text>
      <path d="M257 124 v18" stroke="#64748b"></path>

      <rect x="180" y="142" width="155" height="37" rx="5" stroke="#0d9488" fill="#0d9488" fill-opacity=".07"></rect>
      <text x="257" y="165" text-anchor="middle" font-size="11" fill="currentColor">受限委托 / 权限校验</text>
      <path d="M257 179 v18" stroke="#64748b"></path>

      <rect x="180" y="197" width="155" height="37" rx="5" stroke="#0d9488" fill="#0d9488" fill-opacity=".07"></rect>
      <text x="257" y="220" text-anchor="middle" font-size="11" fill="currentColor">企业 API 再次授权</text>

  </svg><div class="d-caption">图5：共享高权限凭证与受限身份委托的区别。</div></div>
```

企业可以采用用户授权令牌、受限服务账号、OAuth Token Exchange 或由可信服务执行的细粒度授权等方案。

具体选择取决于现有业务系统是否支持身份委托。

无论采用哪一种方式，模型都不应该决定自己的权限，也不应该直接持有企业管理员凭证。

下一节课将专门深入讲解身份认证与 RBAC。

## 九、企业案例：IT 运维工单 Agent

今天实现一个简化的工单 Agent，支持识别员工的故障描述、生成结构化工单参数、等待人工确认，并通过受控工具创建工单。

| 能力 | 是否允许 |
|---|---|
| 理解员工故障描述 | 允许 |
| 生成工单草稿 | 允许 |
| 确认后创建工单 | 允许 |
| 自动修改员工身份 | 禁止 |
| 访问其他租户工单 | 禁止 |
| 未经确认创建工单 | 禁止 |
| 重复创建同一逻辑工单 | 禁止 |
| 自行获得管理员权限 | 禁止 |

### 执行流程

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 410" width="100%">

      <rect x="70" y="5" width="200" height="35" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="170" y="27" text-anchor="middle" font-size="12" fill="currentColor">员工描述故障</text>
      <path d="M170 40 v20" stroke="#64748b"></path>

      <rect x="70" y="60" width="200" height="35" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="170" y="82" text-anchor="middle" font-size="12" fill="currentColor">模型生成工单草稿</text>
      <path d="M170 95 v20" stroke="#64748b"></path>

      <rect x="70" y="115" width="200" height="35" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".07"></rect>
      <text x="170" y="137" text-anchor="middle" font-size="12" fill="currentColor">工具参数与权限校验</text>
      <path d="M170 150 v20" stroke="#64748b"></path>

    <path d="M170 170 L250 205 L170 240 L90 205 Z" stroke="#d97706" fill="#d97706" fill-opacity=".08"></path>
    <text x="170" y="202" text-anchor="middle" font-size="12" fill="currentColor">用户确认？</text>
    <text x="170" y="217" text-anchor="middle" font-size="9" fill="currentColor">绑定具体工单内容</text>
    <path d="M250 205 H290 V245" stroke="#64748b" fill="none"></path>
    <text x="270" y="198" font-size="10" fill="#dc2626">否</text>
    <rect x="250" y="245" width="85" height="32" rx="4" stroke="#dc2626" fill="#dc2626" fill-opacity=".06"></rect>
    <text x="292" y="265" font-size="10" text-anchor="middle" fill="currentColor">取消执行</text>
    <path d="M170 240 V260" stroke="#64748b"></path>
    <text x="182" y="253" font-size="10" fill="#0d9488">是</text>

      <rect x="60" y="260" width="220" height="35" rx="5" stroke="#0d9488" fill="#0d9488" fill-opacity=".07"></rect>
      <text x="170" y="282" text-anchor="middle" font-size="11.5" fill="currentColor">分配并持久化 Action ID</text>
      <path d="M170 295 v20" stroke="#64748b"></path>

      <rect x="60" y="315" width="220" height="35" rx="5" stroke="#0d9488" fill="#0d9488" fill-opacity=".07"></rect>
      <text x="170" y="337" text-anchor="middle" font-size="11.5" fill="currentColor">幂等调用企业工单 API</text>
      <path d="M170 350 v20" stroke="#64748b"></path>

      <rect x="60" y="370" width="220" height="35" rx="5" stroke="#0d9488" fill="#0d9488" fill-opacity=".07"></rect>
      <text x="170" y="392" text-anchor="middle" font-size="11.5" fill="currentColor">返回工单编号与执行结果</text>

  </svg><div class="d-caption">图6：具有人工确认和幂等控制的业务执行流程。</div></div>
```

## 十、代码实践：实现幂等工单工具

### 10.1 实验环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 数据库 | SQLite |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 模型 | Mock Planner |
| 业务 API | 本地函数模拟 |
| 测试框架 | unittest |

为了让你先掌握业务执行机制，本节不引入新的第三方 SDK，也不连接真实企业系统。

我们将使用本地函数模拟业务 API 的服务端行为。

### 10.2 项目结构

```text
day51/
├── ticket_service.py
├── agent.py
├── test_ticket_service.py
└── tickets.db
```

其中 `tickets.db` 会在运行时生成。

### 10.3 实现工单业务服务

创建 `ticket_service.py`：

```python
import hashlib
import json
import sqlite3

from contextlib import closing
from dataclasses import dataclass

@dataclass(frozen=True)
class AuthContext:
    user_id: str
    tenant_id: str
    can_create_ticket: bool

class IdempotencyConflict(Exception):
    pass

class TicketService:

    def __init__(self, db_path="tickets.db"):
        self.db_path = db_path

        with closing(sqlite3.connect(db_path)) as db:
            with db:
                db.execute("""
                    CREATE TABLE IF NOT EXISTS tickets (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        tenant_id TEXT NOT NULL,
                        user_id TEXT NOT NULL,
                        action_id TEXT NOT NULL,
                        request_hash TEXT NOT NULL,
                        title TEXT NOT NULL,
                        description TEXT NOT NULL,
                        category TEXT NOT NULL,
                        UNIQUE(tenant_id, user_id, action_id)
                    )
                """)

    def validate(self, request):
        required = {
            "title",
            "description",
            "category",
        }

        if set(request) != required:
            raise ValueError("Invalid request fields")

        for value in request.values():
            if not isinstance(value, str):
                raise ValueError("Invalid parameter type")

            if not value.strip():
                raise ValueError("Empty parameter")

        if len(request["title"]) > 100:
            raise ValueError("Title too long")

        if len(request["description"]) > 2000:
            raise ValueError("Description too long")

        if request["category"] not in {
            "network", "hardware", "software"
        }:
            raise ValueError("Invalid category")

    def create_ticket(self, auth, action_id, request):
        if not auth.can_create_ticket:
            raise PermissionError("Access denied")

        if not auth.user_id or not auth.tenant_id:
            raise PermissionError("Missing identity")

        if not isinstance(action_id, str):
            raise ValueError("Invalid action ID")

        if not 1 <= len(action_id) <= 128:
            raise ValueError("Invalid action ID length")

        self.validate(request)

        canonical = json.dumps(
            request,
            sort_keys=True,
            ensure_ascii=False,
            separators=(",", ":"),
        )

        request_hash = hashlib.sha256(
            canonical.encode("utf-8")
        ).hexdigest()

        with closing(
            sqlite3.connect(self.db_path, timeout=5)
        ) as db:
            with db:
                db.execute("BEGIN IMMEDIATE")

                existing = db.execute("""
                    SELECT id, request_hash
                    FROM tickets
                    WHERE tenant_id = ?
                      AND user_id = ?
                      AND action_id = ?
                """, (
                    auth.tenant_id,
                    auth.user_id,
                    action_id,
                )).fetchone()

                if existing:
                    if existing[1] != request_hash:
                        raise IdempotencyConflict(
                            "Same action ID, different request"
                        )

                    return {
                        "ticket_id": existing[0],
                        "replayed": True,
                    }

                cursor = db.execute("""
                    INSERT INTO tickets (
                        tenant_id,
                        user_id,
                        action_id,
                        request_hash,
                        title,
                        description,
                        category
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    auth.tenant_id,
                    auth.user_id,
                    action_id,
                    request_hash,
                    request["title"],
                    request["description"],
                    request["category"],
                ))

                return {
                    "ticket_id": cursor.lastrowid,
                    "replayed": False,
                }
```

### 10.4 实现 Agent 执行层

创建 `agent.py`：

```python
import json
import uuid

from ticket_service import (
    AuthContext,
    TicketService,
)

def mock_planner(question):
    # 教学用固定规则，不是真实大模型。
    if "VPN" in question.upper():
        category = "network"
    else:
        category = "software"

    return {
        "title": question[:100],
        "description": question,
        "category": category,
    }

def execute_confirmed(service, auth, question):
    request = mock_planner(question)

    service.validate(request)

    print("工单草稿：")
    print(json.dumps(
        request,
        ensure_ascii=False,
        indent=2,
    ))

    confirmation = input(
        "确认创建工单？[y/N]: "
    ).strip().lower()

    if confirmation != "y":
        print("已取消，不执行任何写入操作。")
        return None

    # 一个逻辑操作只生成一次 Action ID。
    action_id = str(uuid.uuid4())

    result = service.create_ticket(
        auth,
        action_id,
        request,
    )

    print("第一次调用：", result)

    # 模拟重复调用，必须复用 Action ID。
    replay = service.create_ticket(
        auth,
        action_id,
        request,
    )

    print("重复调用：", replay)

    return result

if __name__ == "__main__":
    service = TicketService()

    # 教学模拟身份。
    # 生产环境应由可信认证层构建。
    auth = AuthContext(
        user_id="employee-001",
        tenant_id="company-A",
        can_create_ticket=True,
    )

    question = input("请描述你的IT故障：")

    execute_confirmed(
        service,
        auth,
        question,
    )
```

### 10.5 启动程序

```bash
python3 agent.py
```

输入：

```text
我的办公电脑无法连接VPN
```

确认创建工单后，预期结果如下：

```text
第一次调用：
{'ticket_id': 1, 'replayed': False}

重复调用：
{'ticket_id': 1, 'replayed': True}
```

虽然执行了两次业务调用，但两次返回的是同一个工单编号。

如果数据库已有其他记录，实际编号不一定是1。

## 十一、关键源码解析

### 11.1 为什么不能只用内存记录幂等键？

一种简单实现可能是：

```python
executed_actions = set()
```

执行之前检查 Action ID 是否存在。

这种方案在单进程演示中可能有效，但是存在明显问题。

| 场景 | 内存去重 |
|---|---|
| 进程重启 | 记录丢失 |
| 多进程部署 | 状态不共享 |
| 多实例部署 | 无法统一去重 |
| 并发请求 | 可能发生竞态 |
| 任务恢复 | 无法查询历史结果 |

因此，本节将幂等信息保存在数据库中。

### 11.2 为什么使用联合唯一约束？

```sql
UNIQUE(tenant_id, user_id, action_id)
```

这条约束保证同一租户、同一用户、同一个 Action ID 最多对应一条工单记录。

同时，不同租户之间不会因为恰好使用相同 Action ID 而直接共享执行结果。

实际生产系统还可以根据业务需求将操作类型、API 版本或资源类型纳入幂等作用域。

### 11.3 为什么需要数据库事务？

假设两个相同请求同时到达服务端。

如果程序先查询是否存在，再插入数据，却没有可靠的并发控制，两个请求都可能发现记录不存在。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 220" width="100%">
    <text x="85" y="18" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">请求 A</text>
    <text x="255" y="18" text-anchor="middle" font-size="12" font-weight="bold" fill="currentColor">请求 B</text>

      <rect x="5" y="35" width="160" height="35" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <rect x="175" y="35" width="160" height="35" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="85" y="57" text-anchor="middle" font-size="11" fill="currentColor">查询 Action ID</text>
      <text x="255" y="57" text-anchor="middle" font-size="11" fill="currentColor">查询 Action ID</text>
      <path d="M85 70 v20 M255 70 v20" stroke="#64748b"></path>

      <rect x="5" y="90" width="160" height="35" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <rect x="175" y="90" width="160" height="35" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="85" y="112" text-anchor="middle" font-size="11" fill="currentColor">发现不存在</text>
      <text x="255" y="112" text-anchor="middle" font-size="11" fill="currentColor">发现不存在</text>
      <path d="M85 125 v20 M255 125 v20" stroke="#64748b"></path>

      <rect x="5" y="145" width="160" height="35" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <rect x="175" y="145" width="160" height="35" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="85" y="167" text-anchor="middle" font-size="11" fill="currentColor">插入工单</text>
      <text x="255" y="167" text-anchor="middle" font-size="11" fill="currentColor">插入工单</text>

    <text x="170" y="207" text-anchor="middle" font-size="11" fill="#dc2626">没有并发控制时可能产生重复记录</text>
  </svg><div class="d-caption">图7：先查询后插入可能出现的竞态条件。</div></div>
```

本例通过 SQLite 的 `BEGIN IMMEDIATE` 提前获取写事务，并使用数据库唯一约束作为额外保障。

SQLite 的写入并发能力有限，这种设计适合本地教学，不代表大型企业数据库应该采用完全相同的锁策略。

### 11.4 为什么需要 Request Hash？

如果两个请求使用相同的 Action ID，却提交不同的工单内容，那么它们不应该被视为同一个业务操作。

```python
request_hash = hashlib.sha256(
    canonical.encode("utf-8")
).hexdigest()
```

我们先将 JSON 进行稳定序列化，再计算 SHA-256 摘要。

这样能够识别相同幂等键对应的参数是否发生变化。

这里的 Hash 用于参数一致性比较，不是身份认证机制，也不能替代数字签名。

## 十二、自动化测试

创建 `test_ticket_service.py`：

```python
import tempfile
import unittest

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

from ticket_service import (
    AuthContext,
    TicketService,
    IdempotencyConflict,
)

class TicketServiceTest(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        self.path = str(
            Path(self.tmp.name) / "test.db"
        )

        self.service = TicketService(self.path)

        self.auth = AuthContext(
            "employee-1",
            "company-A",
            True,
        )

        self.request = {
            "title": "VPN故障",
            "description": "无法连接VPN",
            "category": "network",
        }

    def test_create_ticket(self):
        result = self.service.create_ticket(
            self.auth, "action-1", self.request
        )

        self.assertFalse(result["replayed"])

    def test_duplicate_request(self):
        first = self.service.create_ticket(
            self.auth, "action-1", self.request
        )

        second = self.service.create_ticket(
            self.auth, "action-1", self.request
        )

        self.assertEqual(
            first["ticket_id"],
            second["ticket_id"],
        )

        self.assertTrue(second["replayed"])

    def test_conflicting_payload(self):
        self.service.create_ticket(
            self.auth, "action-1", self.request
        )

        changed = {
            **self.request,
            "title": "硬件故障",
        }

        with self.assertRaises(IdempotencyConflict):
            self.service.create_ticket(
                self.auth, "action-1", changed
            )

    def test_permission_denied(self):
        auth = AuthContext(
            "guest", "company-A", False
        )

        with self.assertRaises(PermissionError):
            self.service.create_ticket(
                auth, "action-1", self.request
            )

    def test_tenant_isolation(self):
        other = AuthContext(
            "employee-1", "company-B", True
        )

        first = self.service.create_ticket(
            self.auth, "action-1", self.request
        )

        second = self.service.create_ticket(
            other, "action-1", self.request
        )

        self.assertNotEqual(
            first["ticket_id"],
            second["ticket_id"],
        )

    def test_persistence(self):
        first = self.service.create_ticket(
            self.auth, "action-1", self.request
        )

        restarted = TicketService(self.path)

        second = restarted.create_ticket(
            self.auth, "action-1", self.request
        )

        self.assertEqual(
            first["ticket_id"],
            second["ticket_id"],
        )

    def test_concurrent_requests(self):
        def invoke(_):
            return self.service.create_ticket(
                self.auth,
                "action-concurrent",
                self.request,
            )

        with ThreadPoolExecutor(max_workers=5) as pool:
            results = list(pool.map(invoke, range(10)))

        ids = {r["ticket_id"] for r in results}

        self.assertEqual(len(ids), 1)

        self.assertEqual(
            sum(not r["replayed"] for r in results),
            1,
        )

if __name__ == "__main__":
    unittest.main()
```

执行测试：

```bash
python3 -m unittest -v test_ticket_service.py
```

预期七项测试全部通过。

| 测试项目 | 验收标准 |
|---|---|
| 正常创建 | 成功返回工单编号 |
| 重复请求 | 返回相同工单编号 |
| 参数冲突 | 拒绝执行 |
| 权限不足 | 拒绝执行 |
| 租户隔离 | 不同租户独立处理 |
| 服务对象重新初始化 | 幂等记录仍然存在 |
| 并发请求 | 十次调用只创建一张工单 |

这些是预期测试结果，本次没有实际执行上述测试代码。

## 十三、如何接入真实的企业 HTTP API？

当前实验直接调用 `TicketService`，模拟了服务端业务执行过程。

实际企业系统中，可以将工具执行层与业务服务分离：

```mermaid
sequenceDiagram
    participant U as 用户
    participant A as Agent Runtime
    participant L as LLM
    participant T as Tool Gateway
    participant B as 企业业务API
    participant D as 数据库

    U->>A: 描述故障
    A->>L: 用户问题与工具定义
    L-->>A: 创建工单意图
    A-->>U: 展示工单草稿
    U->>A: 确认创建
    A->>T: Action ID与业务参数
    T->>T: 身份及权限校验
    T->>B: POST /tickets
    B->>D: 幂等检查与事务写入
    D-->>B: 工单编号
    B-->>T: 执行结果
    T-->>A: 工单创建结果
    A-->>U: 工单编号
```

HTTP 请求的概念示例如下：

```http
POST /api/v1/tickets
Authorization: Bearer <scoped_token>
Idempotency-Key: <persisted_action_id>
Content-Type: application/json
```

这里需要注意三个问题：

第一，业务系统必须真正支持幂等机制。客户端自行添加一个 `Idempotency-Key` 请求头，并不会自动让服务端具备幂等能力。

第二，如果 Agent 侧记录了幂等状态，但远程 API 不支持幂等，仍然可能发生远程执行成功、本地状态未保存的情况。

第三，跨服务操作不能简单依赖本地数据库事务实现全局原子性。复杂场景可能需要业务状态查询、事务消息、Outbox、Saga 或补偿操作。

这些属于后续企业 Agent 架构课程需要解决的问题。

## 十四、生产环境的执行状态设计

对于企业业务写入工具，建议显式记录执行状态，而不是仅仅使用成功和失败两个布尔值。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 365" width="100%">

      <rect x="90" y="5" width="160" height="42" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".07"></rect>
      <text x="170" y="22" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">PENDING</text>
      <text x="170" y="37" text-anchor="middle" font-size="10" fill="currentColor">等待执行</text>
      <path d="M170 47 v13" stroke="#64748b"></path>

      <rect x="90" y="60" width="160" height="42" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".07"></rect>
      <text x="170" y="77" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">APPROVED</text>
      <text x="170" y="92" text-anchor="middle" font-size="10" fill="currentColor">已经获得授权确认</text>
      <path d="M170 102 v13" stroke="#64748b"></path>

      <rect x="90" y="115" width="160" height="42" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".07"></rect>
      <text x="170" y="132" text-anchor="middle" font-size="11" font-weight="bold" fill="currentColor">EXECUTING</text>
      <text x="170" y="147" text-anchor="middle" font-size="10" fill="currentColor">正在调用业务系统</text>

    <path d="M170 157 V180 H55 V200 M170 180 V200 M170 180 H285 V200" stroke="#64748b" fill="none"></path>

      <rect x="3" y="200" width="104" height="45" rx="5" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
      <text x="55" y="218" font-size="10" font-weight="bold" text-anchor="middle" fill="currentColor">SUCCEEDED</text>
      <text x="55" y="233" font-size="10" text-anchor="middle" fill="currentColor">执行成功</text>

      <rect x="118" y="200" width="104" height="45" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
      <text x="170" y="218" font-size="10" font-weight="bold" text-anchor="middle" fill="currentColor">UNKNOWN</text>
      <text x="170" y="233" font-size="10" text-anchor="middle" fill="currentColor">结果未知</text>

      <rect x="233" y="200" width="104" height="45" rx="5" stroke="#dc2626" fill="#dc2626" fill-opacity=".08"></rect>
      <text x="285" y="218" font-size="10" font-weight="bold" text-anchor="middle" fill="currentColor">FAILED</text>
      <text x="285" y="233" font-size="10" text-anchor="middle" fill="currentColor">执行失败</text>

    <path d="M170 245 V265" stroke="#d97706"></path>
    <rect x="75" y="265" width="190" height="40" rx="5" stroke="#d97706" fill="#d97706" fill-opacity=".08"></rect>
    <text x="170" y="281" font-size="11" text-anchor="middle" fill="currentColor">查询远程执行状态</text>
    <text x="170" y="296" font-size="10" text-anchor="middle" fill="currentColor">或安全地复用幂等键重试</text>
    <path d="M170 305 V320" stroke="#64748b"></path>
    <rect x="75" y="320" width="190" height="35" rx="5" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="170" y="342" font-size="11" text-anchor="middle" fill="currentColor">确认最终结果 / 人工处理</text>
  </svg><div class="d-caption">图8：企业业务工具的简化执行状态机。</div></div>
```

其中 `UNKNOWN` 是特别重要的状态。

如果 API 调用超时，我们无法确认远程服务是否已经完成业务操作，那么就不应该直接将任务标记为失败并重新创建一个新的业务操作。

应该先查询远程状态，或者在服务端支持幂等的前提下复用原来的 Action ID 进行重试。

本节代码尚未实现完整的执行状态机，也没有持久化 Agent 侧的待执行 Action ID。因此，它能演示业务服务端去重，但不能直接作为支持跨进程任务恢复的生产级 Agent Runtime。

## 十五、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第51课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/6</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#0d9488;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      <div class="d-box" style="">
        **必做 A：运行工单 Agent**
        <div class="d-caption">验收标准：输入故障描述，拒绝确认时不创建工单；确认后成功创建。</div>
      </div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      <div class="d-box" style="">
        **必做 B：运行自动化测试**
        <div class="d-caption">验收标准：七项测试全部通过，保留真实终端输出。</div>
      </div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      <div class="d-box" style="">
        **必做 C：模拟响应丢失**
        <div class="d-caption">验收标准：第一次创建成功后主动抛出 TimeoutError，使用原 Action ID 重试，数据库只有一张工单。</div>
      </div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      <div class="d-box" style="">
        **必做 D：分析标识设计**
        <div class="d-caption">验收标准：画出一个 Turn 包含两个 Action，每个 Action 包含多个 Attempt 的结构图。</div>
      </div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      <div class="d-box" style="">
        **选做 E：实现执行状态持久化**
        <div class="d-caption">验收标准：支持 PENDING、EXECUTING、UNKNOWN、SUCCEEDED 等状态，进程重启后仍可恢复原 Action ID。</div>
      </div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      <div class="d-box" style="">
        **选做 F：封装 HTTP API**
        <div class="d-caption">验收标准：使用 FastAPI 暴露工单接口，支持幂等请求头、权限校验和参数冲突响应。</div>
      </div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-bsid="b7">提交作业自查记录</button></div>
```

## 十六、课后自测

```widget
<div class="d-row" style=""><div class="d-title" style="font-size:1.14em">企业业务 API 知识测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5</div></div>
```

提交并查看答案

## 十七、本节知识结构

```svg
<svg viewBox="0 0 350 325" width="100%">
    <rect x="65" y="5" width="220" height="38" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".09"></rect>
    <text x="175" y="29" text-anchor="middle" font-size="13" font-weight="bold" fill="currentColor">Agent 企业业务 API 集成</text>
    <path d="M175 43 V60 H85 V75 M175 60 H265 V75" stroke="#64748b" fill="none"></path>

      <rect x="5" y="75" width="165" height="110" rx="6" stroke="#3b82f6" fill="#3b82f6" fill-opacity=".05"></rect>
      <text x="87.5" y="94" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">能力抽象</text>

        <rect x="13" y="102" width="149" height="21" rx="4" fill="#3b82f6" fill-opacity=".1"></rect>
        <text x="87.5" y="116" text-anchor="middle" font-size="10.5" fill="currentColor">业务 API</text>

        <rect x="13" y="127" width="149" height="21" rx="4" fill="#3b82f6" fill-opacity=".1"></rect>
        <text x="87.5" y="141" text-anchor="middle" font-size="10.5" fill="currentColor">Agent Tool</text>

        <rect x="13" y="152" width="149" height="21" rx="4" fill="#3b82f6" fill-opacity=".1"></rect>
        <text x="87.5" y="166" text-anchor="middle" font-size="10.5" fill="currentColor">Tool Gateway</text>

      <rect x="180" y="75" width="165" height="110" rx="6" stroke="#d97706" fill="#d97706" fill-opacity=".05"></rect>
      <text x="262.5" y="94" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">安全边界</text>

        <rect x="188" y="102" width="149" height="21" rx="4" fill="#d97706" fill-opacity=".1"></rect>
        <text x="262.5" y="116" text-anchor="middle" font-size="10.5" fill="currentColor">身份传递</text>

        <rect x="188" y="127" width="149" height="21" rx="4" fill="#d97706" fill-opacity=".1"></rect>
        <text x="262.5" y="141" text-anchor="middle" font-size="10.5" fill="currentColor">最小权限</text>

        <rect x="188" y="152" width="149" height="21" rx="4" fill="#d97706" fill-opacity=".1"></rect>
        <text x="262.5" y="166" text-anchor="middle" font-size="10.5" fill="currentColor">人工确认</text>

      <rect x="5" y="200" width="165" height="110" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".05"></rect>
      <text x="87.5" y="219" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">可靠执行</text>

        <rect x="13" y="227" width="149" height="21" rx="4" fill="#0d9488" fill-opacity=".1"></rect>
        <text x="87.5" y="241" text-anchor="middle" font-size="10.5" fill="currentColor">幂等键与 Action ID</text>

        <rect x="13" y="252" width="149" height="21" rx="4" fill="#0d9488" fill-opacity=".1"></rect>
        <text x="87.5" y="266" text-anchor="middle" font-size="10.5" fill="currentColor">有限重试与退避</text>

        <rect x="13" y="277" width="149" height="21" rx="4" fill="#0d9488" fill-opacity=".1"></rect>
        <text x="87.5" y="291" text-anchor="middle" font-size="10.5" fill="currentColor">未知执行状态</text>

      <rect x="180" y="200" width="165" height="110" rx="6" stroke="#8b5cf6" fill="#8b5cf6" fill-opacity=".05"></rect>
      <text x="262.5" y="219" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">工程保障</text>

        <rect x="188" y="227" width="149" height="21" rx="4" fill="#8b5cf6" fill-opacity=".1"></rect>
        <text x="262.5" y="241" text-anchor="middle" font-size="10.5" fill="currentColor">数据库事务</text>

        <rect x="188" y="252" width="149" height="21" rx="4" fill="#8b5cf6" fill-opacity=".1"></rect>
        <text x="262.5" y="266" text-anchor="middle" font-size="10.5" fill="currentColor">唯一约束</text>

        <rect x="188" y="277" width="149" height="21" rx="4" fill="#8b5cf6" fill-opacity=".1"></rect>
        <text x="262.5" y="291" text-anchor="middle" font-size="10.5" fill="currentColor">并发与恢复测试</text>

    <path d="M85 185 V200 M265 185 V200" stroke="#64748b"></path>
  </svg>
```

今天需要建立的核心认知是：**模型负责提出业务操作意图，可信程序负责决定该操作是否允许执行、如何执行，以及如何确保不会重复执行。**

Agent 并不会让传统软件工程中的事务、权限、接口契约和分布式系统问题消失。恰恰相反，由于模型的决策存在不确定性，这些基础工程能力变得更加重要。

## 十八、参考资料

| 官方规范或技术文档 | 学习重点 |
|---|---|
| [RFC 9110 — HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2) | HTTP 幂等语义，2022年6月 |
| [RFC 8693 — OAuth Token Exchange](https://www.rfc-editor.org/rfc/rfc8693.html) | 身份委托，2020年1月 |
| [SQLite Transaction](https://www.sqlite.org/lang_transaction.html) | 数据库事务 |
| [Python 3.11 sqlite3](https://docs.python.org/3.11/library/sqlite3.html) | SQLite Python 接口 |
| [Stripe Idempotent Requests](https://docs.stripe.com/api/idempotent_requests) | 真实商业 API 的幂等设计案例 |
| [OWASP API Security Top 10](https://owasp.org/API-Security/) | 企业 API 安全风险 |

本节实践基于 Python 3.11+ 标准库，没有引入经常变化的第三方模型 SDK。上述资料是原始规范和官方文档入口，本次未完成实时逐页核验。
