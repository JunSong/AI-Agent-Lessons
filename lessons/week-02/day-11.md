---
lesson: 11
week: 2
day: 4
title: "Tool Calling——大模型如何调用外部工具？"
license: CC-BY-NC-SA-4.0
---
# 第 11 课：Tool Calling——大模型如何调用外部工具？

```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">W2 · Day 4 · AI Agent 从零到企业实战</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>11 / 84 课</strong></p></div>
```

```widget
<div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
    <div class="d-caption">学习时间</div>
    <strong>75 分钟</strong>
  </div><div class="d-grid-item">
    <div class="d-caption">学习难度</div>
    <strong>基础进阶</strong>
  </div><div class="d-grid-item">
    <div class="d-caption">实践项目</div>
    <strong>企业工具执行器</strong>
  </div></div>
```

上一课，我们通过任务分解、阶段校验和确定性业务规则，实现了一个固定的工单处理流水线。

今天，我们要解决 AI Agent 中一个非常核心的问题：**如何让大模型不只是回答问题，还能够使用外部系统完成任务？**

Tool Calling 是理解现代 AI Agent、MCP、Agent Harness 等技术的重要基础。

## 一、学习目标

- 理解 Tool Calling 的底层原理、消息协议，以及模型与工具执行器之间的关系。
- 掌握工具定义、参数 Schema、工具注册、权限校验和执行结果回传。
- 使用 Python 实现一个支持工单查询、计算器、异常处理和有限调用循环的工具调用系统。

## 二、为什么大模型需要工具？

假设你开发了一个企业内部 AI 助手，员工向它提出以下问题：

> 帮我查询 IT-1001 工单的最新处理状态。

普通大模型即使具备非常丰富的知识，也不一定知道这张工单的真实状态。

因为工单数据存储在公司的业务数据库中，而不是模型参数中。

| 用户需求 | 单独使用 LLM 的局限 |
|---|---|
| 查询今天的销售额 | 无法直接读取企业数据库 |
| 查询工单状态 | 不知道实时业务数据 |
| 计算复杂金额 | 可能产生计算错误 |
| 创建审批单 | 无法直接操作业务系统 |
| 查询服务器状态 | 无法直接访问监控系统 |
| 查询当前天气 | 缺少实时气象数据 |

解决这个问题的方式之一，就是让模型能够提出工具调用请求，由外部程序完成真实操作。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 290" width="100%">
    <rect x="90" y="8" width="160" height="35" rx="7" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
    <text x="170" y="30" font-size="13" text-anchor="middle" fill="currentColor">用户提出业务需求</text>
    <path d="M170 43 V65 l-4 -5 m4 5 l4 -5" stroke="#94a3b8" fill="none"></path>
    <rect x="70" y="65" width="200" height="56" rx="8" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
    <text x="170" y="86" font-size="14" font-weight="bold" text-anchor="middle" fill="currentColor">大语言模型</text>
    <text x="170" y="105" font-size="11" text-anchor="middle" fill="currentColor">理解意图、选择工具、生成参数</text>
    <path d="M135 121 V151 l-4 -5 m4 5 l4 -5 M205 151 V121 l-4 5 m4 -5 l4 5" stroke="#94a3b8" fill="none"></path>
    <text x="127" y="140" font-size="9" text-anchor="end" fill="currentColor">调用请求</text>
    <text x="213" y="140" font-size="9" fill="currentColor">执行结果</text>
    <rect x="60" y="151" width="220" height="52" rx="8" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="170" y="172" font-size="14" font-weight="bold" text-anchor="middle" fill="currentColor">应用程序 / 工具执行器</text>
    <text x="170" y="189" font-size="11" text-anchor="middle" fill="currentColor">参数校验、权限检查、执行控制</text>
    <path d="M170 203 V220 H55 V235 M170 220 V235 M170 220 H285 V235" stroke="#94a3b8" fill="none"></path>

      <rect x="5" y="235" width="100" height="40" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
      <text x="55" y="259" font-size="12" text-anchor="middle" fill="currentColor">数据库</text>

      <rect x="120" y="235" width="100" height="40" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
      <text x="170" y="259" font-size="12" text-anchor="middle" fill="currentColor">业务 API</text>

      <rect x="235" y="235" width="100" height="40" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
      <text x="285" y="259" font-size="12" text-anchor="middle" fill="currentColor">本地函数</text>

  </svg><div class="d-caption">模型负责理解和决策，应用程序负责受控执行，外部系统提供真实数据与操作能力。</div></div>
```

## 三、Tool Calling 的底层原理

### 3.1 大模型真的会调用 Python 函数吗？

对于由客户端应用管理的函数工具，答案是：**模型本身并不直接执行你的 Python 函数。**

从第二课学习的大模型生成原理来看，模型的基础能力仍然是根据上下文生成输出。

不同之处在于，支持工具调用的模型可以生成具有特定结构的工具调用请求，模型服务再将其解析成 API 定义的响应对象。

例如，用户提出：

> 帮我查询 IT-1001 工单。

模型可能返回如下调用请求：

```json
{
  "type": "function_call",
  "call_id": "call_001",
  "name": "get_ticket",
  "arguments": "{\"ticket_id\":\"IT-1001\"}"
}
```

这不是函数执行结果，而是模型提出的执行请求。

真正执行函数的是应用程序：

```python
result = get_ticket(ticket_id="IT-1001")
```

然后，应用程序将查询结果返回给模型，让模型根据真实数据组织最终回答。

OpenAI 官方 Function Calling 文档也将客户端函数调用描述为模型请求、应用执行、结果回传和后续模型响应组成的多阶段过程。

### 3.2 为什么不直接让模型生成 Python 代码？

假设我们允许模型生成任意 Python 代码，并直接执行：

```python
exec(model_output)
```

这种设计存在严重的安全问题，因为生成内容可能访问文件、网络、环境变量或者其他系统资源。

Tool Calling 的重要价值之一，是将模型可以请求的能力限定在开发者定义的接口范围内。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <span class="d-icon" style="color:#dc2626;">⌨️</span>
      <strong>任意代码执行</strong>
      <hr class="d-divider"/>
      <span style="font-size:.86em;">模型生成代码</span>
      <span style="font-size:.86em;">执行范围难以预测</span>
      <span style="font-size:.86em;">可能访问系统资源</span>
      <span style="font-size:.86em;">需要严格隔离环境</span>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <span class="d-icon" style="color:#16a34a;">🛡️</span>
      <strong>受控工具调用</strong>
      <hr class="d-divider"/>
      <span style="font-size:.86em;">模型生成工具名称</span>
      <span style="font-size:.86em;">参数符合指定契约</span>
      <span style="font-size:.86em;">程序验证访问权限</span>
      <span style="font-size:.86em;">执行预先注册的函数</span>
    </div>
  </div></div>
```

但需要注意，Tool Calling 并不会自动保证安全。如果你注册了一个能够执行任意 Shell 命令的工具，那么危险能力仍然存在。

安全边界最终由应用程序和工具本身决定。

## 四、Tool Calling 的完整时序

```mermaid
sequenceDiagram
    participant U as 用户
    participant A as 应用程序
    participant M as 大模型
    participant T as 工具执行器
    participant D as 业务系统

    U->>A: 查询IT-1001工单
    A->>M: 用户消息和工具定义
    M-->>A: get_ticket调用请求
    A->>T: 校验参数和权限
    T->>D: 查询工单
    D-->>T: 返回真实数据
    T-->>A: 工具执行结果
    A->>M: 调用记录和工具结果
    M-->>A: 根据真实数据生成回答
    A-->>U: 工单正在处理中
```

这里有两个容易被初学者忽略的细节。

第一，完成一次工具调用通常至少需要两次模型请求：第一次决定调用什么工具，第二次读取工具结果并继续生成回答。

第二，模型可能在读取工具结果之后再次提出调用请求。因此，工具调用系统不能只支持一次固定的请求与响应，还需要考虑有限循环。

这个循环将在第三周演变为 Agent Control Loop。

## 五、工具定义与 JSON Schema

### 5.1 一个工具由什么组成？

以工单查询工具为例：

```json
{
  "type": "function",
  "name": "get_ticket",
  "description": "根据工单编号查询当前处理状态",
  "parameters": {
    "type": "object",
    "properties": {
      "ticket_id": {
        "type": "string",
        "description": "工单编号，例如 IT-1001"
      }
    },
    "required": ["ticket_id"],
    "additionalProperties": false
  },
  "strict": true
}
```

这是 OpenAI Responses API 风格的函数工具定义。

| 字段 | 作用 |
|---|---|
| type | 工具类型 |
| name | 工具唯一名称 |
| description | 帮助模型理解何时使用工具 |
| parameters | 参数结构定义 |
| properties | 参数名称及类型 |
| required | 必填参数 |
| additionalProperties | 是否允许额外字段 |
| strict | 是否启用严格结构约束 |

在 OpenAI 当前官方文档中，严格函数 Schema 要求对象禁止额外属性，并将定义的属性列入 required；具体支持范围仍需以对应模型和 API 为准。

### 5.2 Schema 是如何影响模型输出的？

可以将普通文本生成理解为：

$$
P(y\mid x)
$$

当模型获得工具定义后，其输出还受到工具信息和协议约束的影响：

$$
P(y\mid x,T)
$$

其中 $T$表示提供给模型的工具定义。

对于支持约束生成的实现，解码过程中还可以限制不符合结构要求的输出。

不过，这只能约束输出结构，不能保证业务含义正确。

例如：

```json
{
  "ticket_id": "IT-9999"
}
```

这个 JSON 在结构上可能完全合法，但对应工单可能根本不存在，也可能属于其他用户。

因此，Schema 校验、业务校验和权限校验是三个不同层次。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-border" style="background:var(--d-panel);border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>第一层：结构校验</strong></p><div class="d-caption">ticket_id 是否存在？是否为字符串？</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="background:var(--d-panel);border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>第二层：业务校验</strong></p><div class="d-caption">工单编号格式是否正确？工单是否存在？</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="background:var(--d-panel);border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>第三层：权限校验</strong></p><div class="d-caption">当前登录用户是否有权查看这张工单？</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border" style="background:var(--d-panel);border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>第四层：受控执行</strong></p><div class="d-caption">调用预先注册的只读查询函数。</div></div></div>
```

## 六、Tool Calling 与传统 RPC 有什么区别？

你有软件开发经验，可以将 Tool Calling 与熟悉的 RPC 或 REST API 进行对比。

| 对比维度 | 传统 RPC | LLM Tool Calling |
|---|---|---|
| 调用方 | 程序代码 | 模型提出调用请求 |
| 方法选择 | 开发者预先编写 | 模型根据上下文选择 |
| 参数来源 | 程序变量 | 模型从上下文提取或生成 |
| 调用契约 | IDL、接口定义 | 工具 Schema |
| 执行者 | 服务端 | 应用程序或托管工具服务 |
| 参数可靠性 | 取决于调用方 | 必须视为不可信输入 |
| 执行路径 | 通常预先确定 | 可能随模型输出变化 |

Tool Calling 并不是一种替代 RPC 的通信协议。

它可以建立在 REST、RPC、数据库查询、本地函数等传统软件能力之上，为这些能力增加自然语言驱动的调用入口。

## 七、企业案例：IT 工单查询助手

假设企业工单系统中存在三张工单。

| 工单编号 | 故障内容 | 状态 | 所属用户 |
|---|---|---|---|
| IT-1001 | VPN 无法连接 | 处理中 | alice |
| IT-1002 | 账号无法登录 | 已解决 | alice |
| IT-1003 | 财务系统故障 | 待审核 | bob |

当前登录用户为 alice。

我们希望 AI 助手能够查询 alice 自己的工单，也能够使用计算器，但不能查询其他员工的私有工单，更不能修改工单状态。

### 交互实验：体验工具选择与权限校验

```widget
<div class="d-box d-card" style=""><span class="d-label">当前登录用户</span><div class="d-seg" data-sid="c1"><button class="d-seg-btn sel" type="button" data-sid="c1" data-val="alice">alice</button><button class="d-seg-btn" type="button" data-sid="c1" data-val="bob">bob</button></div><span class="d-label">用户请求</span><textarea class="d-field d-textarea" data-sid="c2" rows="2" placeholder="">帮我查询 IT-1001 的状态</textarea><div class="d-row" style="flex-wrap:wrap;"><button class="d-btn d-btn-outline" type="button"  data-bsid="b3">查询 IT-1001</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b4">查询 IT-1003</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b5">关闭 IT-1001</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b6">计算 128 * 36</button><button class="d-btn d-btn-outline" type="button"  data-bsid="b7">计算 100 / 0</button></div><button class="d-btn d-btn-block" type="button"  data-bsid="b8">执行工具调用模拟</button><span class="d-cond" data-cond="run" data-on="0"><span class="d-cond-t" style="display:none"><hr class="d-divider"/><div class="d-caption">模型提出的工具请求</div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><span style="white-space:pre-wrap;word-break:break-word;display:block;font-family:"SF Mono",Menlo,Consolas,monospace;line-height:1.55;">{
  "call_id": "call_001",
  "name": "get_ticket",
  "arguments": {
    "ticket_id": "IT-1001"
  }
}</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.25em;color:#16a34a;">🛡️</span><p class="d-p"><strong>执行成功</strong></p></div><div class="d-box d-border" style="background:var(--d-panel);border-radius:6px;padding:calc(var(--d-unit) * 3);"><span style="white-space:pre-wrap;word-break:break-word;display:block;font-family:"SF Mono",Menlo,Consolas,monospace;line-height:1.55;">{
  "ok": true,
  "ticket_id": "IT-1001",
  "status": "处理中",
  "title": "VPN 无法连接"
}</span></div><p class="d-p"><strong>最终回答</strong></p><p class="d-p">工单 IT-1001 当前状态为：处理中。</p></span><span class="d-cond-f" style="display:inline"></span></span><div class="d-caption">教学模拟：工具选择采用关键词规则，不调用真实大模型或企业数据库。</div></div>
```

建议你重点测试 alice 查询 IT-1003，以及切换成 bob 后再次查询。

**同样的模型输出，在不同用户身份下，应该产生不同的执行结果。**

这就是为什么用户身份必须由应用程序管理，而不能相信模型自行生成的用户身份参数。

---

## 八、动手实践：实现自己的 Tool Calling Runtime

今天不引入 LangChain、LangGraph 或其他 Agent 框架。

我们先使用 Python 标准库实现核心机制，以便后续理解框架到底封装了什么。

### 8.1 项目结构

```text
ai-agent-course/
└── day11/
    ├── tools.py
    ├── runtime.py
    └── test_runtime.py
```

环境要求：

Python 3.11 或以上版本，无第三方依赖，无需 API Key。

```bash
mkdir -p ai-agent-course/day11
cd ai-agent-course/day11

python3 --version
```

### 8.2 实现工具与注册表

新建 `tools.py`。

```python
import math
import re
from dataclasses import dataclass

@dataclass(frozen=True)
class Context:
    user_id: str

class ToolError(Exception):
    pass

TICKETS = {
    "IT-1001": {
        "owner": "alice",
        "status": "处理中",
        "title": "VPN无法连接",
    },
    "IT-1002": {
        "owner": "alice",
        "status": "已解决",
        "title": "账号无法登录",
    },
    "IT-1003": {
        "owner": "bob",
        "status": "待审核",
        "title": "财务系统故障",
    },
}

def get_ticket(ctx, ticket_id):
    if not isinstance(ticket_id, str):
        raise ToolError("INVALID_ARGUMENT")

    if not re.fullmatch(r"IT-\d{4}", ticket_id):
        raise ToolError("INVALID_TICKET_ID")

    ticket = TICKETS.get(ticket_id)

    if not ticket or ticket["owner"] != ctx.user_id:
        raise ToolError("NOT_FOUND_OR_FORBIDDEN")

    return {
        "ticket_id": ticket_id,
        "title": ticket["title"],
        "status": ticket["status"],
    }

def calculate(ctx, a, b, op):
    for value in (a, b):
        if type(value) not in (int, float):
            raise ToolError("INVALID_NUMBER")

        if abs(value) > 1e12:
            raise ToolError("NUMBER_OUT_OF_RANGE")

        if not math.isfinite(value):
            raise ToolError("INVALID_NUMBER")

    if op == "+":
        result = a + b
    elif op == "-":
        result = a - b
    elif op == "*":
        result = a * b
    elif op == "/":
        if b == 0:
            raise ToolError("DIVISION_BY_ZERO")
        result = a / b
    else:
        raise ToolError("INVALID_OPERATOR")

    return {"value": result}

REGISTRY = {
    "get_ticket": get_ticket,
    "calculate": calculate,
}

ARGUMENTS = {
    "get_ticket": {"ticket_id"},
    "calculate": {"a", "b", "op"},
}
```

这里有三个重要设计。

`Context` 保存可信的应用身份。它不属于模型可以控制的参数。

`REGISTRY` 是工具白名单。即使模型知道某个未注册函数的名字，也不能通过这个执行器调用它。

`ARGUMENTS` 定义工具允许接收的字段。本课采用简单的字段校验，后续会引入更完整的 Schema 校验机制。

### 8.3 实现工具执行器

新建 `runtime.py`。

```python
import json
import re
from dataclasses import dataclass

from tools import (
    Context,
    ToolError,
    REGISTRY,
    ARGUMENTS,
)

@dataclass(frozen=True)
class ToolCall:
    call_id: str
    name: str
    arguments: str

def execute_tool(call, ctx):
    if call.name not in REGISTRY:
        return {
            "ok": False,
            "error": "TOOL_NOT_ALLOWED",
        }

    try:
        args = json.loads(call.arguments)

        if not isinstance(args, dict):
            raise ToolError("INVALID_ARGUMENTS")

        if set(args) != ARGUMENTS[call.name]:
            raise ToolError("INVALID_FIELDS")

        handler = REGISTRY[call.name]
        result = handler(ctx, **args)

        return {
            "ok": True,
            "data": result,
        }

    except json.JSONDecodeError:
        return {
            "ok": False,
            "error": "INVALID_JSON",
        }

    except ToolError as exc:
        return {
            "ok": False,
            "error": str(exc),
        }

    except Exception:
        return {
            "ok": False,
            "error": "INTERNAL_ERROR",
        }
```

注意：这里没有使用 `eval()`、`exec()` 或根据模型输出动态导入 Python 模块。

所有调用必须通过预先注册的函数完成。

### 8.4 实现无密钥 Mock Model

继续在 `runtime.py` 中添加：

```python
def mock_model(messages):
    last = messages[-1]

    if last["role"] == "tool":
        result = last["result"]

        if not result["ok"]:
            return {
                "type": "final",
                "text": f"操作失败：{result['error']}",
            }

        data = result["data"]

        if "status" in data:
            text = (
                f"工单 {data['ticket_id']} "
                f"当前状态：{data['status']}"
            )
        else:
            text = f"计算结果：{data['value']}"

        return {
            "type": "final",
            "text": text,
        }

    text = last["content"]

    ticket = re.search(
        r"IT-\d+",
        text,
        re.IGNORECASE,
    )

    if ticket:
        name = (
            "close_ticket"
            if "关闭" in text
            else "get_ticket"
        )

        return {
            "type": "tool_call",
            "call": ToolCall(
                call_id="call_001",
                name=name,
                arguments=json.dumps({
                    "ticket_id": ticket.group().upper(),
                }),
            ),
        }

    calc = re.search(
        r"(-?\d+)\s*([+*/-])\s*(-?\d+)",
        text,
    )

    if calc:
        a, op, b = calc.groups()

        return {
            "type": "tool_call",
            "call": ToolCall(
                call_id="call_001",
                name="calculate",
                arguments=json.dumps({
                    "a": int(a),
                    "b": int(b),
                    "op": op,
                }),
            ),
        }

    return {
        "type": "final",
        "text": "没有找到适用的工具。",
    }
```

Mock Model 模拟了两种模型输出：

一种是请求执行工具，另一种是生成最终文本。

它只是测试替身，不具备真实大模型的自然语言理解能力。

### 8.5 实现有限工具调用循环

继续添加：

```python
def run(
    question,
    ctx,
    model=mock_model,
    max_calls=3,
):
    messages = [
        {
            "role": "user",
            "content": question,
        }
    ]

    trace = []
    seen_ids = set()

    for _ in range(max_calls + 1):
        response = model(messages)

        if response["type"] == "final":
            return {
                "status": "completed",
                "answer": response["text"],
                "trace": trace,
            }

        if response["type"] != "tool_call":
            return {
                "status": "failed",
                "error": "INVALID_MODEL_RESPONSE",
                "trace": trace,
            }

        if len(trace) >= max_calls:
            break

        call = response["call"]

        if call.call_id in seen_ids:
            return {
                "status": "failed",
                "error": "DUPLICATE_CALL_ID",
                "trace": trace,
            }

        seen_ids.add(call.call_id)

        result = execute_tool(call, ctx)

        trace.append({
            "call_id": call.call_id,
            "name": call.name,
            "ok": result["ok"],
        })

        messages.append({
            "role": "assistant",
            "tool_call": call,
        })

        messages.append({
            "role": "tool",
            "call_id": call.call_id,
            "result": result,
        })

    return {
        "status": "failed",
        "error": "TOOL_CALL_LIMIT",
        "trace": trace,
    }

if __name__ == "__main__":
    ctx = Context(user_id="alice")

    question = input("请输入任务：")

    result = run(question, ctx)

    print(json.dumps(
        result,
        ensure_ascii=False,
        indent=2,
    ))
```

这里的 `messages` 是我们自行定义的内部协议，并不是某个模型厂商的原生 API 格式。

后续只需要通过适配器完成协议转换，就可以接入真实模型。

## 九、理解工具调用循环

```svg
<svg viewBox="0 0 340 350" width="100%">

      <rect x="95" y="8" width="150" height="33" rx="6" stroke="#64748b" fill="#64748b" fill-opacity=".08"></rect>
      <text x="170" y="29" font-size="12" text-anchor="middle" fill="currentColor">用户输入</text>
      <path d="M170 41 v21 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

      <rect x="95" y="62" width="150" height="33" rx="6" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
      <text x="170" y="83" font-size="12" text-anchor="middle" fill="currentColor">调用大模型</text>
      <path d="M170 95 v21 m-4 -5 l4 5 l4 -5" stroke="#94a3b8" fill="none"></path>

    <path d="M170 116 L240 149 L170 182 L100 149 Z" stroke="#d97706" fill="#d97706" fill-opacity=".08"></path>
    <text x="170" y="153" font-size="11" text-anchor="middle" fill="currentColor">需要工具？</text>
    <path d="M100 149 H48 V194" stroke="#94a3b8" fill="none"></path>
    <text x="69" y="140" font-size="10" fill="currentColor">否</text>
    <rect x="3" y="194" width="90" height="38" rx="5" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
    <text x="48" y="217" font-size="11" text-anchor="middle" fill="currentColor">最终回答</text>
    <path d="M170 182 V202" stroke="#94a3b8"></path>
    <text x="180" y="195" font-size="10" fill="currentColor">是</text>
    <rect x="105" y="202" width="130" height="33" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="170" y="223" font-size="11" text-anchor="middle" fill="currentColor">校验并执行工具</text>
    <path d="M170 235 V255" stroke="#94a3b8"></path>
    <rect x="105" y="255" width="130" height="33" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="170" y="276" font-size="11" text-anchor="middle" fill="currentColor">回传执行结果</text>
    <path d="M235 271 H300 V78 H245 l5 -4 m-5 4 l5 4" stroke="#7c3aed" stroke-dasharray="5 3" fill="none"></path>
    <text x="291" y="175" font-size="10" text-anchor="middle" transform="rotate(-90 291 175)" fill="#7c3aed">继续下一轮</text>
    <path d="M170 288 V310" stroke="#94a3b8" stroke-dasharray="4 3"></path>
    <rect x="80" y="310" width="180" height="33" rx="6" stroke="#dc2626" fill="#dc2626" fill-opacity=".08"></rect>
    <text x="170" y="331" font-size="11" text-anchor="middle" fill="#dc2626">达到调用上限则终止</text>
  </svg>
```

这是一个非常简化的 Agent 执行循环。

模型决定是否请求工具，程序负责执行，工具结果成为下一轮模型输入的一部分。

它与上一课固定流水线的主要区别，是模型开始参与下一步行动的选择。

## 十、运行与观察

启动程序：

```bash
python3 runtime.py
```

输入：

```text
查询 IT-1001
```

预期输出：

```json
{
  "status": "completed",
  "answer": "工单 IT-1001 当前状态：处理中",
  "trace": [
    {
      "call_id": "call_001",
      "name": "get_ticket",
      "ok": true
    }
  ]
}
```

尝试其他输入：

| 输入 | 预期结果 |
|---|---|
| 查询 IT-1002 | 已解决 |
| 查询 IT-1003 | NOT_FOUND_OR_FORBIDDEN |
| 查询 IT-9999 | NOT_FOUND_OR_FORBIDDEN |
| 关闭 IT-1001 | TOOL_NOT_ALLOWED |
| 计算 128 * 36 | 4608 |
| 计算 100 / 0 | DIVISION_BY_ZERO |
| 你好 | 没有找到适用的工具 |

注意：代码中的 `completed` 表示对话正常结束，不代表业务工具一定执行成功。生产系统应分别记录对话状态和业务执行状态。

## 十一、自动化测试

新建 `test_runtime.py`。

```python
import unittest

from tools import Context
from runtime import (
    ToolCall,
    execute_tool,
    run,
)

class RuntimeTests(unittest.TestCase):

    def setUp(self):
        self.ctx = Context("alice")

    def test_get_ticket(self):
        result = run("查询 IT-1001", self.ctx)
        self.assertIn("处理中", result["answer"])

    def test_forbidden_ticket(self):
        result = run("查询 IT-1003", self.ctx)
        self.assertIn(
            "NOT_FOUND_OR_FORBIDDEN",
            result["answer"],
        )

    def test_calculate(self):
        result = run("128 * 36", self.ctx)
        self.assertIn("4608", result["answer"])

    def test_division_by_zero(self):
        result = run("100 / 0", self.ctx)
        self.assertIn(
            "DIVISION_BY_ZERO",
            result["answer"],
        )

    def test_unregistered_tool(self):
        result = run("关闭 IT-1001", self.ctx)
        self.assertIn(
            "TOOL_NOT_ALLOWED",
            result["answer"],
        )

    def test_invalid_json(self):
        call = ToolCall(
            "c1",
            "get_ticket",
            "not-json",
        )

        result = execute_tool(call, self.ctx)
        self.assertEqual(
            result["error"],
            "INVALID_JSON",
        )

    def test_identity_injection(self):
        call = ToolCall(
            "c1",
            "get_ticket",
            '{"ticket_id":"IT-1003",'
            '"user_id":"bob"}',
        )

        result = execute_tool(call, self.ctx)
        self.assertEqual(
            result["error"],
            "INVALID_FIELDS",
        )

    def test_duplicate_call(self):
        def looping_model(messages):
            return {
                "type": "tool_call",
                "call": ToolCall(
                    "same-id",
                    "get_ticket",
                    '{"ticket_id":"IT-1001"}',
                ),
            }

        result = run(
            "查询工单",
            self.ctx,
            model=looping_model,
        )

        self.assertEqual(
            result["error"],
            "DUPLICATE_CALL_ID",
        )

    def test_call_limit(self):
        def looping_model(messages):
            return {
                "type": "tool_call",
                "call": ToolCall(
                    str(len(messages)),
                    "get_ticket",
                    '{"ticket_id":"IT-1001"}',
                ),
            }

        result = run(
            "查询工单",
            self.ctx,
            model=looping_model,
            max_calls=2,
        )

        self.assertEqual(
            result["error"],
            "TOOL_CALL_LIMIT",
        )

        self.assertEqual(len(result["trace"]), 2)

if __name__ == "__main__":
    unittest.main()
```

执行：

```bash
python3 -m unittest -v
```

预期结果：

```text
Ran 9 tests

OK
```

本次没有实际执行这些测试，因此这是预期输出，不是实际测试报告。

---

## 十二、如何接入真实大模型？

今天已经实现了工具执行器，接下来需要将 Mock Model 替换成真实模型适配器。

以 OpenAI Responses API 为例，官方文档定义了 `function_call` 和 `function_call_output` 等响应类型。

初次请求的核心结构如下：

```json
{
  "model": "YOUR_MODEL_ID",
  "input": "查询 IT-1001 工单",
  "tools": [
    {
      "type": "function",
      "name": "get_ticket",
      "description": "查询工单状态",
      "parameters": {
        "type": "object",
        "properties": {
          "ticket_id": {
            "type": "string"
          }
        },
        "required": ["ticket_id"],
        "additionalProperties": false
      },
      "strict": true
    }
  ]
}
```

收到模型提出的工具调用后，使用今天实现的 `execute_tool()` 执行。

然后构造工具结果：

```json
{
  "type": "function_call_output",
  "call_id": "call_001",
  "output": "{\"ok\":true,\"status\":\"处理中\"}"
}
```

继续请求模型时，需要保留相应的会话状态及调用关联信息。

`call_id` 的作用类似于分布式系统中的请求关联标识，用来明确某个执行结果对应哪一次工具调用。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 195" width="100%">
    <text x="85" y="15" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">模型调用请求</text>
    <text x="255" y="15" font-size="12" text-anchor="middle" font-weight="bold" fill="currentColor">工具执行结果</text>

      <rect x="5" y="28" width="130" height="42" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="70" y="44" font-size="10" text-anchor="middle" fill="currentColor">call_001</text>
      <text x="70" y="60" font-size="11" text-anchor="middle" fill="currentColor">查询工单</text>
      <path d="M135 49 H205" stroke="#2563eb" stroke-dasharray="4 3"></path>
      <rect x="205" y="28" width="130" height="42" rx="5" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
      <text x="270" y="44" font-size="10" text-anchor="middle" fill="currentColor">call_001</text>
      <text x="270" y="60" font-size="11" text-anchor="middle" fill="currentColor">工单状态</text>

      <rect x="5" y="83" width="130" height="42" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
      <text x="70" y="99" font-size="10" text-anchor="middle" fill="currentColor">call_002</text>
      <text x="70" y="115" font-size="11" text-anchor="middle" fill="currentColor">计算金额</text>
      <path d="M135 104 H205" stroke="#7c3aed" stroke-dasharray="4 3"></path>
      <rect x="205" y="83" width="130" height="42" rx="5" stroke="#7c3aed" fill="#7c3aed" fill-opacity=".08"></rect>
      <text x="270" y="99" font-size="10" text-anchor="middle" fill="currentColor">call_002</text>
      <text x="270" y="115" font-size="11" text-anchor="middle" fill="currentColor">计算结果</text>

      <rect x="5" y="138" width="130" height="42" rx="5" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
      <text x="70" y="154" font-size="10" text-anchor="middle" fill="currentColor">call_003</text>
      <text x="70" y="170" font-size="11" text-anchor="middle" fill="currentColor">查询天气</text>
      <path d="M135 159 H205" stroke="#0d9488" stroke-dasharray="4 3"></path>
      <rect x="205" y="138" width="130" height="42" rx="5" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
      <text x="270" y="154" font-size="10" text-anchor="middle" fill="currentColor">call_003</text>
      <text x="270" y="170" font-size="11" text-anchor="middle" fill="currentColor">天气数据</text>

  </svg><div class="d-caption">当一次模型响应包含多个工具请求时，调用 ID 用于关联各自的执行结果。</div></div>
```

真实模型接入需要 API Key，并可能产生费用。

本课已经检索官方 API 文档，但没有安装或验证特定版本的 Python SDK，也没有执行真实 API 请求。因此，上面的内容是协议级接入说明，不是已经完成联调的 SDK 参考实现。

## 十三、Tool Calling 的成本与性能

工具调用会增加模型调用次数、上下文长度和执行时间。

假设一个任务需要：

- 第一次模型推理：800ms。
- 工具执行：200ms。
- 第二次模型推理：800ms。

那么串行执行时间约为 1.8 秒。

```widget
<div class="d-box d-card" style=""><p class="d-p"><strong>工具调用延迟模拟器</strong></p><div class="d-row" style="align-items:center;"><span class="d-label">单次模型响应耗时</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>800 ms</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">800</span></div><input type="range" class="d-slider-input" min="200" max="3000" step="100" value="800" style="--fill:21.43%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><span class="d-label">单次工具执行耗时</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>200 ms</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">200</span></div><input type="range" class="d-slider-input" min="50" max="2000" step="50" value="200" style="--fill:7.69%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><span class="d-label">工具调用数量</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">3</span></div><input type="range" class="d-slider-input" min="1" max="10" step="1" value="3" style="--fill:22.22%" data-sid="c3" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-caption">逐次调用、逐次回传</div><div class="d-title" style="font-size:1.28em">3.80 秒</div><div class="d-box d-bar" style="background:#64748b;height:16px;border-radius:4px;"></div><div class="d-caption">一次请求全部独立工具并行执行</div><div class="d-title" style="font-size:1.28em">1.80 秒</div><div class="d-box d-bar" style="background:#0d9488;width:47.368421052631575%;height:16px;border-radius:4px;"></div><div class="d-caption">理想化估算。假设工具耗时相同、并行资源充足，忽略网络、排队、重试和额外上下文成本。存在依赖关系的工具不能直接采用此并行模型。</div></div>
```

工具定义本身也会占用模型上下文。将几百个复杂工具全部提供给模型，可能增加输入 Token 消耗，并影响工具选择效果。

因此，企业 Agent 系统需要考虑工具分组、按需暴露、调用预算和工具评测。

## 十四、Tool Calling、MCP 和 Agent 的关系

```svg
<svg viewBox="0 0 340 300" width="100%">
    <rect x="8" y="5" width="324" height="285" rx="10" fill="#7c3aed" fill-opacity=".04" stroke="#7c3aed"></rect>
    <text x="170" y="26" font-size="14" font-weight="bold" text-anchor="middle" fill="currentColor">Agent 应用系统</text>
    <rect x="23" y="40" width="294" height="48" rx="6" fill="#7c3aed" fill-opacity=".09"></rect>
    <text x="170" y="59" font-size="12" text-anchor="middle" fill="currentColor">目标、状态、规划、控制循环</text>
    <text x="170" y="76" font-size="10" text-anchor="middle" fill="currentColor">决定任务如何推进</text>
    <path d="M170 88 V106" stroke="#94a3b8"></path>
    <rect x="23" y="106" width="294" height="48" rx="6" stroke="#2563eb" fill="#2563eb" fill-opacity=".08"></rect>
    <text x="170" y="125" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Tool Calling</text>
    <text x="170" y="142" font-size="10" text-anchor="middle" fill="currentColor">模型提出工具调用请求</text>
    <path d="M170 154 V171 H93 V185 M170 171 H247 V185" stroke="#94a3b8" fill="none"></path>
    <rect x="23" y="185" width="140" height="48" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
    <text x="93" y="204" font-size="12" text-anchor="middle" fill="currentColor">本地工具适配器</text>
    <text x="93" y="221" font-size="10" text-anchor="middle" fill="currentColor">Python / REST / RPC</text>
    <rect x="177" y="185" width="140" height="48" rx="6" stroke="#0d9488" fill="#0d9488" fill-opacity=".08"></rect>
    <text x="247" y="204" font-size="12" text-anchor="middle" fill="currentColor">MCP Client</text>
    <text x="247" y="221" font-size="10" text-anchor="middle" fill="currentColor">标准化工具连接</text>
    <path d="M93 233 V249 M247 233 V249" stroke="#94a3b8"></path>
    <text x="93" y="265" font-size="11" text-anchor="middle" fill="currentColor">企业业务系统</text>
    <text x="247" y="265" font-size="11" text-anchor="middle" fill="currentColor">MCP Server</text>
  </svg>
```

三者解决的问题不同。

| 技术 | 核心职责 |
|---|---|
| Tool Calling | 让模型提出结构化的工具使用请求 |
| MCP | 标准化应用与外部工具、资源等能力的连接 |
| Agent | 根据目标和状态组织决策与执行过程 |

Tool Calling 不等于 MCP，支持 Tool Calling 的应用也不一定就是完整的 Agent。

第 48 课，我们会专门学习 MCP 协议。

## 十五、企业级工具执行器还缺什么？

今天的程序已经具备工具白名单、参数检查、基础身份隔离、调用次数限制和调用记录。

但距离企业生产环境仍然存在明显差距。

| 生产能力 | 本课状态 | 后续学习 |
|---|---|---|
| 工具注册表 | 基础实现 | W3 |
| 参数校验 | 手动实现 | W3 |
| 可信身份 | 模拟用户 | W8 |
| RBAC | 未实现 | W8 |
| 人工审批 | 未实现 | W6、W8 |
| 超时与重试 | 未实现 | W2、W3 |
| 持久化幂等控制 | 未实现 | W7、W11 |
| 并行工具调用 | 未实现 | W7 |
| 完整审计日志 | 未实现 | W8 |
| Prompt Injection 防御 | 未实现 | W9 |
| 工具评测 | 基础测试源码 | W2、W10 |

尤其要注意，今天使用的 `seen_ids` 只能在单次运行中检测重复调用 ID，并不能解决跨请求、跨进程或服务重启后的业务幂等问题。

对于付款、审批、删除数据等具有副作用的操作，必须建立更严格的执行保障。

---

## 十六、课后作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style="align-items:center;"><p class="d-p"><strong>必做作业</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">0/5</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#0d9488;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **运行工具调用程序**

      <div class="d-caption">验收标准：完成工单查询、计算器、除零异常等至少7种场景。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **运行9项单元测试**

      <div class="d-caption">验收标准：保存实际测试结果，确认非法工具和越权访问被拦截。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **新增 get_my_tickets 工具**

      <div class="d-caption">验收标准：只返回当前登录用户的工单，不接受模型传入的 user_id。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **新增工具调用耗时记录**

      <div class="d-caption">验收标准：使用 time.perf_counter() 记录每次工具执行耗时。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **验证参数注入防御**

      <div class="d-caption">验收标准：构造额外字段、错误类型、非法工单编号，确认均不会越权。</div>
    </span></label></div>
```

### 必做作业参考实现

新增查询本人全部工单的工具：

```python
def get_my_tickets(ctx):
    return {
        "tickets": [
            {
                "ticket_id": ticket_id,
                "title": ticket["title"],
                "status": ticket["status"],
            }
            for ticket_id, ticket in TICKETS.items()
            if ticket["owner"] == ctx.user_id
        ]
    }

REGISTRY["get_my_tickets"] = get_my_tickets
ARGUMENTS["get_my_tickets"] = set()
```

增加对应测试：

```python
def test_my_tickets(self):
    call = ToolCall(
        "c1",
        "get_my_tickets",
        "{}",
    )

    result = execute_tool(call, self.ctx)

    self.assertTrue(result["ok"])

    tickets = result["data"]["tickets"]

    self.assertEqual(len(tickets), 2)

    self.assertNotIn(
        "IT-1003",
        [t["ticket_id"] for t in tickets],
    )
```

这是一个非常值得掌握的设计技巧：**如果应用程序已经知道某个参数，就不应该再让模型生成这个参数。**

### 选做作业

将 `TICKETS` 字典替换成 SQLite 数据库，并使用参数化 SQL 查询。保证数据库查询同时包含工单 ID 和可信用户 ID，而不是先读取所有数据，再交给模型判断是否有权限。

验收标准：alice 无法通过任何合法或非法工具参数读取 bob 的工单。

## 十七、知识自测

提交并查看答案

## 十八、参考资料

本课资料检索日期：2026 年 12 月 12 日。

| 参考资料 | 阅读重点 |
|---|---|
| [OpenAI Function Calling 官方文档](https://developers.openai.com/api/docs/guides/function-calling) | 工具定义、调用协议、严格模式 |
| [OpenAI Function Calling Playground](https://help.openai.com/en/articles/9492280-function-calling-in-the-chat-playground) | 可视化工具调用实验 |
| [JSON Schema 官方规范](https://json-schema.org/specification) | 数据结构与约束 |
| [Toolformer 论文](https://arxiv.org/abs/2302.04761) | 语言模型学习使用外部工具 |
| [ReAct 论文](https://arxiv.org/abs/2210.03629) | 推理与行动相结合 |
| [Python 3.11 unittest](https://docs.python.org/3.11/library/unittest.html) | 工具执行器测试 |

其中 OpenAI Function Calling 相关文档已进行本次在线检索；其余规范、论文及 Python 文档为延伸阅读资料，本次未逐篇重新核验全文。
