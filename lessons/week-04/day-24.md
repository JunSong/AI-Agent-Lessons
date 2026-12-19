---
lesson: 24
week: 4
day: 3
title: "Agent 工具执行层（Tool Execution Layer）"
duration: "65分钟"
license: CC-BY-NC-SA-4.0
---
# 第 24 课：Agent 工具执行层（Tool Execution Layer）
```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">W4 · Day3｜Agent 工程开发</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计学习时间：65分钟</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>24 / 84</strong></p></div>
```

28.6% · 从模型调用走向真实业务执行

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:var(--d-t2);">📄</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>本节课程下载</strong><br/><a href="sandbox:/mnt/data/Day24-工具执行层.md" target="_blank" rel="noopener">完整 Markdown 课程文档</a><br/><a href="sandbox:/mnt/data/tool_layer.py" target="_blank" rel="noopener">Python 实践源码</a></p><div class="d-caption">已实际运行源码，6项单元测试全部通过。</div></div></div>
```

上一节课，我们学习了如何封装 LLM SDK，让 Agent 不再直接依赖某个模型供应商。

今天，我们要解决 Agent 系统中另一个非常重要的问题：如何让大语言模型安全、可靠地操作真实业务系统？

假设你开发了一个企业客服 Agent，它能够查询订单、修改地址、申请退款。如果模型错误地理解了用户意图，或者用户故意诱导模型执行越权操作，系统应该怎么办？

这就是工具执行层存在的意义。

## 一、学习目标

- 理解 Tool Calling 与 Tool Execution 的区别，以及模型与业务系统之间的信任边界。
- 掌握工具注册、参数校验、权限检查、租户隔离和结果标准化的设计原理。
- 使用 Python 实现一个默认拒绝未知工具、支持权限检查的只读工具执行器，并通过自动化测试验证。

| 学习环节 | 时间 |
|---|---|
| 核心理论与架构 | 25分钟 |
| 企业案例 | 10分钟 |
| 编码实践 | 25分钟 |
| 自测与总结 | 5分钟 |

## 二、为什么需要独立的工具执行层？

### 2.1 传统软件与 Agent 软件的区别

在传统软件开发中，程序执行路径通常由开发人员提前确定。

例如，一个订单查询接口：

```python
def query_order(order_id):
    return order_service.get_order(order_id)
```

开发人员明确知道这个函数会调用哪个服务。

但是在 Agent 系统中，模型可能根据用户输入动态决定调用什么工具、传入什么参数，以及是否继续调用其他工具。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>传统软件</strong>

        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">用户请求</span></div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">预定义业务逻辑</span></div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">固定函数调用</span></div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div>

        <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">业务系统</span></div>

      <div class="d-caption">开发人员决定执行路径</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>Agent 软件</strong>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">用户请求</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-center" style="background:#2563eb15;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">LLM 动态选择工具</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-center" style="background:#0d948815;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">工具执行层</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">业务系统</div>
      <div class="d-caption">模型提出执行建议，程序控制执行</div>
    </div>
  </div></div>
```

这意味着 Agent 引入了一种新的不确定性：**调用路径和参数可能由概率模型生成。**

因此，我们必须在模型与真实业务系统之间建立一个确定性的控制层。

### 2.2 Tool Calling 不等于 Tool Execution

这两个概念非常容易混淆。

| 对比项 | Tool Calling | Tool Execution |
|---|---|---|
| 中文含义 | 工具调用请求 | 工具实际执行 |
| 主要参与者 | 大语言模型 | 应用程序 |
| 主要职责 | 选择工具、生成参数 | 校验、授权、执行 |
| 是否操作真实数据 | 不一定 | 可能 |
| 是否具备授权能力 | 否 | 根据系统规则判断 |
| 是否存在业务副作用 | 请求本身通常没有 | 可能存在 |

例如，模型生成了下面的工具调用请求：

```json
{
  "name": "get_order",
  "arguments": {
    "order_id": "A100"
  }
}
```

这只意味着模型认为应该查询订单 A100。

它并不意味着：

- 当前用户有权查询这个订单。
- 这个订单一定存在。
- 工具参数一定正确。
- 应用程序必须执行这个请求。

模型提出建议，应用程序负责判断。

## 三、工具执行层的完整架构

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#2563eb12;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Agent Runtime / LLM</strong></p><div class="d-caption">生成工具名称与参数</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Tool Execution Layer</div><div class="d-box" style="background:#0d94880c;border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>1. 工具注册表</strong></p><div class="d-caption">查找允许调用的工具</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">↓</span></div><div class="d-box" style="background:#0d94880c;border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>2. 权限检查</strong></p><div class="d-caption">确认当前身份是否有权执行</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">↓</span></div><div class="d-box" style="background:#0d94880c;border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>3. 参数校验</strong></p><div class="d-caption">检查类型、格式、允许字段</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">↓</span></div><div class="d-box" style="background:#0d94880c;border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>4. 执行控制</strong></p><div class="d-caption">租户隔离、超时、并发限制</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">↓</span></div><div class="d-box" style="background:#0d94880c;border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>5. 结果标准化</strong></p><div class="d-caption">统一成功与失败响应</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">↓</span></div><div class="d-box" style="background:#0d94880c;border-radius:6px;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>6. 执行记录</strong></p><div class="d-caption">调用ID、耗时、结果码</div></div></div><svg viewBox="0 0 320 32" width="100%">
    <path d="M160 0 V14 H53 V32 M160 14 V32 M160 14 H267 V32" fill="none" stroke="currentColor" opacity=".5"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🗄️</span>
          <span style="font-size:.86em;">数据库</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🖥️</span>
          <span style="font-size:.86em;">业务 API</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">📁</span>
          <span style="font-size:.86em;">文件系统</span>
        </div>
      </div></div><div class="d-caption">完整目标架构。本课实现注册、授权、参数校验、租户隔离与基础结果封装。</div></div>
```

工具执行层不仅仅是一个函数调用器，它还是 Agent 系统的重要安全边界。

## 四、六个核心模块的底层原理

### 4.1 工具注册表（Tool Registry）

假设系统提供三个工具：

| 工具名称 | 对应函数 | 所需权限 |
|---|---|---|
| get_order | 查询订单 | orders:read |
| get_ticket | 查询工单 | tickets:read |
| create_ticket | 创建工单 | tickets:write |

工具注册表负责建立工具名称与实际函数之间的映射关系。

```python
REGISTRY = {
    "get_order": get_order,
    "get_ticket": get_ticket
}
```

当模型请求调用 `get_order` 时，程序通过注册表找到对应的函数。

如果模型请求一个没有注册的工具，则直接拒绝。

为什么不直接使用 `eval()` 或根据模型生成的名称动态导入模块？

因为模型输出属于不可信输入。将其直接转换为可执行代码，可能使模型获得远超预期的执行能力。

注册表实际上是一种允许列表机制：**只有开发者明确注册的工具，才有机会进入执行流程。**

但注册成功并不意味着已经授权。

### 4.2 参数校验（Argument Validation）

在前面的课程中，我们学习过 JSON Schema。

例如，一个订单查询工具的参数定义可以是：

```json
{
  "type": "object",
  "properties": {
    "order_id": {
      "type": "string",
      "pattern": "^[A-Z][0-9]{3}$"
    }
  },
  "required": ["order_id"],
  "additionalProperties": false
}
```

它规定了参数必须是对象、订单号必须符合格式要求，并且不能包含额外字段。

| 模型生成的参数 | 校验结果 |
|---|---|
| `{"order_id":"A100"}` | 通过 |
| `{"order_id":100}` | 拒绝：类型错误 |
| `{}` | 拒绝：缺少字段 |
| `{"order_id":"abc"}` | 拒绝：格式错误 |
| `{"order_id":"A100","tenant":"t2"}` | 拒绝：额外字段 |

即使模型供应商支持严格的结构化输出，应用程序也不应该完全省略自己的参数校验。

模型端约束与服务端校验是不同层次的保护机制。

### 4.3 权限检查（Authorization）

参数合法，并不代表用户有权执行操作。

例如，下面的请求完全符合参数规范：

```json
{
  "order_id": "A100"
}
```

但是如果当前用户没有 `orders:read` 权限，系统仍然必须拒绝执行。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">📄</span>
        <strong>参数校验</strong>
        <div class="d-caption">请求格式是否正确？</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon">🛡️</span>
        <strong>权限校验</strong>
        <div class="d-caption">当前用户是否有权执行？</div>
      </div>
    </div></div><svg viewBox="0 0 320 42" width="100%">
    <path d="M80 0 V14 H160 V42 M240 0 V14 H160" stroke="currentColor" fill="none" opacity=".5"></path>
    <circle cx="160" cy="14" r="9" fill="#64748b"></circle>
    <text x="160" y="18" fill="white" text-anchor="middle" font-size="10">&amp;</text>
  </svg><div class="d-box d-center" style="background:#0d948815;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>两项均通过后，才允许进入业务执行</strong></p></div></div>
```

在企业 Agent 中，权限应该来自可信的认证上下文，而不是来自模型生成的消息。

例如：

```python
identity = {
    "user_id": "U001",
    "tenant_id": "t1",
    "scopes": ["orders:read"]
}
```

生产环境中的身份信息应该由认证中间件根据有效凭证生成。

不能因为模型说自己是管理员，就赋予它管理员权限。

### 4.4 租户隔离（Tenant Isolation）

假设一个 SaaS 系统服务于两家企业。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <div class="d-row" style=""><span class="d-icon">🏢</span> <strong>企业 A</strong></div>
      <div class="d-caption">tenant = t1</div>
      <div class="d-box" style="background:#2563eb12;border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <strong>订单 A100</strong>
        <span style="font-size:.86em;">状态：已发货</span>
      </div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <div class="d-row" style=""><span class="d-icon">🏢</span> <strong>企业 B</strong></div>
      <div class="d-caption">tenant = t2</div>
      <div class="d-box" style="background:#d9770612;border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <strong>订单 A100</strong>
        <span style="font-size:.86em;">状态：待发货</span>
      </div>
    </div>
  </div></div>
```

两家企业可能拥有相同编号的订单，但它们属于不同的数据空间。

如果我们只根据订单编号查询：

```sql
SELECT * FROM orders
WHERE order_id = ?
```

就可能产生跨租户数据泄露。

正确的查询方式应该包含可信的租户范围：

```sql
SELECT * FROM orders
WHERE tenant_id = ?
AND order_id = ?
```

其中 `tenant_id` 必须来自认证上下文，而不是模型生成的工具参数。

这也是企业级 Agent 与个人聊天助手的重要区别之一。

### 4.5 执行控制（Execution Control）

工具通过校验后，也不能毫无限制地运行。

企业系统通常还需要控制：

| 控制机制 | 解决的问题 |
|---|---|
| Timeout | 工具长时间没有响应 |
| Rate Limit | 工具被过于频繁地调用 |
| Concurrency Limit | 并发调用耗尽资源 |
| Idempotency | 重复请求导致重复业务操作 |
| Human Approval | 高风险操作缺少人工授权 |
| Result Size Limit | 工具返回大量数据撑爆上下文 |

这里需要特别理解超时与幂等性之间的关系。

假设 Agent 调用了退款 API，但等待响应时发生网络超时。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 230" width="100%">

      <rect x="11" y="5" width="88" height="32" rx="6" fill="#64748b18" stroke="#64748b"></rect>
      <text x="55" y="25" text-anchor="middle" font-size="12" fill="currentColor">Agent</text>
      <path d="M55 37 V220" stroke="currentColor" opacity=".3" stroke-dasharray="4 4"></path>

      <rect x="126" y="5" width="88" height="32" rx="6" fill="#64748b18" stroke="#64748b"></rect>
      <text x="170" y="25" text-anchor="middle" font-size="12" fill="currentColor">退款服务</text>
      <path d="M170 37 V220" stroke="currentColor" opacity=".3" stroke-dasharray="4 4"></path>

      <rect x="241" y="5" width="88" height="32" rx="6" fill="#64748b18" stroke="#64748b"></rect>
      <text x="285" y="25" text-anchor="middle" font-size="12" fill="currentColor">数据库</text>
      <path d="M285 37 V220" stroke="currentColor" opacity=".3" stroke-dasharray="4 4"></path>

    <path d="M55 70 H170 L163 66 M170 70 L163 74" stroke="currentColor" fill="none"></path>
    <text x="112" y="62" text-anchor="middle" font-size="11" fill="currentColor">申请退款</text>
    <path d="M170 105 H285 L278 101 M285 105 L278 109" stroke="currentColor" fill="none"></path>
    <text x="227" y="97" text-anchor="middle" font-size="11" fill="currentColor">提交事务</text>
    <path d="M285 138 H170 L177 134 M170 138 L177 142" stroke="#16a34a" fill="none"></path>
    <text x="227" y="130" text-anchor="middle" font-size="11" fill="#16a34a">退款已完成</text>
    <path d="M170 173 H90" stroke="#dc2626" stroke-dasharray="4 3"></path>
    <path d="M78 166 L90 178 M90 166 L78 178" stroke="#dc2626" stroke-width="2"></path>
    <text x="128" y="163" font-size="11" fill="#dc2626" text-anchor="middle">响应丢失</text>
    <rect x="8" y="190" width="95" height="28" rx="5" fill="#dc262615" stroke="#dc2626"></rect>
    <text x="55" y="208" font-size="11" text-anchor="middle" fill="currentColor">Agent 超时</text>
  </svg><div class="d-caption">Agent 没有收到成功响应，但业务操作可能已经完成。</div></div>
```

如果 Agent 因为超时而直接再次申请退款，就可能造成重复退款。

因此：

**超时不等于执行失败，更不等于业务操作没有发生。**

对于写操作，需要使用幂等键、状态查询、结果对账等机制，避免盲目重试。

本节课暂时只实现只读工具，不开放退款等写操作。

### 4.6 工具结果标准化

不同业务系统可能返回完全不同的响应格式。

工具执行层应该尽量为上层 Agent 提供统一的结果契约。

成功响应：

```json
{
  "ok": true,
  "data": {
    "status": "已发货"
  }
}
```

失败响应：

```json
{
  "ok": false,
  "code": "FORBIDDEN"
}
```

常见的结果码包括：

| 结果码 | 含义 |
|---|---|
| UNKNOWN_TOOL | 未注册工具 |
| INVALID_ARGS | 参数不合法 |
| FORBIDDEN | 没有执行权限 |
| NOT_FOUND | 当前范围内找不到资源 |
| TIMEOUT | 执行等待超时 |
| INTERNAL_ERROR | 内部执行异常 |

后两项属于后续生产化扩展，本课尚未实现。

工具结果也属于不可信数据。例如，网页检索工具返回的内容可能包含诱导 Agent 执行其他操作的文字。

这些文字不应该获得系统指令的权限。

## 五、企业案例：客服订单查询 Agent

假设一名客服人员提出以下请求：

> 帮我查询订单 A100 的物流状态。

完整执行过程如下。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">👤</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>客服提交请求</strong></p><div class="d-caption">查询订单 A100</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🧠</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Agent 理解任务</strong></p><div class="d-caption">判断需要调用订单查询工具</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">💻</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>模型生成 Tool Call</strong></p><div class="d-caption">get_order(order_id="A100")</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:#0d948815;width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🛡️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>工具执行层检查</strong></p><div class="d-caption">工具注册、权限、参数、租户</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">🗄️</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>订单系统返回数据</strong></p><div class="d-caption">企业 A 的订单状态：已发货</div></div></div><div class="d-box" style="padding:calc(var(--d-unit) * 1);"><span class="d-icon" style="font-size:0.9em;color:var(--d-t2);">↓</span></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*3);"><div class="d-box d-dot d-center" style="background:var(--d-panel2);width:44px;height:44px;display:inline-flex;align-items:center;justify-content:center;border-radius:8px;text-align:center;"><span class="d-icon" style="font-size:1.5em;">○</span></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Agent 生成回复</strong></p><div class="d-caption">该订单已发货</div></div></div></div>
```

在这个案例中，Agent 可以理解客服的自然语言、选择查询工具、获取授权范围内的数据，并生成客服回复。

但它不能自行修改订单、执行退款、访问其他企业的数据或提升自己的权限。

这些限制应该由程序实现，而不能仅仅依靠 Prompt 中的一句“请不要越权”。

## 六、交互实验：模拟工具执行器

下面是本节课工具执行逻辑的交互模拟。你可以尝试不同身份、权限、工具和参数组合，观察执行器为什么允许或拒绝请求。

Tool Execution Playground
当前认证身份所属租户

- 企业 A

- 企业 B

- 企业 C

- 拥有 orders:read 权限

模型选择的工具

模型生成的 JSON 参数

```widget
<div class="d-row" style="flex-wrap:wrap;"><button class="d-btn d-btn-outline" type="button"  data-bsid="b1">正常参数</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b2">类型错误</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b3">尝试跨租户</button></div>
```

执行模拟工具请求

纯本地教学模拟，不连接真实订单系统，不产生业务副作用。

建议重点观察：即使订单号相同，切换认证租户后，也只能查询到对应租户的数据。

## 七、动手实践：实现工具执行层

本次不引入 LangChain、LangGraph 等框架，先用 Python 标准库实现核心原理。

```widget
<div class="d-row" style=""><span class="d-icon">📁</span><p class="d-p"><strong>day24-tool-execution/</strong></p></div>
```

```widget
<div class="d-row" style=""><div class="d-box" style="width:12px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box" style=""><p class="d-p"><strong>tool_layer.py</strong></p><div class="d-caption">身份上下文、工具注册、执行器与单元测试</div></div></div>
```

运行要求为 Python 3.11+，不需要安装第三方依赖，也不需要 API Key。本课使用固定工具请求模拟模型输出。

### 7.1 定义可信身份上下文

```python
from dataclasses import dataclass
import re
import unittest

@dataclass(frozen=True)
class Identity:
    tenant: str
    scopes: frozenset[str]
```

这里使用 `frozen=True`，避免身份对象的字段被普通赋值操作修改。

使用 `frozenset` 保存权限集合，则是为了便于权限检查并避免集合内容被修改。

但需要注意，不可变对象本身不代表身份已经认证。身份的真实性仍然需要由服务端认证机制保证。

### 7.2 实现模拟订单系统

```python
ORDERS = {
    ("t1", "A100"): "已发货",
    ("t2", "A100"): "待发货"
}

def get_order(identity, order_id):

    status = ORDERS.get(
        (identity.tenant, order_id)
    )

    if status is None:
        return {
            "ok": False,
            "code": "NOT_FOUND"
        }

    return {
        "ok": True,
        "data": {
            "status": status
        }
    }
```

这里使用 `(tenant, order_id)` 作为字典的联合键，模拟数据库中的租户隔离查询。

注意，`get_order` 不接受模型传入的租户参数，而是使用可信身份上下文中的租户信息。

### 7.3 建立工具注册表

```python
REGISTRY = {
    "get_order": (
        "orders:read",
        get_order
    )
}
```

每个注册项包含工具名称、所需权限和实际执行函数。

这相当于一个非常基础的工具元数据注册机制。

### 7.4 实现核心执行器

```python
def execute(identity, name, args):

    # 1. 检查工具是否注册
    if (
        not isinstance(name, str)
        or name not in REGISTRY
    ):
        return {
            "ok": False,
            "code": "UNKNOWN_TOOL"
        }

    scope, handler = REGISTRY[name]

    # 2. 检查权限
    if scope not in identity.scopes:
        return {
            "ok": False,
            "code": "FORBIDDEN"
        }

    # 3. 检查参数
    if (
        not isinstance(args, dict)
        or set(args) != {"order_id"}
        or not isinstance(
            args["order_id"], str
        )
        or not re.fullmatch(
            r"[A-Z][0-9]{3}",
            args["order_id"]
        )
    ):
        return {
            "ok": False,
            "code": "INVALID_ARGS"
        }

    # 4. 执行业务函数
    return handler(identity, **args)
```

这就是今天最核心的代码。

它遵循默认拒绝原则：只有明确注册、拥有权限、参数合法的请求，才能进入业务函数。

这里为了教学简单，将订单参数校验直接写在执行器中。将来增加其他工具时，需要为每个工具注册独立的参数验证器，而不是继续在 `execute()` 中堆积大量条件判断。

## 八、运行工具执行器

创建一个具有订单读取权限的身份：

```python
identity = Identity(
    tenant="t1",
    scopes=frozenset({"orders:read"})
)
```

模拟大模型提出工具调用请求：

```python
result = execute(
    identity,
    "get_order",
    {"order_id": "A100"}
)

print(result)
```

预期输出：

```python
{
    "ok": True,
    "data": {
        "status": "已发货"
    }
}
```

如果模型试图在参数中指定其他租户：

```python
result = execute(
    identity,
    "get_order",
    {
        "order_id": "A100",
        "tenant": "t2"
    }
)

print(result)
```

预期输出：

```python
{
    "ok": False,
    "code": "INVALID_ARGS"
}
```

模型不能通过增加额外参数来改变当前身份的数据访问范围。

## 九、编写自动化测试

一个企业 Agent 的工具执行层，不仅需要测试正常执行，还必须测试拒绝执行的场景。

文件中已经包含以下六项测试。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">本次实际测试结果</div><div class="d-title" style="font-size:1.55em">6 / 6 通过</div></div><span class="d-icon" style="color:#16a34a;">✅</span></div><hr class="d-divider"/><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>test_allowed</strong></p><div class="d-caption">授权用户正常查询订单</div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>test_tenant</strong></p><div class="d-caption">不同租户获得各自的订单数据</div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>test_denied</strong></p><div class="d-caption">无权限用户被拒绝</div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>test_injection</strong></p><div class="d-caption">额外租户参数被拒绝</div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>test_unknown</strong></p><div class="d-caption">未注册退款工具被拒绝</div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>test_missing</strong></p><div class="d-caption">其他租户资源不可见</div></div><span style="color:#16a34a;font-size:.86em;">PASS</span></div><hr class="d-divider"/><div class="d-caption">实际验证环境：Python 3.13.5。源码按 Python 3.11+ 兼容语法编写，但未单独在 3.11 环境运行。</div></div>
```

例如，越权参数测试的源码如下：

```python
class Tests(unittest.TestCase):

    def test_injection(self):

        identity = Identity(
            "t1",
            frozenset({"orders:read"})
        )

        result = execute(
            identity,
            "get_order",
            {
                "order_id": "A100",
                "tenant": "t2"
            }
        )

        self.assertEqual(
            result["code"],
            "INVALID_ARGS"
        )
```

按上文步骤创建代码文件后，在终端运行：

```bash
python3 tool_layer.py -v
```

本次实际运行结果：

```text
test_allowed ... ok
test_denied ... ok
test_injection ... ok
test_missing ... ok
test_tenant ... ok
test_unknown ... ok

Ran 6 tests in 0.000s

OK
```

这些测试验证的是工具执行层的工程行为，而不是模型选择工具的准确率。

## 十、如何从教学版本演进到生产版本？

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box" style="background:#2563eb12;border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>阶段一：最小执行器（本课）</strong></p><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">工具注册</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">权限检查</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">参数校验</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">租户隔离</span></div></div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>阶段二：可靠执行</strong></p><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">独立验证器</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">异常转换</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">执行超时</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">并发限制</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">结果大小限制</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">调用记录</span></div></div></div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>阶段三：企业级治理</strong></p><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">RBAC 权限体系</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">人工审批</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">幂等与对账</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">审计日志</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">沙箱隔离</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">敏感数据保护</span></div></div></div></div></div>
```

本课的执行器还不是生产可用的企业级执行器。

特别是超时控制，不能简单地使用线程池等待超时，就认为后台工具已经停止运行。Python 中正在运行的线程通常不能通过取消 Future 强制终止。

真实远程工具应该配置网络截止时间；需要强制隔离的任务，则应考虑独立进程或其他沙箱机制。

后续课程会逐步补齐这些能力。

## 十一、每日作业与验收标准

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第24课作业清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/7</div></div><div class="d-box d-bar" style="background:#88888825;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行本课完整源码**
      <div class="d-caption">六项现有单元测试全部通过。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加非法订单号测试**
      <div class="d-caption">传入 abc，返回 INVALID_ARGS。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：增加非字典参数测试**
      <div class="d-caption">传入列表或字符串，返回 INVALID_ARGS。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：记录实际运行结果**
      <div class="d-caption">保存测试输出，并说明权限检查与参数检查的区别。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：新增 get_ticket 工具**
      <div class="d-caption">为新工具配置独立验证器及 tickets:read 权限。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：增加工具调用日志**
      <div class="d-caption">记录调用ID、工具名、耗时和结果码，不记录敏感参数。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：接入此前的 FastAPI 服务**
      <div class="d-caption">身份由服务端可信认证上下文提供，而非请求中的任意租户字段。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="第24课作业记录
- [ ] 运行本课完整源码：六项现有单元测试全部通过。
- [ ] 增加非法订单号测试：传入 abc，返回 INVALID_ARGS。
- [ ] 增加非字典参数测试：传入列表或字符串，返回 INVALID_ARGS。
- [ ] 记录实际运行结果：保存测试输出，并说明权限检查与参数检查的区别。
- [ ] 新增 get_ticket 工具：为新工具配置独立验证器及 tickets:read 权限。
- [ ] 增加工具调用日志：记录调用ID、工具名、耗时和结果码，不记录敏感参数。
- [ ] 接入此前的 FastAPI 服务：身份由服务端可信认证上下文提供，而非请求中的任意租户字段。"><span class="d-icon" style="font-size:0.9em;">⧉</span> 复制验收记录</button></div>
```

完成作业后，建议提交修改后的源码和测试运行记录。我会根据实际提交内容进行批改，而不是仅根据完成勾选判断你是否掌握了知识。

## 十二、课后自测

提交自测

## 十三、本课知识总结

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#2563eb12;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Tool Execution Layer</div><div class="d-caption">模型与真实业务系统之间的控制边界</div></div><svg viewBox="0 0 320 30" width="100%">
    <path d="M160 0 V12 H53 V30 M160 12 V30 M160 12 H267 V30" stroke="currentColor" opacity=".5" fill="none"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **执行契约**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">工具注册</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">参数校验</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">结果标准化</span></div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **安全边界**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">身份认证</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">权限检查</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">租户隔离</span></div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **可靠性**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">超时控制</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">幂等机制</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">审计记录</span></div>

        </div>
      </div></div></div>
```

今天最值得记住的一句话：

**大语言模型负责提出行动建议，工具执行层负责决定这些行动是否被允许，以及如何安全地执行。**

一个可靠的企业 Agent，不应该建立在模型永远正确、永远听话的假设之上。

## 十四、参考资料

```widget
<div class="d-box" style=""><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="https://docs.python.org/3.11/library/dataclasses.html" target="_blank" rel="noopener">Python 3.11 — dataclasses</a></strong></p><div class="d-caption">数据类与 frozen 参数的行为。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="https://docs.python.org/3.11/library/unittest.html" target="_blank" rel="noopener">Python 3.11 — unittest</a></strong></p><div class="d-caption">标准库单元测试框架。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="https://owasp.org/API-Security/editions/2023/en/0x11-t10/" target="_blank" rel="noopener">OWASP API Security Top 10 — 2023</a></strong></p><div class="d-caption">对象级授权、身份认证、资源消耗与功能级授权等安全问题。</div></div></div></div>
```

以上为延伸阅读资料，本次未进行实时网页检索。本课不依赖变化频繁的模型 SDK，核心实践源码已经实际运行验证。

## 参考答案

| 题号 | 答案 | 知识点 |
|---|---|---|
| 1 | B | 参数校验不等于授权 |
| 2 | C | 可信身份上下文 |
| 3 | A | 工具允许列表 |
| 4 | B | 超时与业务副作用 |
| 5 | C | 工程测试的能力边界 |
