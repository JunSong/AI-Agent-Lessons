---
lesson: 19
week: 3
day: 5
title: "工具注册与 Schema：构建 Agent 的能力体系"
duration: "65 分钟"
license: CC-BY-NC-SA-4.0
---
# 第 19 课：工具注册与 Schema：构建 Agent 的能力体系
```widget
<div class="d-row" style="align-items:center;"><span class="d-badge">W3 · Day5</span><div class="d-caption">第三周：Agent 核心原理</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计 65 分钟</div></div>
```

```widget
<div class="d-row" style=""><span style="color:var(--d-t2);font-size:.86em;">课程推送进度（非学习完成进度）</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>19 / 84</strong></p></div>
```

累计推送 22.6% · 剩余 65 课

上一节课，我们学习了如何通过状态机控制 Agent 的执行过程。今天，我们来解决另一个核心问题：**Agent 是如何知道自己拥有哪些能力，以及如何正确使用这些能力的？**

这节课也是后续学习 MCP、企业业务 API、工具权限隔离的重要基础。

## 一、学习目标

- 理解 Tool、Tool Schema、Tool Registry、Tool Executor 四个核心概念及其关系。
- 掌握工具参数声明、注册、发现、校验和执行的完整流程。
- 使用 Python 实现一个不依赖任何 Agent 框架的工具注册中心。

| 学习环节 | 建议时间 |
|---|---|
| 理论与架构原理 | 20 分钟 |
| 企业案例 | 10 分钟 |
| 编码实践 | 20 分钟 |
| 作业与自测 | 15 分钟 |

## 二、理论知识

### 2.1 为什么 Agent 需要工具？

假设企业希望开发一个智能运维助手，员工向它提出：

“帮我查一下生产环境的数据库是否正常。”

大语言模型可以理解这句话，也可以解释数据库故障的常见原因。但是，如果没有接入企业监控系统，它就无法知道数据库当前的真实状态。

这就是模型的能力边界。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">🧠</span>
        <strong>LLM</strong>
        <div class="d-caption">理解、分析、生成、决策</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">🔧</span>
        <strong>Tools</strong>
        <div class="d-caption">查询、计算、读取、执行</div>
      </div>
    </div></div><svg viewBox="0 0 320 40" width="100%" height="40px">
    <path d="M78 0 V16 H160 V36 M242 0 V16 H160" stroke="currentColor" stroke-width="1.5" opacity=".6" fill="none"></path>
    <path d="M155 29 L160 36 L165 29" stroke="currentColor" stroke-width="1.5" fill="none"></path>
  </svg><div class="d-box d-border d-center" style="border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><span class="d-icon">🤖</span><p class="d-p"><strong>Agent 系统</strong></p><div class="d-caption">通过模型决策与工具执行完成真实任务</div></div></div>
```

工具可以是一个 Python 函数，也可以是 HTTP API、数据库查询接口、搜索服务或其他系统提供的能力。

对于有软件开发经验的你，可以把 Tool 理解为一个经过封装、具有明确输入输出契约的业务服务接口。

但是，模型不能像传统程序一样直接读取 Python 函数的实现，然后自动知道如何使用它。因此，我们还需要 Schema。

### 2.2 什么是 Tool Schema？

Schema 是一种结构化的契约描述。Tool Schema 用来告诉模型：

这个工具叫什么、有什么用途、需要传入哪些参数、参数是什么类型，以及有哪些限制。

例如，我们有一个 Python 函数：

```text
def get_order_status(order_id: str):
    ...
```

模型通常看不到这个函数的实现代码，而是通过类似下面的工具定义了解它。

```json
{
  "name": "get_order_status",
  "description": "根据订单编号查询订单当前状态",
  "parameters": {
    "type": "object",
    "properties": {
      "order_id": {
        "type": "string",
        "description": "订单的唯一编号"
      }
    },
    "required": ["order_id"],
    "additionalProperties": false
  }
}
```

这份定义中的参数部分采用 JSON Schema 表达方式。不同模型供应商的工具定义外层格式可能不同，本课使用的是自定义的内部统一格式。

| 字段 | 含义 |
|---|---|
| name | 工具唯一名称 |
| description | 工具用途和适用场景 |
| parameters | 输入参数契约 |
| type | 数据类型 |
| properties | 参数属性定义 |
| required | 必填参数 |
| additionalProperties | 是否允许额外属性 |

注意，Schema 本身只是一份声明。只有执行层真正进行校验时，它才能约束传入的参数。

### 2.3 Schema 与传统 API 的区别

你可能已经接触过 Swagger、OpenAPI、TypeScript Interface 或 Java DTO。

Tool Schema 与这些技术有相似之处，但它还承担着一个额外职责：帮助模型选择工具。

| 对比维度 | 传统 API 契约 | Agent Tool Schema |
|---|---|---|
| 主要使用者 | 开发者、客户端程序 | LLM、Agent 执行层 |
| 接口选择 | 开发者编写调用逻辑 | 模型可以参与选择 |
| 参数生成 | 程序逻辑 | 模型生成或程序提供 |
| 描述的作用 | 接口说明 | 同时影响模型决策 |
| 参数校验 | 服务端负责 | 执行层负责 |
| 权限控制 | 服务端负责 | 可信执行层负责 |

因此，工具的 description 并不是可有可无的注释，它会影响模型对工具的理解。

例如，下面两个描述的效果可能明显不同：

```text
查询数据
```

```text
根据唯一订单编号查询订单当前状态。
仅支持单个订单，不支持修改或取消订单。
```

第二种描述提供了更明确的使用场景和能力边界，有助于降低工具误选的概率，但不能保证模型一定正确选择。

### 2.4 什么是 Tool Registry？

当 Agent 只有一个工具时，可以直接调用函数。但是，当系统拥有几十甚至几百个工具时，就需要统一管理。

Tool Registry（工具注册中心）负责维护工具名称、Schema、实际执行函数及相关元数据之间的映射关系。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">工具注册中心架构</div><div class="d-box d-border d-center" style="background:var(--d-panel);border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Agent / LLM</strong></p><div class="d-caption">发现工具 · 生成调用请求</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="background:#2563eb12;border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Tool Registry</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">工具名称索引</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">Schema 定义</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">执行函数映射</span>
          </div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">权限与版本元数据</span>
          </div>
        </div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Tool Executor</strong></p><div class="d-caption">参数校验 → 权限检查 → 调用执行</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:1.25em;color:var(--d-t2);">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">📦</span>
          <span style="font-size:.86em;">订单服务</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">📖</span>
          <span style="font-size:.86em;">知识库</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">📈</span>
          <span style="font-size:.86em;">监控系统</span>
        </div>
      </div></div></div>
```

注册中心可以采用不同实现方式：

| 实现方式 | 适用场景 |
|---|---|
| Python Dictionary | 入门、小型 Agent |
| 配置文件 | 工具较多，需要统一配置 |
| 数据库存储元数据 | 企业工具管理平台 |
| 动态服务发现 | 分布式 Agent 系统 |
| MCP 工具发现 | 跨进程、跨系统工具接入 |

注册中心是一种工程设计，并不是所有 Agent 框架都必须存在一个名为 Tool Registry 的独立模块。

### 2.5 工具调用的完整生命周期

我们将第二周学过的 Tool Calling 与今天的工具注册中心结合起来。

```svg
<svg viewBox="0 0 340 375" width="100%">

      <rect x="8" y="8" width="72" height="30" rx="6" fill="#64748b" fill-opacity=".15" stroke="#94a3b8"></rect>
      <text x="44" y="27" font-size="11" text-anchor="middle" fill="currentColor">用户</text>
      <line x1="44" x2="44" y1="38" y2="365" stroke="currentColor" stroke-dasharray="4 5" opacity=".25"></line>

      <rect x="92" y="8" width="72" height="30" rx="6" fill="#64748b" fill-opacity=".15" stroke="#94a3b8"></rect>
      <text x="128" y="27" font-size="11" text-anchor="middle" fill="currentColor">Agent</text>
      <line x1="128" x2="128" y1="38" y2="365" stroke="currentColor" stroke-dasharray="4 5" opacity=".25"></line>

      <rect x="176" y="8" width="72" height="30" rx="6" fill="#64748b" fill-opacity=".15" stroke="#94a3b8"></rect>
      <text x="212" y="27" font-size="11" text-anchor="middle" fill="currentColor">LLM</text>
      <line x1="212" x2="212" y1="38" y2="365" stroke="currentColor" stroke-dasharray="4 5" opacity=".25"></line>

      <rect x="260" y="8" width="72" height="30" rx="6" fill="#64748b" fill-opacity=".15" stroke="#94a3b8"></rect>
      <text x="296" y="27" font-size="11" text-anchor="middle" fill="currentColor">执行层</text>
      <line x1="296" x2="296" y1="38" y2="365" stroke="currentColor" stroke-dasharray="4 5" opacity=".25"></line>

      <line x1="44" x2="128" y1="65" y2="65" stroke="#3B82F6" stroke-width="1.5"></line>
      <path d="M 122 61 L 128 65 L 122 69" stroke="#3B82F6" stroke-width="1.5" fill="none"></path>
      <text x="86" y="57" font-size="10" text-anchor="middle" fill="currentColor">查询订单</text>

      <line x1="128" x2="212" y1="108" y2="108" stroke="#3B82F6" stroke-width="1.5"></line>
      <path d="M 206 104 L 212 108 L 206 112" stroke="#3B82F6" stroke-width="1.5" fill="none"></path>
      <text x="170" y="100" font-size="10" text-anchor="middle" fill="currentColor">问题 + Schema</text>

      <line x1="212" x2="128" y1="151" y2="151" stroke="#3B82F6" stroke-width="1.5"></line>
      <path d="M 134 147 L 128 151 L 134 155" stroke="#3B82F6" stroke-width="1.5" fill="none"></path>
      <text x="170" y="143" font-size="10" text-anchor="middle" fill="currentColor">工具调用请求</text>

      <line x1="128" x2="296" y1="194" y2="194" stroke="#3B82F6" stroke-width="1.5"></line>
      <path d="M 290 190 L 296 194 L 290 198" stroke="#3B82F6" stroke-width="1.5" fill="none"></path>
      <text x="212" y="186" font-size="10" text-anchor="middle" fill="currentColor">工具名 + 参数</text>

      <line x1="296" x2="128" y1="255" y2="255" stroke="#3B82F6" stroke-width="1.5"></line>
      <path d="M 134 251 L 128 255 L 134 259" stroke="#3B82F6" stroke-width="1.5" fill="none"></path>
      <text x="212" y="247" font-size="10" text-anchor="middle" fill="currentColor">返回工具结果</text>

      <line x1="128" x2="212" y1="298" y2="298" stroke="#3B82F6" stroke-width="1.5"></line>
      <path d="M 206 294 L 212 298 L 206 302" stroke="#3B82F6" stroke-width="1.5" fill="none"></path>
      <text x="170" y="290" font-size="10" text-anchor="middle" fill="currentColor">结果交给模型</text>

      <line x1="212" x2="128" y1="330" y2="330" stroke="#3B82F6" stroke-width="1.5"></line>
      <path d="M 134 326 L 128 330 L 134 334" stroke="#3B82F6" stroke-width="1.5" fill="none"></path>
      <text x="170" y="322" font-size="10" text-anchor="middle" fill="currentColor">生成回答</text>

      <line x1="128" x2="44" y1="360" y2="360" stroke="#3B82F6" stroke-width="1.5"></line>
      <path d="M 50 356 L 44 360 L 50 364" stroke="#3B82F6" stroke-width="1.5" fill="none"></path>
      <text x="86" y="352" font-size="10" text-anchor="middle" fill="currentColor">最终回复</text>

    <rect x="226" y="208" width="106" height="30" rx="5" fill="#16a34a20" stroke="#16a34a"></rect>
    <text x="279" y="220" font-size="9" text-anchor="middle" fill="currentColor">查找工具、校验参数</text>
    <text x="279" y="231" font-size="9" text-anchor="middle" fill="currentColor">鉴权、执行函数</text>
  </svg>
```

简化时序图：一次成功的工具调用

这里最重要的知识点是：

**LLM 负责提出工具调用请求，真正执行工具的是 Agent 系统的可信执行层。**

模型输出下面这样的数据，并不意味着订单已经被查询。

```json
{
  "name": "get_order_status",
  "arguments": {
    "order_id": "ORD-1001"
  }
}
```

它仅仅表达了调用意图。执行层还需要查找工具、验证参数、检查权限并执行函数。

### 2.6 Schema 能不能代替权限控制？

不能。这是企业 Agent 开发中非常容易出现的设计错误。

假设有一个退款工具：

```json
{
  "name": "refund_order",
  "description": "仅允许管理员执行退款操作"
}
```

如果普通员工通过提示词诱导模型调用这个工具，模型仍然有可能生成退款请求。

description 中的限制不是安全机制。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.5em;">🤖</span><p class="d-p"><strong>模型提出退款请求</strong></p></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>Schema 参数校验</strong></p><div class="d-caption">订单编号、金额是否合法？</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>可信权限检查</strong></p><div class="d-caption">当前登录用户是否有退款权限？</div></div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <span class="d-icon" style="color:#16a34a;">↓</span>
        <span style="color:#16a34a;font-weight:600;">有权限</span>
        <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">进入审批或执行</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <span class="d-icon" style="color:#dc2626;">↓</span>
        <span style="color:#dc2626;font-weight:600;">无权限</span>
        <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">拒绝执行</div>
      </div>
    </div></div></div>
```

Schema 解决的是输入是否合法的问题，权限控制解决的是用户是否有权执行的问题，业务规则解决的是当前操作是否符合企业制度的问题。

三者不能相互替代。

## 三、交互实验：体验 Schema 校验

下面模拟一个工具执行层。你可以修改订单编号、参数类型、用户角色和工具名称，观察调用是否能够通过校验。

Tool Registry 模拟实验台
工具名称

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <span class="d-label">订单编号</span>
      <input class="d-field d-input" type="text" data-sid="c1" value="" placeholder=""/>
    </div><div class="d-grid-item">
      <span class="d-label">参数类型</span>
      <select class="d-select" data-sid="c2"><option value="string">String</option><option value="integer">Integer</option></select>
    </div></div>
```

已认证用户角色

- 普通员工

- 管理员

- 传入 Schema 未声明的额外参数

---

模拟执行过程

```widget
<div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.25em;">○</span><p class="d-p">****</p></div><span style="font-size:.86em;"></span></div>
```

本实验仅在界面内模拟校验，不连接真实业务系统。

建议重点尝试：普通员工使用完全合法的参数调用退款工具。你会发现，即使 Schema 校验通过，权限检查仍然可以拒绝执行。

## 四、企业真实场景案例

### 企业客服 Agent 工具体系

假设一家电商企业准备将客服 Agent 接入内部订单系统、物流系统和售后系统。

可以设计如下工具清单：

| 工具 | 用途 | 风险等级 |
|---|---|---|
| search_faq | 查询常见问题 | 低 |
| get_order_status | 查询订单状态 | 低 |
| get_logistics | 查询物流信息 | 低 |
| create_ticket | 创建售后工单 | 中 |
| cancel_order | 取消订单 | 高 |
| refund_order | 退款 | 高 |

风险等级是本案例的示例分类。即使是低风险只读工具，也必须检查用户是否有权访问对应的数据。

对于用户提出的“我的订单为什么还没到？帮我看看”，Agent 可以先查询订单，再查询物流，最后根据真实查询结果生成回复。

但是它不应该因为用户表达不满，就自行取消订单或者执行退款。

在企业系统中，我们应该把能力划分为不同的权限范围：

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:#16a34a18;width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;color:#16a34a;">🔍</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>只读工具</strong></p><div class="d-caption">查询订单、检索知识库、读取物流信息</div><span style="font-size:.86em;">鉴权后可自动执行</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:#d9770618;width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;color:#d97706;">✏️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>普通写入工具</strong></p><div class="d-caption">创建工单、填写备注</div><span style="font-size:.86em;">业务校验、幂等控制、审计记录</span></div></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><div class="d-box d-dot d-center" style="background:#dc262618;width:48px;height:48px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;color:#dc2626;">⚠️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>高风险工具</strong></p><div class="d-caption">退款、取消订单、修改账户</div><span style="font-size:.86em;">严格鉴权、人工审批、异常补偿</span></div></div></div>
```

这就是为什么一个成熟的 Agent 工具体系不能只是简单地将所有 Python 函数暴露给模型。

## 五、动手实践：实现 Tool Registry

今天我们暂时不使用 LangChain、LangGraph，也不接入真实模型。先用原生 Python 理解工具注册和执行的本质。

### 5.1 项目准备

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 数据来源 | 本地 Mock 数据 |
| 外部网络 | 不需要 |

项目目录：

```text
day19-tool-registry/
├── registry.py
├── tools.py
├── main.py
└── test_registry.py
```

### 5.2 实现工具注册中心

创建 `registry.py`：

```python
from dataclasses import dataclass
from typing import Callable, Any

@dataclass
class Tool:
    name: str
    description: str
    parameters: dict
    handler: Callable
    allowed_roles: tuple[str, ...]

class ToolRegistry:

    def __init__(self):
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool):
        if tool.name in self._tools:
            raise ValueError("DUPLICATE_TOOL")

        self._tools[tool.name] = tool

    def list_tools(self, role: str):
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters
            }
            for tool in self._tools.values()
            if role in tool.allowed_roles
        ]

    def execute(
        self,
        name: str,
        arguments: dict,
        role: str
    ) -> Any:

        tool = self._tools.get(name)

        if tool is None:
            raise ValueError("TOOL_NOT_FOUND")

        if role not in tool.allowed_roles:
            raise PermissionError("PERMISSION_DENIED")

        self._validate(
            tool.parameters,
            arguments
        )

        return tool.handler(**arguments)

    @staticmethod
    def _validate(schema: dict, arguments: dict):

        if not isinstance(arguments, dict):
            raise ValueError("INVALID_ARGUMENTS")

        properties = schema.get("properties", {})
        required = schema.get("required", [])

        for key in required:
            if key not in arguments:
                raise ValueError(
                    f"MISSING_ARGUMENT: {key}"
                )

        type_map = {
            "string": str,
            "integer": int,
            "boolean": bool,
            "object": dict,
            "array": list
        }

        for key, value in arguments.items():

            if key not in properties:
                if not schema.get(
                    "additionalProperties", True
                ):
                    raise ValueError(
                        f"UNEXPECTED_ARGUMENT: {key}"
                    )
                continue

            expected = type_map[
                properties[key]["type"]
            ]

            if type(value) is not expected:
                raise ValueError(
                    f"INVALID_TYPE: {key}"
                )
```

这里有三个关键方法。

`register()` 负责建立工具名称与执行函数的映射，并阻止重复注册。

`list_tools()` 负责根据当前用户角色返回可发现的工具定义。未来可以把这些定义转换成模型 API 支持的格式。

`execute()` 负责工具查找、权限检查、参数校验和实际调用。

这里故意先检查权限，再进行参数校验，避免未授权调用者获得不必要的参数校验信息。

需要注意：这是教学用的简化 Schema 校验器，不支持完整 JSON Schema 规范，例如嵌套属性校验、正则表达式、枚举、数值范围等。生产环境应使用成熟的 Schema 校验库。

### 5.3 编写业务工具

创建 `tools.py`：

```python
from registry import Tool, ToolRegistry

ORDERS = {
    "ORD-1001": {
        "status": "shipped",
        "logistics": "运输中"
    },
    "ORD-1002": {
        "status": "pending",
        "logistics": "等待发货"
    }
}

def get_order_status(order_id: str):
    order = ORDERS.get(order_id)

    if order is None:
        return {
            "ok": False,
            "error": "ORDER_NOT_FOUND"
        }

    return {
        "ok": True,
        "order_id": order_id,
        **order
    }

def request_refund(order_id: str):
    if order_id not in ORDERS:
        return {
            "ok": False,
            "error": "ORDER_NOT_FOUND"
        }

    # 仅模拟生成审批申请，不执行退款
    return {
        "ok": True,
        "order_id": order_id,
        "status": "PENDING_APPROVAL"
    }

def build_registry():
    registry = ToolRegistry()

    order_schema = {
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "订单唯一编号"
            }
        },
        "required": ["order_id"],
        "additionalProperties": False
    }

    registry.register(Tool(
        name="get_order_status",
        description="根据订单编号查询订单状态",
        parameters=order_schema,
        handler=get_order_status,
        allowed_roles=("employee", "admin")
    ))

    registry.register(Tool(
        name="request_refund",
        description="创建模拟退款审批申请",
        parameters=order_schema,
        handler=request_refund,
        allowed_roles=("admin",)
    ))

    return registry
```

我们注册了两个工具，分别代表只读查询能力和受限的退款审批能力。

退款工具没有真正修改任何订单数据。这是为了在学习阶段保持最小权限和可控性。

### 5.4 模拟模型发起工具调用

创建 `main.py`：

```python
import json
from tools import build_registry

registry = build_registry()

# 模拟可信身份认证系统提供的角色
role = "employee"

print("可用工具：")

print(json.dumps(
    registry.list_tools(role),
    ensure_ascii=False,
    indent=2
))

# Mock LLM 返回的工具调用请求
tool_call = {
    "name": "get_order_status",
    "arguments": {
        "order_id": "ORD-1001"
    }
}

try:
    result = registry.execute(
        name=tool_call["name"],
        arguments=tool_call["arguments"],
        role=role
    )

    print("执行结果：")
    print(json.dumps(
        result,
        ensure_ascii=False,
        indent=2
    ))

except (ValueError, PermissionError) as exc:
    print(f"调用被拒绝：{exc}")
```

在终端运行：

```bash
python3 main.py
```

预期输出的执行结果：

```json
{
  "ok": true,
  "order_id": "ORD-1001",
  "status": "shipped",
  "logistics": "运输中"
}
```

注意，`role` 不属于模型生成的工具参数。真实系统应从可信的身份认证上下文获取它，不能相信模型声称自己是管理员。

### 5.5 编写单元测试

创建 `test_registry.py`：

```python
import unittest
from tools import build_registry

class RegistryTest(unittest.TestCase):

    def setUp(self):
        self.registry = build_registry()

    def test_success(self):
        result = self.registry.execute(
            "get_order_status",
            {"order_id": "ORD-1001"},
            "employee"
        )
        self.assertTrue(result["ok"])

    def test_unknown_tool(self):
        with self.assertRaises(ValueError):
            self.registry.execute(
                "unknown", {}, "employee"
            )

    def test_missing_argument(self):
        with self.assertRaises(ValueError):
            self.registry.execute(
                "get_order_status",
                {},
                "employee"
            )

    def test_wrong_type(self):
        with self.assertRaises(ValueError):
            self.registry.execute(
                "get_order_status",
                {"order_id": 1001},
                "employee"
            )

    def test_extra_argument(self):
        with self.assertRaises(ValueError):
            self.registry.execute(
                "get_order_status",
                {
                    "order_id": "ORD-1001",
                    "role": "admin"
                },
                "employee"
            )

    def test_permission(self):
        with self.assertRaises(PermissionError):
            self.registry.execute(
                "request_refund",
                {"order_id": "ORD-1001"},
                "employee"
            )

    def test_admin_refund(self):
        result = self.registry.execute(
            "request_refund",
            {"order_id": "ORD-1001"},
            "admin"
        )
        self.assertEqual(
            result["status"],
            "PENDING_APPROVAL"
        )

    def test_tool_discovery(self):
        names = [
            tool["name"]
            for tool in
            self.registry.list_tools("employee")
        ]

        self.assertNotIn("request_refund", names)

if __name__ == "__main__":
    unittest.main()
```

执行测试：

```bash
python3 -m unittest -v
```

预期测试结果：

```text
Ran 8 tests

OK
```

以上是预期结果，本次尚未实际运行这四个源码文件，因此不能将其标记为已通过测试。

## 六、深入理解：为什么需要统一工具注册？

假设未来我们的 Agent 系统同时接入 OpenAI、Claude、DeepSeek 等不同模型，并拥有数十个业务工具。

如果把业务函数直接绑定在各个模型 SDK 中，业务代码就会与供应商的调用格式产生耦合。

更合理的架构是引入适配层。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">多模型工具调用架构</div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.25em;">🧠</span>
          <span style="font-size:.86em;font-weight:600;">OpenAI</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.25em;">🧠</span>
          <span style="font-size:.86em;font-weight:600;">Claude</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.25em;">🧠</span>
          <span style="font-size:.86em;font-weight:600;">DeepSeek</span>
        </div>
      </div></div><svg viewBox="0 0 300 35" width="100%">
    <path d="M50 0 V16 H250 V0 M150 0 V32" fill="none" stroke="currentColor" opacity=".5" stroke-width="1.5"></path>
    <path d="M145 26 L150 32 L155 26" stroke="currentColor" fill="none"></path>
  </svg><div class="d-box d-center" style="background:var(--d-panel2);border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Model Adapter</strong></p><div class="d-caption">供应商协议转换与工具调用解析</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-center" style="background:#2563eb15;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>统一 Tool Registry</strong></p><div class="d-caption">内部工具定义、发现与管理</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Tool Executor</strong></p><div class="d-caption">统一鉴权、校验、执行、审计</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">内部 API</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">数据库</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">MCP 服务</span>
        </div>
      </div></div></div>
```

这样设计之后，更换大模型供应商主要涉及模型适配层，而不必为每个模型重新实现订单查询、知识库检索和企业业务接口。

这属于软件工程中的关注点分离、依赖倒置与适配器模式在 Agent 系统中的应用。

当然，不同模型支持的工具能力、Schema 子集和调用行为可能存在差异。统一接口并不意味着这些差异会自动消失。

## 七、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">Day19 实践验收清单</div><div style="flex:1;min-width:4px"></div><span style="color:var(--d-t2);font-size:.86em;">0/7</span></div><div class="d-box d-bar" style="background:#88888825;height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16A34A;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **实现工具注册中心**
      <div class="d-caption">运行 main.py，成功查询 ORD-1001。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **新增物流查询工具**
      <div class="d-caption">注册 get_logistics，并能通过工具名称调用。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **完成异常测试**
      <div class="d-caption">缺少参数、类型错误、额外参数均被拒绝。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **验证权限隔离**
      <div class="d-caption">普通员工不能调用退款申请工具。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **验证重复注册**
      <div class="d-caption">同名工具重复注册时抛出异常。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：工具执行审计**
      <div class="d-caption">记录工具名、调用结果、耗时和 trace_id，不记录敏感数据。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：参数约束增强**
      <div class="d-caption">增加枚举、字符串长度或数值范围校验。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="- [ ] 实现工具注册中心：运行 main.py，成功查询 ORD-1001。
- [ ] 新增物流查询工具：注册 get_logistics，并能通过工具名称调用。
- [ ] 完成异常测试：缺少参数、类型错误、额外参数均被拒绝。
- [ ] 验证权限隔离：普通员工不能调用退款申请工具。
- [ ] 验证重复注册：同名工具重复注册时抛出异常。
- [ ] 选做：工具执行审计：记录工具名、调用结果、耗时和 trace_id，不记录敏感数据。
- [ ] 选做：参数约束增强：增加枚举、字符串长度或数值范围校验。"><span class="d-icon" style="font-size:0.9em;">⧉</span> 复制作业完成记录</button></div>
```

必做部分全部通过，才算达到今天的实践验收标准。请保留源码和测试输出，提交后再进行代码评审与作业批改。

## 八、课后自测

提交自测

## 九、本课知识结构总结

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#2563eb18;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Agent 工具体系</div></div><svg viewBox="0 0 320 28" width="100%">
    <path d="M160 0 V12 H40 V28 M120 12 V28 M200 12 V28 M280 12 V28 M160 12 H280" stroke="currentColor" opacity=".45" fill="none"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(4,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.25em;">🔧</span>
          <span style="font-size:.86em;font-weight:600;">Tool</span>
          <span style="color:var(--d-t2);font-size:.86em;">能力实现</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.25em;">📄</span>
          <span style="font-size:.86em;font-weight:600;">Schema</span>
          <span style="color:var(--d-t2);font-size:.86em;">参数契约</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.25em;">◆</span>
          <span style="font-size:.86em;font-weight:600;">Registry</span>
          <span style="color:var(--d-t2);font-size:.86em;">注册发现</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.25em;">▶️</span>
          <span style="font-size:.86em;font-weight:600;">Executor</span>
          <span style="color:var(--d-t2);font-size:.86em;">安全执行</span>
        </div>
      </div></div><hr class="d-divider"/><div class="d-caption">企业级工具体系的横向保障</div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">权限隔离</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">人工审批</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">审计日志</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">参数校验</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">异常处理</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;">版本管理</span>
        </div>
      </div></div></div>
```

今天最需要掌握的四句话是：Tool 定义能力，Schema 描述契约，Registry 管理能力，Executor 控制执行。

模型可以参与工具选择，但不能成为企业权限控制的最终裁决者。

## 十、参考学习资料

本课使用稳定的 Python 标准库和自定义工具协议，不涉及需要实时核对版本的模型 SDK。以下是进一步阅读的官方资料入口，本次未进行在线版本核验。

| 资料 | 学习内容 |
|---|---|
| [JSON Schema 官方文档](https://json-schema.org/understanding-json-schema/) | 参数契约与校验 |
| [Python dataclasses](https://docs.python.org/3.11/library/dataclasses.html) | 工具元数据建模 |
| [Python unittest](https://docs.python.org/3.11/library/unittest.html) | 单元测试 |
| [OpenAI Function Calling](https://platform.openai.com/docs/guides/function-calling) | 模型工具调用 |
| [MCP 官方文档](https://modelcontextprotocol.io/) | 标准化工具接入 |

## 参考答案

| 题号 | 答案 | 核心知识点 |
|---|---|---|
| 1 | B | Schema 描述工具契约 |
| 2 | C | 可信执行层负责实际调用 |
| 3 | C | 参数校验不能替代鉴权 |
| 4 | A | 注册中心维护工具映射 |
| 5 | C | 适配层降低供应商耦合 |
