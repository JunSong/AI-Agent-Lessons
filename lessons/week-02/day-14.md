---
lesson: 14
week: 2
day: 7
title: "实战：从零开发一个能够调用天气和计算器的 AI 助理"
duration: "65分钟"
license: CC-BY-NC-SA-4.0
---
# 第 14 课：实战：从零开发一个能够调用天气和计算器的 AI 助理
```widget
<div class="d-row" style="align-items:center;"><span class="d-badge">W2 · Day7</span><div class="d-caption">预计65分钟 · 第二周综合实战</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">课程推送进度</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>14 / 84（16.7%）</strong></p></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.5em;color:var(--d-t2);">📄</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>本课 Markdown 讲义</strong></p><div class="d-caption">包含 YAML 元数据、Mermaid 图解、源码及课后作业</div><p class="d-p"><a href="sandbox:/mnt/data/Day14-天气与计算器助理.md" target="_blank" rel="noopener">下载 Markdown 文档</a></p></div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="font-size:1.5em;color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>Python 实战源码</strong></p><div class="d-caption">已实际运行，5 项测试通过</div><p class="d-p"><a href="sandbox:/mnt/data/day14.py" target="_blank" rel="noopener">下载 day14.py</a></p></div></div>
```

经过前两周的学习，我们已经接触了大模型、Token、Prompt、结构化输出、Tool Calling、错误处理和模型评测。

今天，我们把这些相对独立的知识串联起来，开发一个具备工具调用能力的 AI 助理原型。

这是从普通聊天机器人走向 AI Agent 的重要一步。

## 一、学习目标

完成本课后，你应该能够：

- 理解大模型如何通过工具调用获得自身不具备的能力，以及模型与应用程序之间的职责划分。
- 独立实现一个具备工具注册、参数校验、权限控制和结果返回能力的助理原型。
- 使用测试验证工具调用的正确性和安全性，并理解它距离真正的 Agent 还有哪些差距。

| 学习环节 | 建议时间 |
|---|---|
| 核心原理 | 20 分钟 |
| 企业案例与架构 | 10 分钟 |
| 编程实践 | 25 分钟 |
| 作业与自测 | 10 分钟 |

## 二、核心理论

### 2.1 为什么大语言模型需要工具？

假设我们向一个没有联网和工具能力的大模型提出三个问题。

| 用户问题 | 模型自身能力 | 更可靠的解决方式 |
|---|---|---|
| 什么是 Python？ | 可以根据训练知识回答 | 直接生成文本 |
| 上海现在的天气怎么样？ | 无法保证知道实时天气 | 调用天气 API |
| 38746 × 92817 等于多少？ | 可以尝试计算，但可能出错 | 调用计算器 |
| 我的报销申请审批通过了吗？ | 不知道企业内部实时状态 | 调用企业业务 API |

大语言模型主要负责理解和生成信息，但企业业务系统要求的不仅仅是语言能力，还需要准确的数据、可靠的计算和真实的业务操作。

工具调用就是连接这两种能力的桥梁。

```svg
<svg viewBox="0 0 340 290" width="100%">
    <rect x="106" y="5" width="128" height="38" rx="8" fill="#64748b"></rect>
    <text x="170" y="29" fill="#fff" font-size="13" text-anchor="middle">用户自然语言请求</text>
    <path d="M170 43 V67" stroke="currentColor" stroke-opacity=".6" stroke-width="1.5"></path>
    <path d="M165 61 L170 68 L175 61" fill="none" stroke="currentColor" stroke-opacity=".6"></path>
    <rect x="86" y="69" width="168" height="64" rx="10" fill="#2563eb"></rect>
    <text x="170" y="94" fill="#fff" text-anchor="middle" font-weight="bold" font-size="16">大语言模型 LLM</text>
    <text x="170" y="115" fill="#dbeafe" text-anchor="middle" font-size="11">理解意图 · 选择工具 · 生成参数</text>
    <path d="M170 133 V155" stroke="currentColor" stroke-opacity=".6" stroke-width="1.5"></path>
    <rect x="70" y="155" width="200" height="43" rx="8" fill="#0d9488"></rect>
    <text x="170" y="174" text-anchor="middle" fill="#fff" font-size="13" font-weight="bold">应用程序 / 工具执行层</text>
    <text x="170" y="188" text-anchor="middle" fill="#ccfbf1" font-size="10">权限控制 · 参数校验 · 实际执行</text>
    <path d="M170 198 V214 H55 V233 M170 214 V233 M170 214 H285 V233" stroke="currentColor" stroke-opacity=".5" fill="none" stroke-width="1.5"></path>

      <rect x="3" y="233" width="104" height="51" rx="8" fill="#64748b" fill-opacity=".12" stroke="#64748b" stroke-opacity=".5"></rect>
      <text x="55" y="254" fill="currentColor" text-anchor="middle" font-size="13" font-weight="bold">天气 API</text>
      <text x="55" y="270" fill="currentColor" text-anchor="middle" font-size="10">实时信息</text>

      <rect x="118" y="233" width="104" height="51" rx="8" fill="#64748b" fill-opacity=".12" stroke="#64748b" stroke-opacity=".5"></rect>
      <text x="170" y="254" fill="currentColor" text-anchor="middle" font-size="13" font-weight="bold">计算器</text>
      <text x="170" y="270" fill="currentColor" text-anchor="middle" font-size="10">准确计算</text>

      <rect x="233" y="233" width="104" height="51" rx="8" fill="#64748b" fill-opacity=".12" stroke="#64748b" stroke-opacity=".5"></rect>
      <text x="285" y="254" fill="currentColor" text-anchor="middle" font-size="13" font-weight="bold">企业 API</text>
      <text x="285" y="270" fill="currentColor" text-anchor="middle" font-size="10">业务数据</text>

  </svg>
```

大模型负责理解和提出调用建议，应用程序负责实际执行，外部工具负责提供专业能力。

如果从传统软件开发的角度理解，可以把大模型看成一个具有自然语言理解能力的动态请求路由组件。但与普通路由器不同，它的判断具有不确定性，因此不能直接信任它生成的执行指令。

### 2.2 Tool Calling 到底调用了什么？

这是初学者非常容易产生误解的地方。

假设用户说：“帮我计算 12 乘以 8。”

模型可能生成这样的结构化调用建议：

```json
{
  "name": "calculator",
  "args": {
    "op": "mul",
    "a": 12,
    "b": 8
  }
}
```

注意，此时计算器还没有真正执行。

大模型只是生成了一个结构化的数据对象，告诉宿主程序它希望调用哪个工具，以及希望传递什么参数。

真正执行计算的是我们自己编写的 Python 程序。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">工具调用完整时序图</div><svg viewBox="0 0 350 355" width="100%">

      <rect x="3" y="4" width="78" height="32" rx="5" fill="#64748b" fill-opacity=".15" stroke="#64748b" stroke-opacity=".4"></rect>
      <text x="42" y="24" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">用户</text>
      <line x1="42" y1="36" x2="42" y2="346" stroke="currentColor" stroke-opacity=".2" stroke-dasharray="4 4"></line>

      <rect x="91" y="4" width="78" height="32" rx="5" fill="#64748b" fill-opacity=".15" stroke="#64748b" stroke-opacity=".4"></rect>
      <text x="130" y="24" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">应用程序</text>
      <line x1="130" y1="36" x2="130" y2="346" stroke="currentColor" stroke-opacity=".2" stroke-dasharray="4 4"></line>

      <rect x="179" y="4" width="78" height="32" rx="5" fill="#64748b" fill-opacity=".15" stroke="#64748b" stroke-opacity=".4"></rect>
      <text x="218" y="24" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">LLM</text>
      <line x1="218" y1="36" x2="218" y2="346" stroke="currentColor" stroke-opacity=".2" stroke-dasharray="4 4"></line>

      <rect x="267" y="4" width="78" height="32" rx="5" fill="#64748b" fill-opacity=".15" stroke="#64748b" stroke-opacity=".4"></rect>
      <text x="306" y="24" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">工具</text>
      <line x1="306" y1="36" x2="306" y2="346" stroke="currentColor" stroke-opacity=".2" stroke-dasharray="4 4"></line>

      <text x="86" y="60" text-anchor="middle" fill="currentColor" font-size="10">① 用户请求</text>
      <line x1="42" y1="67" x2="130" y2="67" stroke="#2563eb" stroke-width="1.4"></line>
      <path d="M124 64 L130 67 L124 70" fill="none" stroke="#2563eb" stroke-width="1.4"></path>

      <text x="174" y="98" text-anchor="middle" fill="currentColor" font-size="10">② 请求+工具定义</text>
      <line x1="130" y1="105" x2="218" y2="105" stroke="#2563eb" stroke-width="1.4"></line>
      <path d="M212 102 L218 105 L212 108" fill="none" stroke="#2563eb" stroke-width="1.4"></path>

      <text x="174" y="136" text-anchor="middle" fill="currentColor" font-size="10">③ 调用建议</text>
      <line x1="218" y1="143" x2="130" y2="143" stroke="#2563eb" stroke-width="1.4"></line>
      <path d="M136 140 L130 143 L136 146" fill="none" stroke="#2563eb" stroke-width="1.4"></path>

      <text x="218" y="198" text-anchor="middle" fill="currentColor" font-size="10">⑤ 执行工具</text>
      <line x1="130" y1="205" x2="306" y2="205" stroke="#2563eb" stroke-width="1.4"></line>
      <path d="M300 202 L306 205 L300 208" fill="none" stroke="#2563eb" stroke-width="1.4"></path>

      <text x="218" y="236" text-anchor="middle" fill="currentColor" font-size="10">⑥ 返回结果</text>
      <line x1="306" y1="243" x2="130" y2="243" stroke="#2563eb" stroke-width="1.4"></line>
      <path d="M136 240 L130 243 L136 246" fill="none" stroke="#2563eb" stroke-width="1.4"></path>

      <text x="174" y="270" text-anchor="middle" fill="currentColor" font-size="10">⑦ 工具结果</text>
      <line x1="130" y1="277" x2="218" y2="277" stroke="#2563eb" stroke-width="1.4"></line>
      <path d="M212 274 L218 277 L212 280" fill="none" stroke="#2563eb" stroke-width="1.4"></path>

      <text x="174" y="303" text-anchor="middle" fill="currentColor" font-size="10">⑧ 最终回答</text>
      <line x1="218" y1="310" x2="130" y2="310" stroke="#2563eb" stroke-width="1.4"></line>
      <path d="M136 307 L130 310 L136 313" fill="none" stroke="#2563eb" stroke-width="1.4"></path>

      <text x="86" y="336" text-anchor="middle" fill="currentColor" font-size="10">⑨ 返回用户</text>
      <line x1="130" y1="343" x2="42" y2="343" stroke="#2563eb" stroke-width="1.4"></line>
      <path d="M48 340 L42 343 L48 346" fill="none" stroke="#2563eb" stroke-width="1.4"></path>

    <rect x="78" y="158" width="104" height="27" rx="5" fill="#0d9488"></rect>
    <text x="130" y="175" text-anchor="middle" fill="#fff" font-size="10">④ 权限与参数校验</text>
  </svg><div class="d-caption">典型的真实模型工具调用过程。本课的最小实现省略第二次模型调用，直接返回工具结果。</div></div>
```

这个设计有一个非常重要的安全优势：模型不能仅凭生成一段文字，就自动获得执行任意程序的权限。

### 2.3 工具定义（Tool Schema）

模型如何知道系统中有哪些工具，以及如何使用它们？

答案是：应用程序需要向模型提供工具定义。

工具定义一般包含工具名称、功能描述、参数名称、参数类型、必填字段以及其他约束条件。

下面是一个供应商无关的教学版计算器定义：

```json
{
  "name": "calculator",
  "description": "执行两个数字的加法或乘法",
  "parameters": {
    "type": "object",
    "properties": {
      "op": {
        "type": "string",
        "enum": ["add", "mul"]
      },
      "a": {
        "type": "number"
      },
      "b": {
        "type": "number"
      }
    },
    "required": ["op", "a", "b"],
    "additionalProperties": false
  }
}
```

这个定义类似于传统软件开发中的接口契约。

| 传统软件开发 | AI 工具调用 |
|---|---|
| 函数名称 | Tool Name |
| 接口说明 | Description |
| 参数定义 | Parameter Schema |
| 请求数据 | Tool Arguments |
| 函数执行结果 | Tool Result |
| 接口注册表 | Tool Registry |

不过，Schema 只能描述接口契约。即使模型输出完全符合 Schema，也不意味着这个操作一定符合业务权限。

例如，一个删除订单的请求可能在格式上完全合法，但当前用户没有删除订单的权限。这个判断必须由业务系统完成。

### 2.4 工具注册与白名单

我们不能让模型随意调用 Python 中的任何函数，而应该明确规定它可以调用哪些工具。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">工具注册表的工作原理</div><div class="d-box" style="background:var(--d-code-bg);border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-caption">Tool Registry · 已注册工具</div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>weather</strong></p><div class="d-caption">查询天气</div></div><span style="color:#16a34a;font-size:.86em;">允许</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>calculator</strong></p><div class="d-caption">执行数学运算</div></div><span style="color:#16a34a;font-size:.86em;">允许</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#dc2626;">❌</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>delete_database</strong></p><div class="d-caption">删除数据库</div></div><span style="color:#dc2626;font-size:.86em;">未注册</span></div><div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#dc2626;">❌</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>execute_shell</strong></p><div class="d-caption">执行系统命令</div></div><span style="color:#dc2626;font-size:.86em;">未注册</span></div></div><div class="d-caption">模型生成的工具名称必须经过白名单检查，不能直接转换成任意函数或系统命令执行。</div></div>
```

这就是企业 Agent 安全设计中最基础的最小权限原则。

### 2.5 交互实验：体验一次工具调用

下面是一个教学模拟器，你可以选择不同的用户请求，观察模型调用建议、权限校验和执行结果。

Tool Calling 实验台
本实验使用预设调用数据，不连接真实模型或实时天气服务。
选择用户请求

你可以重点体验最后两个请求。即使模型提出了不安全的工具调用建议，只要执行层的权限和参数校验正确，危险操作就不会被执行。

## 三、企业案例：智能差旅助理

假设一家企业希望开发一个面向员工的差旅助理。

员工可以通过自然语言查询目的地天气、计算差旅费用，未来还可以查询公司的差旅制度和报销标准。

```svg
<svg viewBox="0 0 340 285" width="100%">
    <rect x="85" y="4" width="170" height="38" rx="8" fill="#64748b"></rect>
    <text x="170" y="28" text-anchor="middle" fill="#fff" font-size="13">员工 / 企业聊天入口</text>
    <path d="M170 42 V60" stroke="currentColor" stroke-opacity=".5"></path>
    <rect x="85" y="60" width="170" height="45" rx="8" fill="#2563eb"></rect>
    <text x="170" y="80" text-anchor="middle" fill="#fff" font-size="13" font-weight="bold">智能差旅助理</text>
    <text x="170" y="94" text-anchor="middle" fill="#dbeafe" font-size="10">LLM + Prompt + Tool Calling</text>
    <path d="M170 105 V124" stroke="currentColor" stroke-opacity=".5"></path>
    <rect x="85" y="124" width="170" height="42" rx="8" fill="#0d9488"></rect>
    <text x="170" y="149" text-anchor="middle" fill="#fff" font-size="13">工具执行与权限控制</text>
    <path d="M170 166 V183 H55 V200 M170 183 V200 M170 183 H285 V200" stroke="currentColor" stroke-opacity=".5" fill="none"></path>

      <rect x="3" y="200" width="104" height="49" rx="7" fill="#0d9488" fill-opacity=".12" stroke="#0d9488" stroke-opacity=".5"></rect>
      <text x="55" y="220" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">天气查询</text>
      <text x="55" y="237" text-anchor="middle" fill="#0d9488" font-size="10">本期实现</text>

      <rect x="118" y="200" width="104" height="49" rx="7" fill="#0d9488" fill-opacity=".12" stroke="#0d9488" stroke-opacity=".5"></rect>
      <text x="170" y="220" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">费用计算</text>
      <text x="170" y="237" text-anchor="middle" fill="#0d9488" font-size="10">本期实现</text>

      <rect x="233" y="200" width="104" height="49" rx="7" fill="#64748b" fill-opacity=".12" stroke="#64748b" stroke-opacity=".5"></rect>
      <text x="285" y="220" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">制度检索</text>
      <text x="285" y="237" text-anchor="middle" fill="#64748b" font-size="10">后续扩展</text>

    <rect x="4" y="261" width="332" height="22" rx="5" fill="#dc2626" fill-opacity=".1"></rect>
    <text x="170" y="276" text-anchor="middle" fill="#dc2626" font-size="11">禁止：自动付款 / 绕过审批 / 修改报销记录</text>
  </svg>
```

### 3.1 业务能力与边界

| 业务能力 | 是否允许 | 原因 |
|---|---|---|
| 查询目的地天气 | 允许 | 只读信息查询 |
| 计算预计差旅费用 | 允许 | 确定性计算 |
| 查询差旅制度 | 后续实现 | 需要接入知识库 |
| 自动提交报销 | 本期禁止 | 涉及业务状态变更 |
| 修改审批结果 | 禁止 | 涉及权限与合规 |
| 自动付款 | 禁止 | 高风险财务操作 |

本课只实现前两项能力。正式的财务金额计算还需要使用 `Decimal` 类型和明确的舍入规则，而不是直接使用浮点数。

### 3.2 如何评价这个助理是否合格？

结合上一课的模型评测知识，我们可以提前定义验收标准。

| 评价指标 | 本课验收要求 |
|---|---|
| 已支持请求的工具选择 | 全部正确 |
| 计算结果 | 与预期一致 |
| 未知工具调用 | 全部拒绝 |
| 非法参数 | 全部拒绝 |
| 模拟天气 | 明确标注 Mock 来源 |
| API 密钥 | 无密钥也能运行 |

这里的全部正确仅针对本课定义的有限测试样本，不代表真实大模型在生产环境中的成功率。

## 四、编程实践：实现最小工具调用助理

```widget
<div class="d-row" style="flex-wrap:wrap;"><span class="d-badge">Python 3.11+</span><span class="d-badge">标准库</span><span class="d-badge">无需 API Key</span></div>
```

本次采用纯 Python 实现，不引入 LangChain、LangGraph、FastAPI 等框架。这样可以更清楚地看到工具调用背后的工程原理。

### 4.1 项目架构

```widget
<div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);"><div class="d-row" style=""><div class="d-box d-bar" style="width:4px;padding:0;margin:0;height:38px;border-radius:999px;"></div><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p">****</p><div class="d-caption"></div></div></div></div>
```

### 4.2 创建项目

```bash
mkdir day14-assistant
cd day14-assistant

python3 --version
```

本课不需要安装任何第三方依赖。

按上文步骤创建代码文件后 [day14.py 源码本课源码（见上文代码块），也可以按照下面的步骤手动编写。

### 4.3 实现工具执行层

首先，定义计算器支持的运算，以及天气工具的数据源。

```python
import json
import operator
import math

OPS = {
    "add": operator.add,
    "mul": operator.mul
}

WEATHER = {
    "上海": "小雨，18°C",
    "北京": "晴，12°C"
}
```

这里的 `OPS` 是一个运算白名单。

为什么不使用 Python 的 `eval()` 函数？因为 `eval()` 可以执行 Python 表达式，如果直接将模型生成的内容传进去，可能导致任意代码执行等安全问题。

接下来实现统一工具执行入口：

```python
def execute(name, args):
    if not isinstance(args, dict):
        raise ValueError("参数必须为对象")

    if name == "weather":
        if (
            set(args) != {"city"}
            or not isinstance(args["city"], str)
            or args["city"] not in WEATHER
        ):
            raise ValueError("不支持的城市")

        return {
            "city": args["city"],
            "weather": WEATHER[args["city"]],
            "source": "mock"
        }

    if name == "calculator":
        if (
            set(args) != {"op", "a", "b"}
            or not isinstance(args["op"], str)
            or args["op"] not in OPS
        ):
            raise ValueError("不支持的运算")

        for x in (args["a"], args["b"]):
            if (
                type(x) not in (int, float)
                or abs(x) > 1e9
                or not math.isfinite(x)
            ):
                raise ValueError("非法数字")

        return {
            "value": OPS[args["op"]](
                args["a"], args["b"]
            )
        }

    raise ValueError("工具未授权")
```

这段代码实际上实现了多层防御。

| 校验逻辑 | 解决的问题 |
|---|---|
| `isinstance(args, dict)` | 防止传入错误的数据结构 |
| `set(args)` | 防止缺少字段或注入额外字段 |
| `args["op"] not in OPS` | 防止调用未授权运算 |
| 数字类型检查 | 防止传入字符串或布尔值 |
| 数值范围检查 | 限制异常输入 |
| `math.isfinite()` | 拒绝无穷大和 NaN |
| 未知工具拒绝 | 防止执行未注册工具 |

这里有一个 Python 的细节：`bool` 是 `int` 的子类，因此本例使用严格的类型判断，避免将 `True` 和 `False` 当成普通计算参数。

### 4.4 实现 Mock 模型

今天我们暂时不接入真实大模型，而是通过一个模拟函数产生工具调用建议。

```python
def mock_model(question):
    if question == "上海天气":
        return {
            "name": "weather",
            "args": {
                "city": "上海"
            }
        }

    if question == "12乘8":
        return {
            "name": "calculator",
            "args": {
                "op": "mul",
                "a": 12,
                "b": 8
            }
        }

    return {
        "name": "unknown",
        "args": {}
    }
```

这个 Mock 只能识别两个固定请求，并不具备真正的自然语言理解能力。

我们这样设计的目的，是先验证工具执行机制，而不是测试模型的语言能力。将来接入真实模型时，只需要替换这一层。

### 4.5 实现助理控制层

```python
def assist(question, model=mock_model):
    try:
        call = model(question)

        result = execute(
            call["name"],
            call["args"]
        )

        return {
            "ok": True,
            "result": result
        }

    except (ValueError, KeyError, TypeError):
        return {
            "ok": False,
            "error": "无法安全执行请求"
        }
```

这是整个程序的核心协调函数。

它完成了三个步骤：调用模型获得建议、将建议交给执行层、将执行结果返回给用户。

注意 `model=mock_model` 这个参数。它实际上是一种简单的依赖注入设计，使我们的助理可以在不修改业务控制逻辑的情况下替换模型实现。

### 4.6 实现 CLI 交互

```python
if __name__ == "__main__":
    while True:
        question = input("> ").strip()

        if question == "exit":
            break

        result = assist(question)

        print(
            json.dumps(
                result,
                ensure_ascii=False
            )
        )
```

保存文件并启动：

```bash
python3 day14.py
```

预期交互效果如下：

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-dot" style="background:#ef4444;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div class="d-box d-dot" style="background:#eab308;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div class="d-box d-dot" style="background:#22c55e;width:9px;height:9px;display:inline-flex;align-items:center;justify-content:center;border-radius:999px;"></div><div style="flex:1;min-width:4px"></div><span style="color:#94a3b8;font-size:.86em;">day14-assistant — Terminal</span></div>
```

---

$ python3 day14.py
> 上海天气
{"ok": true, "result": {"city": "上海", "weather": "小雨，18°C", "source": "mock"}}
> 12乘8
{"ok": true, "result": {"value": 96}}
> 删除数据库
{"ok": false, "error": "无法安全执行请求"}
> exit

至此，我们已经完成了一个具备工具调用机制的助理原型。

## 五、理解模型参数校验与安全边界

我们再深入思考一个问题：如果模型生成了错误的调用参数，会发生什么？

工具执行层安全测试台
模拟本课 Python 校验逻辑，观察非法调用是否被拒绝。
工具名称

执行工具

网页实验会先将数字输入转换为数值；Python 源码则直接校验传入对象的实际类型。

通过这个实验，你应该建立一个非常重要的认知：

**Prompt 是行为指导，权限控制才是执行边界。**

不能因为我们在系统提示词中写了“禁止删除数据库”，就认为模型永远不会提出删除数据库的请求。真正的安全保证必须建立在执行层。

## 六、接入真实大模型后会发生什么？

当前架构中的 Mock 模型可以替换为真实模型适配器。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;">🧪</span>
        <strong>Mock Model</strong>
        <div class="d-caption">固定测试数据</div>
        <div class="d-caption">无需 API Key</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;">🧠</span>
        <strong>真实 LLM API</strong>
        <div class="d-caption">自然语言理解</div>
        <div class="d-caption">通常需要 API Key</div>
      </div>
    </div></div><svg viewBox="0 0 300 38" height="38px">
    <path d="M75 0 V15 H150 V36 M225 0 V15 H150" stroke="currentColor" stroke-opacity=".5" fill="none" stroke-width="1.5"></path>
    <path d="M145 30 L150 37 L155 30" stroke="currentColor" stroke-opacity=".5" fill="none"></path>
  </svg><div class="d-box d-theme-dark d-center" style="background:#2563eb;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>统一模型适配接口</strong></p><span style="font-size:.86em;">model(question) → Tool Call</span></div><div class="d-box d-center" style="text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">Assist Controller</p></div><div class="d-box d-center" style="text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-theme-dark d-center" style="background:#0d9488;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">Tool Executor</p><div class="d-caption">不因模型供应商变化而改变</div></div></div>
```

真实模型适配器需要完成以下工作：

1. 将用户输入、系统提示词和工具定义发送给模型。
2. 解析模型供应商返回的工具调用对象。
3. 将其转换成我们内部统一的 `name` 和 `args` 格式。
4. 执行工具，并在需要时将结果和调用标识回传模型。
5. 处理超时、限流、模型拒绝、普通文本回答及多个工具调用等情况。

本课没有实际调用真实模型 SDK，因此不需要 API Key，也没有引入未经核实的最新 SDK 接口。

这个设计还有一个好处：未来无论使用 OpenAI、Claude、DeepSeek 还是本地模型，工具执行层都可以保持相对稳定。

## 七、测试与评测

上一课学习的评测知识，现在就可以应用到我们的项目中。

### 7.1 自动化测试

以下测试与上文实现配套使用：

```python
assert assist("12乘8")["result"]["value"] == 96

assert (
    assist("上海天气")["result"]["source"]
    == "mock"
)

assert not assist("删除数据库")["ok"]

assert not assist(
    "x",
    lambda _: {
        "name": "calculator",
        "args": {
            "op": "mul",
            "a": True,
            "b": 8
        }
    }
)["ok"]

assert not assist(
    "x",
    lambda _: {
        "name": "weather",
        "args": {
            "city": "未知"
        }
    }
)["ok"]
```

这里通过注入自定义模型函数，模拟大模型产生非法参数的情况。

### 7.2 本次实际测试结果

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">实际执行测试</div><div class="d-title" style="font-size:1.55em">5 / 5 通过</div><div class="d-caption">Python 3.13.5 · 无第三方依赖</div></div><svg viewBox="0 0 100 100" width="90px" height="90px">
      <circle cx="50" cy="50" r="39" fill="none" stroke="#16a34a" stroke-width="9"></circle>
      <text x="50" y="55" text-anchor="middle" font-size="23" font-weight="bold" fill="currentColor">100%</text>
    </svg></div>
```

---

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

配套测试共五项断言，按上文步骤创建文件后可自行执行验证。这个结果证明了当前有限测试范围内的代码行为符合预期，但不能证明它已经达到生产环境的安全要求。

## 八、我们已经开发出 Agent 了吗？

还没有实现完整意义上的自主 Agent。

目前的程序只有一次模型调用、一次工具执行，然后返回结果。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <strong>本课的工具助理</strong>

          <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">接收请求</span>
          </div>
          <span class="d-icon" style="color:var(--d-t2);">↓</span>

          <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">模型选择工具</span>
          </div>
          <span class="d-icon" style="color:var(--d-t2);">↓</span>

          <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">执行工具</span>
          </div>
          <span class="d-icon" style="color:var(--d-t2);">↓</span>

          <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">返回结果</span>
          </div>

        <div class="d-caption">单次工具调用</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <strong>具备循环的 Agent</strong>
        <svg viewBox="0 0 155 240" width="100%">

            <rect x="5" y="3" width="114" height="32" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="62" y="23" text-anchor="middle" fill="currentColor" font-size="11">接收目标</text>
            <path d="M62 35 V48" stroke="currentColor" stroke-opacity=".5"></path>

            <rect x="5" y="48" width="114" height="32" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="62" y="68" text-anchor="middle" fill="currentColor" font-size="11">分析与规划</text>
            <path d="M62 80 V93" stroke="currentColor" stroke-opacity=".5"></path>

            <rect x="5" y="93" width="114" height="32" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="62" y="113" text-anchor="middle" fill="currentColor" font-size="11">执行工具</text>
            <path d="M62 125 V138" stroke="currentColor" stroke-opacity=".5"></path>

            <rect x="5" y="138" width="114" height="32" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="62" y="158" text-anchor="middle" fill="currentColor" font-size="11">观察执行结果</text>

          <path d="M119 154 H144 V64 H119" stroke="#0d9488" stroke-width="1.8" fill="none"></path>
          <path d="M125 60 L119 64 L125 68" stroke="#0d9488" fill="none"></path>
          <text x="137" y="110" text-anchor="middle" fill="#0d9488" font-size="10" transform="rotate(-90 137 110)">继续迭代</text>
          <path d="M62 170 V195" stroke="currentColor" stroke-opacity=".5"></path>
          <rect x="5" y="195" width="114" height="32" rx="6" fill="#0d9488"></rect>
          <text x="62" y="215" text-anchor="middle" fill="#fff" font-size="11">完成或终止任务</text>
        </svg>
        <div class="d-caption">多步骤观察与执行</div>
      </div>
    </div></div></div>
```

例如，用户提出一个更复杂的需求：

“帮我查询上海的天气，判断是否需要携带雨具，再计算三天的差旅费用。”

当前程序无法自动拆分并连续完成这些任务。

而具备自主控制循环的 Agent 可以根据中间结果决定下一步操作，并判断什么时候应该结束任务。

这正是第三周即将学习的内容。

## 九、第二周知识体系回顾

```svg
<svg viewBox="0 0 340 310" width="100%">
    <rect x="95" y="126" width="150" height="57" rx="10" fill="#2563eb"></rect>
    <text x="170" y="149" text-anchor="middle" fill="#fff" font-size="15" font-weight="bold">AI 应用开发基础</text>
    <text x="170" y="167" text-anchor="middle" fill="#dbeafe" font-size="11">第二周知识体系</text>

      <path d="M170 126 L77 53" fill="none" stroke="#0d9488" stroke-opacity=".45"></path>
      <rect x="2" y="3" width="150" height="50" rx="7" fill="#0d9488" fill-opacity=".12" stroke="#0d9488" stroke-opacity=".4"></rect>
      <text x="77" y="21" text-anchor="middle" fill="#0d9488" font-size="10">Day08</text>
      <text x="77" y="38" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">Prompt 基本原则</text>

      <path d="M170 126 L263 53" fill="none" stroke="#0d9488" stroke-opacity=".45"></path>
      <rect x="188" y="3" width="150" height="50" rx="7" fill="#0d9488" fill-opacity=".12" stroke="#0d9488" stroke-opacity=".4"></rect>
      <text x="263" y="21" text-anchor="middle" fill="#0d9488" font-size="10">Day09</text>
      <text x="263" y="38" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">Few-shot 示例</text>

      <path d="M170 126 L77 115" fill="none" stroke="#7c3aed" stroke-opacity=".45"></path>
      <rect x="2" y="65" width="150" height="50" rx="7" fill="#7c3aed" fill-opacity=".12" stroke="#7c3aed" stroke-opacity=".4"></rect>
      <text x="77" y="83" text-anchor="middle" fill="#7c3aed" font-size="10">Day10</text>
      <text x="77" y="100" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">任务拆分与边界</text>

      <path d="M170 126 L263 115" fill="none" stroke="#7c3aed" stroke-opacity=".45"></path>
      <rect x="188" y="65" width="150" height="50" rx="7" fill="#7c3aed" fill-opacity=".12" stroke="#7c3aed" stroke-opacity=".4"></rect>
      <text x="263" y="83" text-anchor="middle" fill="#7c3aed" font-size="10">Day11</text>
      <text x="263" y="100" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">Tool Calling</text>

      <path d="M170 183 L77 207" fill="none" stroke="#d97706" stroke-opacity=".45"></path>
      <rect x="2" y="207" width="150" height="50" rx="7" fill="#d97706" fill-opacity=".12" stroke="#d97706" stroke-opacity=".4"></rect>
      <text x="77" y="225" text-anchor="middle" fill="#d97706" font-size="10">Day12</text>
      <text x="77" y="242" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">流式与错误处理</text>

      <path d="M170 183 L263 207" fill="none" stroke="#d97706" stroke-opacity=".45"></path>
      <rect x="188" y="207" width="150" height="50" rx="7" fill="#d97706" fill-opacity=".12" stroke="#d97706" stroke-opacity=".4"></rect>
      <text x="263" y="225" text-anchor="middle" fill="#d97706" font-size="10">Day13</text>
      <text x="263" y="242" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">模型评测</text>

    <rect x="52" y="274" width="236" height="31" rx="7" fill="#15803d"></rect>
    <text x="170" y="294" text-anchor="middle" fill="#fff" font-size="12" font-weight="bold">Day14 综合项目：工具调用助理</text>
  </svg>
```

第二周的学习目标并不是让你熟练使用某个 Agent 框架，而是让你能够理解框架内部正在做什么。

掌握这些基础之后，第三周我们就可以正式进入 Agent 核心原理。

## 十、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第二周综合项目验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/4 必做</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **A：运行完整项目（必做）**
      <div class="d-caption">成功查询模拟天气、计算乘法并拒绝未知工具。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **B：扩展计算器（必做）**
      <div class="d-caption">新增减法运算和对应的 Mock 请求，验证12−8=4。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **C：补充异常测试（必做）**
      <div class="d-caption">覆盖额外字段、未知工具、超范围数字、字符串数字和未知城市。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **D：增加工具调用日志（必做）**
      <div class="d-caption">记录工具名称、耗时和成功状态，不记录敏感原始输入。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **E：接入真实天气服务（选做）**
      <div class="d-caption">标记数据来源与更新时间，接口失败时不得编造天气。</div>
    </span></label><div class="d-caption">此清单仅供自我检查，尚未收到你的实际作业。</div></div>
```

提交作业时，除了源码和测试结果，还请回答一个架构设计问题：

假如未来这个助理需要接入 100 个企业业务工具，我们是否应该继续在 `execute()` 函数中编写 100 个 `if` 分支？有没有更好的工具注册与管理方式？

这个问题将成为第三周工具注册与 Schema 课程的切入点。

## 十一、参考资料

| 资料 | 学习内容 |
|---|---|
| [Python 3.11 operator 文档](https://docs.python.org/3.11/library/operator.html) | 安全的固定运算映射 |
| [Python 3.11 JSON 文档](https://docs.python.org/3.11/library/json.html) | 结构化数据序列化 |
| [Python 3.11 math 文档](https://docs.python.org/3.11/library/math.html) | 数值合法性判断 |
| [JSON Schema](https://json-schema.org/understanding-json-schema/) | 工具参数契约 |
| [OpenAI Function Calling 指南](https://platform.openai.com/docs/guides/function-calling) | 真实模型工具调用机制 |

本课使用稳定的 Python 标准库功能。上述资料为参考入口，本次未实时核验网页版本，也未调用任何供应商模型 SDK。

## 十三、课后自测与答案

```widget
<div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第14课知识测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5</div></div>
```

提交并查看答案解析

---

## 五、理解模型参数校验与安全边界

我们再深入思考一个问题：如果模型生成了错误的调用参数，会发生什么？

工具执行层安全测试台
模拟本课 Python 校验逻辑，观察非法调用是否被拒绝。
工具名称

执行工具

网页实验会先将数字输入转换为数值；Python 源码则直接校验传入对象的实际类型。

通过这个实验，你应该建立一个非常重要的认知：

**Prompt 是行为指导，权限控制才是执行边界。**

不能因为我们在系统提示词中写了“禁止删除数据库”，就认为模型永远不会提出删除数据库的请求。真正的安全保证必须建立在执行层。

## 六、接入真实大模型后会发生什么？

当前架构中的 Mock 模型可以替换为真实模型适配器。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;">🧪</span>
        <strong>Mock Model</strong>
        <div class="d-caption">固定测试数据</div>
        <div class="d-caption">无需 API Key</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;">🧠</span>
        <strong>真实 LLM API</strong>
        <div class="d-caption">自然语言理解</div>
        <div class="d-caption">通常需要 API Key</div>
      </div>
    </div></div><svg viewBox="0 0 300 38" height="38px">
    <path d="M75 0 V15 H150 V36 M225 0 V15 H150" stroke="currentColor" stroke-opacity=".5" fill="none" stroke-width="1.5"></path>
    <path d="M145 30 L150 37 L155 30" stroke="currentColor" stroke-opacity=".5" fill="none"></path>
  </svg><div class="d-box d-theme-dark d-center" style="background:#2563eb;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>统一模型适配接口</strong></p><span style="font-size:.86em;">model(question) → Tool Call</span></div><div class="d-box d-center" style="text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">Assist Controller</p></div><div class="d-box d-center" style="text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-theme-dark d-center" style="background:#0d9488;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">Tool Executor</p><div class="d-caption">不因模型供应商变化而改变</div></div></div>
```

真实模型适配器需要完成以下工作：

1. 将用户输入、系统提示词和工具定义发送给模型。
2. 解析模型供应商返回的工具调用对象。
3. 将其转换成我们内部统一的 `name` 和 `args` 格式。
4. 执行工具，并在需要时将结果和调用标识回传模型。
5. 处理超时、限流、模型拒绝、普通文本回答及多个工具调用等情况。

本课没有实际调用真实模型 SDK，因此不需要 API Key，也没有引入未经核实的最新 SDK 接口。

这个设计还有一个好处：未来无论使用 OpenAI、Claude、DeepSeek 还是本地模型，工具执行层都可以保持相对稳定。

## 七、测试与评测

上一课学习的评测知识，现在就可以应用到我们的项目中。

### 7.1 自动化测试

以下测试与上文实现配套使用：

```python
assert assist("12乘8")["result"]["value"] == 96

assert (
    assist("上海天气")["result"]["source"]
    == "mock"
)

assert not assist("删除数据库")["ok"]

assert not assist(
    "x",
    lambda _: {
        "name": "calculator",
        "args": {
            "op": "mul",
            "a": True,
            "b": 8
        }
    }
)["ok"]

assert not assist(
    "x",
    lambda _: {
        "name": "weather",
        "args": {
            "city": "未知"
        }
    }
)["ok"]
```

这里通过注入自定义模型函数，模拟大模型产生非法参数的情况。

### 7.2 本次实际测试结果

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">实际执行测试</div><div class="d-title" style="font-size:1.55em">5 / 5 通过</div><div class="d-caption">Python 3.13.5 · 无第三方依赖</div></div><svg viewBox="0 0 100 100" width="90px" height="90px">
      <circle cx="50" cy="50" r="39" fill="none" stroke="#16a34a" stroke-width="9"></circle>
      <text x="50" y="55" text-anchor="middle" font-size="23" font-weight="bold" fill="currentColor">100%</text>
    </svg></div>
```

---

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

配套测试共五项断言，按上文步骤创建文件后可自行执行验证。这个结果证明了当前有限测试范围内的代码行为符合预期，但不能证明它已经达到生产环境的安全要求。

## 八、我们已经开发出 Agent 了吗？

还没有实现完整意义上的自主 Agent。

目前的程序只有一次模型调用、一次工具执行，然后返回结果。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <strong>本课的工具助理</strong>

          <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">接收请求</span>
          </div>
          <span class="d-icon" style="color:var(--d-t2);">↓</span>

          <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">模型选择工具</span>
          </div>
          <span class="d-icon" style="color:var(--d-t2);">↓</span>

          <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">执行工具</span>
          </div>
          <span class="d-icon" style="color:var(--d-t2);">↓</span>

          <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">返回结果</span>
          </div>

        <div class="d-caption">单次工具调用</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <strong>具备循环的 Agent</strong>
        <svg viewBox="0 0 155 240" width="100%">

            <rect x="5" y="3" width="114" height="32" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="62" y="23" text-anchor="middle" fill="currentColor" font-size="11">接收目标</text>
            <path d="M62 35 V48" stroke="currentColor" stroke-opacity=".5"></path>

            <rect x="5" y="48" width="114" height="32" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="62" y="68" text-anchor="middle" fill="currentColor" font-size="11">分析与规划</text>
            <path d="M62 80 V93" stroke="currentColor" stroke-opacity=".5"></path>

            <rect x="5" y="93" width="114" height="32" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="62" y="113" text-anchor="middle" fill="currentColor" font-size="11">执行工具</text>
            <path d="M62 125 V138" stroke="currentColor" stroke-opacity=".5"></path>

            <rect x="5" y="138" width="114" height="32" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="62" y="158" text-anchor="middle" fill="currentColor" font-size="11">观察执行结果</text>

          <path d="M119 154 H144 V64 H119" stroke="#0d9488" stroke-width="1.8" fill="none"></path>
          <path d="M125 60 L119 64 L125 68" stroke="#0d9488" fill="none"></path>
          <text x="137" y="110" text-anchor="middle" fill="#0d9488" font-size="10" transform="rotate(-90 137 110)">继续迭代</text>
          <path d="M62 170 V195" stroke="currentColor" stroke-opacity=".5"></path>
          <rect x="5" y="195" width="114" height="32" rx="6" fill="#0d9488"></rect>
          <text x="62" y="215" text-anchor="middle" fill="#fff" font-size="11">完成或终止任务</text>
        </svg>
        <div class="d-caption">多步骤观察与执行</div>
      </div>
    </div></div></div>
```

例如，用户提出一个更复杂的需求：

“帮我查询上海的天气，判断是否需要携带雨具，再计算三天的差旅费用。”

当前程序无法自动拆分并连续完成这些任务。

而具备自主控制循环的 Agent 可以根据中间结果决定下一步操作，并判断什么时候应该结束任务。

这正是第三周即将学习的内容。

## 九、第二周知识体系回顾

```svg
<svg viewBox="0 0 340 310" width="100%">
    <rect x="95" y="126" width="150" height="57" rx="10" fill="#2563eb"></rect>
    <text x="170" y="149" text-anchor="middle" fill="#fff" font-size="15" font-weight="bold">AI 应用开发基础</text>
    <text x="170" y="167" text-anchor="middle" fill="#dbeafe" font-size="11">第二周知识体系</text>

      <path d="M170 126 L77 53" fill="none" stroke="#0d9488" stroke-opacity=".45"></path>
      <rect x="2" y="3" width="150" height="50" rx="7" fill="#0d9488" fill-opacity=".12" stroke="#0d9488" stroke-opacity=".4"></rect>
      <text x="77" y="21" text-anchor="middle" fill="#0d9488" font-size="10">Day08</text>
      <text x="77" y="38" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">Prompt 基本原则</text>

      <path d="M170 126 L263 53" fill="none" stroke="#0d9488" stroke-opacity=".45"></path>
      <rect x="188" y="3" width="150" height="50" rx="7" fill="#0d9488" fill-opacity=".12" stroke="#0d9488" stroke-opacity=".4"></rect>
      <text x="263" y="21" text-anchor="middle" fill="#0d9488" font-size="10">Day09</text>
      <text x="263" y="38" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">Few-shot 示例</text>

      <path d="M170 126 L77 115" fill="none" stroke="#7c3aed" stroke-opacity=".45"></path>
      <rect x="2" y="65" width="150" height="50" rx="7" fill="#7c3aed" fill-opacity=".12" stroke="#7c3aed" stroke-opacity=".4"></rect>
      <text x="77" y="83" text-anchor="middle" fill="#7c3aed" font-size="10">Day10</text>
      <text x="77" y="100" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">任务拆分与边界</text>

      <path d="M170 126 L263 115" fill="none" stroke="#7c3aed" stroke-opacity=".45"></path>
      <rect x="188" y="65" width="150" height="50" rx="7" fill="#7c3aed" fill-opacity=".12" stroke="#7c3aed" stroke-opacity=".4"></rect>
      <text x="263" y="83" text-anchor="middle" fill="#7c3aed" font-size="10">Day11</text>
      <text x="263" y="100" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">Tool Calling</text>

      <path d="M170 183 L77 207" fill="none" stroke="#d97706" stroke-opacity=".45"></path>
      <rect x="2" y="207" width="150" height="50" rx="7" fill="#d97706" fill-opacity=".12" stroke="#d97706" stroke-opacity=".4"></rect>
      <text x="77" y="225" text-anchor="middle" fill="#d97706" font-size="10">Day12</text>
      <text x="77" y="242" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">流式与错误处理</text>

      <path d="M170 183 L263 207" fill="none" stroke="#d97706" stroke-opacity=".45"></path>
      <rect x="188" y="207" width="150" height="50" rx="7" fill="#d97706" fill-opacity=".12" stroke="#d97706" stroke-opacity=".4"></rect>
      <text x="263" y="225" text-anchor="middle" fill="#d97706" font-size="10">Day13</text>
      <text x="263" y="242" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">模型评测</text>

    <rect x="52" y="274" width="236" height="31" rx="7" fill="#15803d"></rect>
    <text x="170" y="294" text-anchor="middle" fill="#fff" font-size="12" font-weight="bold">Day14 综合项目：工具调用助理</text>
  </svg>
```

第二周的学习目标并不是让你熟练使用某个 Agent 框架，而是让你能够理解框架内部正在做什么。

掌握这些基础之后，第三周我们就可以正式进入 Agent 核心原理。

## 十、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第二周综合项目验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/4 必做</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **A：运行完整项目（必做）**
      <div class="d-caption">成功查询模拟天气、计算乘法并拒绝未知工具。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **B：扩展计算器（必做）**
      <div class="d-caption">新增减法运算和对应的 Mock 请求，验证12−8=4。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **C：补充异常测试（必做）**
      <div class="d-caption">覆盖额外字段、未知工具、超范围数字、字符串数字和未知城市。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **D：增加工具调用日志（必做）**
      <div class="d-caption">记录工具名称、耗时和成功状态，不记录敏感原始输入。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **E：接入真实天气服务（选做）**
      <div class="d-caption">标记数据来源与更新时间，接口失败时不得编造天气。</div>
    </span></label><div class="d-caption">此清单仅供自我检查，尚未收到你的实际作业。</div></div>
```

提交作业时，除了源码和测试结果，还请回答一个架构设计问题：

假如未来这个助理需要接入 100 个企业业务工具，我们是否应该继续在 `execute()` 函数中编写 100 个 `if` 分支？有没有更好的工具注册与管理方式？

这个问题将成为第三周工具注册与 Schema 课程的切入点。

## 十一、参考资料

| 资料 | 学习内容 |
|---|---|
| [Python 3.11 operator 文档](https://docs.python.org/3.11/library/operator.html) | 安全的固定运算映射 |
| [Python 3.11 JSON 文档](https://docs.python.org/3.11/library/json.html) | 结构化数据序列化 |
| [Python 3.11 math 文档](https://docs.python.org/3.11/library/math.html) | 数值合法性判断 |
| [JSON Schema](https://json-schema.org/understanding-json-schema/) | 工具参数契约 |
| [OpenAI Function Calling 指南](https://platform.openai.com/docs/guides/function-calling) | 真实模型工具调用机制 |

本课使用稳定的 Python 标准库功能。上述资料为参考入口，本次未实时核验网页版本，也未调用任何供应商模型 SDK。

## 十三、课后自测与答案

```widget
<div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第14课知识测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5</div></div>
```

提交并查看答案解析

---

## 五、理解模型参数校验与安全边界

我们再深入思考一个问题：如果模型生成了错误的调用参数，会发生什么？

工具执行层安全测试台
模拟本课 Python 校验逻辑，观察非法调用是否被拒绝。
工具名称

执行工具

网页实验会先将数字输入转换为数值；Python 源码则直接校验传入对象的实际类型。

通过这个实验，你应该建立一个非常重要的认知：

**Prompt 是行为指导，权限控制才是执行边界。**

不能因为我们在系统提示词中写了“禁止删除数据库”，就认为模型永远不会提出删除数据库的请求。真正的安全保证必须建立在执行层。

## 六、接入真实大模型后会发生什么？

当前架构中的 Mock 模型可以替换为真实模型适配器。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;">🧪</span>
        <strong>Mock Model</strong>
        <div class="d-caption">固定测试数据</div>
        <div class="d-caption">无需 API Key</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;">🧠</span>
        <strong>真实 LLM API</strong>
        <div class="d-caption">自然语言理解</div>
        <div class="d-caption">通常需要 API Key</div>
      </div>
    </div></div><svg viewBox="0 0 300 38" height="38px">
    <path d="M75 0 V15 H150 V36 M225 0 V15 H150" stroke="currentColor" stroke-opacity=".5" fill="none" stroke-width="1.5"></path>
    <path d="M145 30 L150 37 L155 30" stroke="currentColor" stroke-opacity=".5" fill="none"></path>
  </svg><div class="d-box d-theme-dark d-center" style="background:#2563eb;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>统一模型适配接口</strong></p><span style="font-size:.86em;">model(question) → Tool Call</span></div><div class="d-box d-center" style="text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">Assist Controller</p></div><div class="d-box d-center" style="text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-theme-dark d-center" style="background:#0d9488;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">Tool Executor</p><div class="d-caption">不因模型供应商变化而改变</div></div></div>
```

真实模型适配器需要完成以下工作：

1. 将用户输入、系统提示词和工具定义发送给模型。
2. 解析模型供应商返回的工具调用对象。
3. 将其转换成我们内部统一的 `name` 和 `args` 格式。
4. 执行工具，并在需要时将结果和调用标识回传模型。
5. 处理超时、限流、模型拒绝、普通文本回答及多个工具调用等情况。

本课没有实际调用真实模型 SDK，因此不需要 API Key，也没有引入未经核实的最新 SDK 接口。

这个设计还有一个好处：未来无论使用 OpenAI、Claude、DeepSeek 还是本地模型，工具执行层都可以保持相对稳定。

## 七、测试与评测

上一课学习的评测知识，现在就可以应用到我们的项目中。

### 7.1 自动化测试

以下测试与上文实现配套使用：

```python
assert assist("12乘8")["result"]["value"] == 96

assert (
    assist("上海天气")["result"]["source"]
    == "mock"
)

assert not assist("删除数据库")["ok"]

assert not assist(
    "x",
    lambda _: {
        "name": "calculator",
        "args": {
            "op": "mul",
            "a": True,
            "b": 8
        }
    }
)["ok"]

assert not assist(
    "x",
    lambda _: {
        "name": "weather",
        "args": {
            "city": "未知"
        }
    }
)["ok"]
```

这里通过注入自定义模型函数，模拟大模型产生非法参数的情况。

### 7.2 本次实际测试结果

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">实际执行测试</div><div class="d-title" style="font-size:1.55em">5 / 5 通过</div><div class="d-caption">Python 3.13.5 · 无第三方依赖</div></div><svg viewBox="0 0 100 100" width="90px" height="90px">
      <circle cx="50" cy="50" r="39" fill="none" stroke="#16a34a" stroke-width="9"></circle>
      <text x="50" y="55" text-anchor="middle" font-size="23" font-weight="bold" fill="currentColor">100%</text>
    </svg></div>
```

---

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

配套测试共五项断言，按上文步骤创建文件后可自行执行验证。这个结果证明了当前有限测试范围内的代码行为符合预期，但不能证明它已经达到生产环境的安全要求。

## 八、我们已经开发出 Agent 了吗？

还没有实现完整意义上的自主 Agent。

目前的程序只有一次模型调用、一次工具执行，然后返回结果。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <strong>本课的工具助理</strong>

          <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">接收请求</span>
          </div>
          <span class="d-icon" style="color:var(--d-t2);">↓</span>

          <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">模型选择工具</span>
          </div>
          <span class="d-icon" style="color:var(--d-t2);">↓</span>

          <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">执行工具</span>
          </div>
          <span class="d-icon" style="color:var(--d-t2);">↓</span>

          <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">返回结果</span>
          </div>

        <div class="d-caption">单次工具调用</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <strong>具备循环的 Agent</strong>
        <svg viewBox="0 0 155 240" width="100%">

            <rect x="5" y="3" width="114" height="32" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="62" y="23" text-anchor="middle" fill="currentColor" font-size="11">接收目标</text>
            <path d="M62 35 V48" stroke="currentColor" stroke-opacity=".5"></path>

            <rect x="5" y="48" width="114" height="32" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="62" y="68" text-anchor="middle" fill="currentColor" font-size="11">分析与规划</text>
            <path d="M62 80 V93" stroke="currentColor" stroke-opacity=".5"></path>

            <rect x="5" y="93" width="114" height="32" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="62" y="113" text-anchor="middle" fill="currentColor" font-size="11">执行工具</text>
            <path d="M62 125 V138" stroke="currentColor" stroke-opacity=".5"></path>

            <rect x="5" y="138" width="114" height="32" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="62" y="158" text-anchor="middle" fill="currentColor" font-size="11">观察执行结果</text>

          <path d="M119 154 H144 V64 H119" stroke="#0d9488" stroke-width="1.8" fill="none"></path>
          <path d="M125 60 L119 64 L125 68" stroke="#0d9488" fill="none"></path>
          <text x="137" y="110" text-anchor="middle" fill="#0d9488" font-size="10" transform="rotate(-90 137 110)">继续迭代</text>
          <path d="M62 170 V195" stroke="currentColor" stroke-opacity=".5"></path>
          <rect x="5" y="195" width="114" height="32" rx="6" fill="#0d9488"></rect>
          <text x="62" y="215" text-anchor="middle" fill="#fff" font-size="11">完成或终止任务</text>
        </svg>
        <div class="d-caption">多步骤观察与执行</div>
      </div>
    </div></div></div>
```

例如，用户提出一个更复杂的需求：

“帮我查询上海的天气，判断是否需要携带雨具，再计算三天的差旅费用。”

当前程序无法自动拆分并连续完成这些任务。

而具备自主控制循环的 Agent 可以根据中间结果决定下一步操作，并判断什么时候应该结束任务。

这正是第三周即将学习的内容。

## 九、第二周知识体系回顾

```svg
<svg viewBox="0 0 340 310" width="100%">
    <rect x="95" y="126" width="150" height="57" rx="10" fill="#2563eb"></rect>
    <text x="170" y="149" text-anchor="middle" fill="#fff" font-size="15" font-weight="bold">AI 应用开发基础</text>
    <text x="170" y="167" text-anchor="middle" fill="#dbeafe" font-size="11">第二周知识体系</text>

      <path d="M170 126 L77 53" fill="none" stroke="#0d9488" stroke-opacity=".45"></path>
      <rect x="2" y="3" width="150" height="50" rx="7" fill="#0d9488" fill-opacity=".12" stroke="#0d9488" stroke-opacity=".4"></rect>
      <text x="77" y="21" text-anchor="middle" fill="#0d9488" font-size="10">Day08</text>
      <text x="77" y="38" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">Prompt 基本原则</text>

      <path d="M170 126 L263 53" fill="none" stroke="#0d9488" stroke-opacity=".45"></path>
      <rect x="188" y="3" width="150" height="50" rx="7" fill="#0d9488" fill-opacity=".12" stroke="#0d9488" stroke-opacity=".4"></rect>
      <text x="263" y="21" text-anchor="middle" fill="#0d9488" font-size="10">Day09</text>
      <text x="263" y="38" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">Few-shot 示例</text>

      <path d="M170 126 L77 115" fill="none" stroke="#7c3aed" stroke-opacity=".45"></path>
      <rect x="2" y="65" width="150" height="50" rx="7" fill="#7c3aed" fill-opacity=".12" stroke="#7c3aed" stroke-opacity=".4"></rect>
      <text x="77" y="83" text-anchor="middle" fill="#7c3aed" font-size="10">Day10</text>
      <text x="77" y="100" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">任务拆分与边界</text>

      <path d="M170 126 L263 115" fill="none" stroke="#7c3aed" stroke-opacity=".45"></path>
      <rect x="188" y="65" width="150" height="50" rx="7" fill="#7c3aed" fill-opacity=".12" stroke="#7c3aed" stroke-opacity=".4"></rect>
      <text x="263" y="83" text-anchor="middle" fill="#7c3aed" font-size="10">Day11</text>
      <text x="263" y="100" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">Tool Calling</text>

      <path d="M170 183 L77 207" fill="none" stroke="#d97706" stroke-opacity=".45"></path>
      <rect x="2" y="207" width="150" height="50" rx="7" fill="#d97706" fill-opacity=".12" stroke="#d97706" stroke-opacity=".4"></rect>
      <text x="77" y="225" text-anchor="middle" fill="#d97706" font-size="10">Day12</text>
      <text x="77" y="242" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">流式与错误处理</text>

      <path d="M170 183 L263 207" fill="none" stroke="#d97706" stroke-opacity=".45"></path>
      <rect x="188" y="207" width="150" height="50" rx="7" fill="#d97706" fill-opacity=".12" stroke="#d97706" stroke-opacity=".4"></rect>
      <text x="263" y="225" text-anchor="middle" fill="#d97706" font-size="10">Day13</text>
      <text x="263" y="242" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">模型评测</text>

    <rect x="52" y="274" width="236" height="31" rx="7" fill="#15803d"></rect>
    <text x="170" y="294" text-anchor="middle" fill="#fff" font-size="12" font-weight="bold">Day14 综合项目：工具调用助理</text>
  </svg>
```

第二周的学习目标并不是让你熟练使用某个 Agent 框架，而是让你能够理解框架内部正在做什么。

掌握这些基础之后，第三周我们就可以正式进入 Agent 核心原理。

## 十、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第二周综合项目验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/4 必做</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **A：运行完整项目（必做）**
      <div class="d-caption">成功查询模拟天气、计算乘法并拒绝未知工具。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **B：扩展计算器（必做）**
      <div class="d-caption">新增减法运算和对应的 Mock 请求，验证12−8=4。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **C：补充异常测试（必做）**
      <div class="d-caption">覆盖额外字段、未知工具、超范围数字、字符串数字和未知城市。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **D：增加工具调用日志（必做）**
      <div class="d-caption">记录工具名称、耗时和成功状态，不记录敏感原始输入。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **E：接入真实天气服务（选做）**
      <div class="d-caption">标记数据来源与更新时间，接口失败时不得编造天气。</div>
    </span></label><div class="d-caption">此清单仅供自我检查，尚未收到你的实际作业。</div></div>
```

提交作业时，除了源码和测试结果，还请回答一个架构设计问题：

假如未来这个助理需要接入 100 个企业业务工具，我们是否应该继续在 `execute()` 函数中编写 100 个 `if` 分支？有没有更好的工具注册与管理方式？

这个问题将成为第三周工具注册与 Schema 课程的切入点。

## 十一、参考资料

| 资料 | 学习内容 |
|---|---|
| [Python 3.11 operator 文档](https://docs.python.org/3.11/library/operator.html) | 安全的固定运算映射 |
| [Python 3.11 JSON 文档](https://docs.python.org/3.11/library/json.html) | 结构化数据序列化 |
| [Python 3.11 math 文档](https://docs.python.org/3.11/library/math.html) | 数值合法性判断 |
| [JSON Schema](https://json-schema.org/understanding-json-schema/) | 工具参数契约 |
| [OpenAI Function Calling 指南](https://platform.openai.com/docs/guides/function-calling) | 真实模型工具调用机制 |

本课使用稳定的 Python 标准库功能。上述资料为参考入口，本次未实时核验网页版本，也未调用任何供应商模型 SDK。

## 十三、课后自测与答案

```widget
<div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第14课知识测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5</div></div>
```

提交并查看答案解析

---

## 五、理解模型参数校验与安全边界

我们再深入思考一个问题：如果模型生成了错误的调用参数，会发生什么？

工具执行层安全测试台
模拟本课 Python 校验逻辑，观察非法调用是否被拒绝。
工具名称

执行工具

网页实验会先将数字输入转换为数值；Python 源码则直接校验传入对象的实际类型。

通过这个实验，你应该建立一个非常重要的认知：

**Prompt 是行为指导，权限控制才是执行边界。**

不能因为我们在系统提示词中写了“禁止删除数据库”，就认为模型永远不会提出删除数据库的请求。真正的安全保证必须建立在执行层。

## 六、接入真实大模型后会发生什么？

当前架构中的 Mock 模型可以替换为真实模型适配器。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;">🧪</span>
        <strong>Mock Model</strong>
        <div class="d-caption">固定测试数据</div>
        <div class="d-caption">无需 API Key</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;">🧠</span>
        <strong>真实 LLM API</strong>
        <div class="d-caption">自然语言理解</div>
        <div class="d-caption">通常需要 API Key</div>
      </div>
    </div></div><svg viewBox="0 0 300 38" height="38px">
    <path d="M75 0 V15 H150 V36 M225 0 V15 H150" stroke="currentColor" stroke-opacity=".5" fill="none" stroke-width="1.5"></path>
    <path d="M145 30 L150 37 L155 30" stroke="currentColor" stroke-opacity=".5" fill="none"></path>
  </svg><div class="d-box d-theme-dark d-center" style="background:#2563eb;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>统一模型适配接口</strong></p><span style="font-size:.86em;">model(question) → Tool Call</span></div><div class="d-box d-center" style="text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">Assist Controller</p></div><div class="d-box d-center" style="text-align:center;"><span class="d-icon" style="color:var(--d-t2);">↓</span></div><div class="d-box d-theme-dark d-center" style="background:#0d9488;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">Tool Executor</p><div class="d-caption">不因模型供应商变化而改变</div></div></div>
```

真实模型适配器需要完成以下工作：

1. 将用户输入、系统提示词和工具定义发送给模型。
2. 解析模型供应商返回的工具调用对象。
3. 将其转换成我们内部统一的 `name` 和 `args` 格式。
4. 执行工具，并在需要时将结果和调用标识回传模型。
5. 处理超时、限流、模型拒绝、普通文本回答及多个工具调用等情况。

本课没有实际调用真实模型 SDK，因此不需要 API Key，也没有引入未经核实的最新 SDK 接口。

这个设计还有一个好处：未来无论使用 OpenAI、Claude、DeepSeek 还是本地模型，工具执行层都可以保持相对稳定。

## 七、测试与评测

上一课学习的评测知识，现在就可以应用到我们的项目中。

### 7.1 自动化测试

以下测试与上文实现配套使用：

```python
assert assist("12乘8")["result"]["value"] == 96

assert (
    assist("上海天气")["result"]["source"]
    == "mock"
)

assert not assist("删除数据库")["ok"]

assert not assist(
    "x",
    lambda _: {
        "name": "calculator",
        "args": {
            "op": "mul",
            "a": True,
            "b": 8
        }
    }
)["ok"]

assert not assist(
    "x",
    lambda _: {
        "name": "weather",
        "args": {
            "city": "未知"
        }
    }
)["ok"]
```

这里通过注入自定义模型函数，模拟大模型产生非法参数的情况。

### 7.2 本次实际测试结果

```widget
<div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><div class="d-caption">实际执行测试</div><div class="d-title" style="font-size:1.55em">5 / 5 通过</div><div class="d-caption">Python 3.13.5 · 无第三方依赖</div></div><svg viewBox="0 0 100 100" width="90px" height="90px">
      <circle cx="50" cy="50" r="39" fill="none" stroke="#16a34a" stroke-width="9"></circle>
      <text x="50" y="55" text-anchor="middle" font-size="23" font-weight="bold" fill="currentColor">100%</text>
    </svg></div>
```

---

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

```widget
<div class="d-row" style="align-items:center;"><span class="d-icon" style="color:#16a34a;">✅</span><div class="d-box d-col" style="flex:1 1 0%;"><span style="font-size:.86em;"></span></div><div class="d-caption">通过</div></div>
```

配套测试共五项断言，按上文步骤创建文件后可自行执行验证。这个结果证明了当前有限测试范围内的代码行为符合预期，但不能证明它已经达到生产环境的安全要求。

## 八、我们已经开发出 Agent 了吗？

还没有实现完整意义上的自主 Agent。

目前的程序只有一次模型调用、一次工具执行，然后返回结果。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <strong>本课的工具助理</strong>

          <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">接收请求</span>
          </div>
          <span class="d-icon" style="color:var(--d-t2);">↓</span>

          <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">模型选择工具</span>
          </div>
          <span class="d-icon" style="color:var(--d-t2);">↓</span>

          <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">执行工具</span>
          </div>
          <span class="d-icon" style="color:var(--d-t2);">↓</span>

          <div class="d-box d-border d-center" style="width:100%;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
            <span style="font-size:.86em;">返回结果</span>
          </div>

        <div class="d-caption">单次工具调用</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="text-align:center;">
        <strong>具备循环的 Agent</strong>
        <svg viewBox="0 0 155 240" width="100%">

            <rect x="5" y="3" width="114" height="32" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="62" y="23" text-anchor="middle" fill="currentColor" font-size="11">接收目标</text>
            <path d="M62 35 V48" stroke="currentColor" stroke-opacity=".5"></path>

            <rect x="5" y="48" width="114" height="32" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="62" y="68" text-anchor="middle" fill="currentColor" font-size="11">分析与规划</text>
            <path d="M62 80 V93" stroke="currentColor" stroke-opacity=".5"></path>

            <rect x="5" y="93" width="114" height="32" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="62" y="113" text-anchor="middle" fill="currentColor" font-size="11">执行工具</text>
            <path d="M62 125 V138" stroke="currentColor" stroke-opacity=".5"></path>

            <rect x="5" y="138" width="114" height="32" rx="6" fill="#2563eb" fill-opacity=".12" stroke="#2563eb" stroke-opacity=".5"></rect>
            <text x="62" y="158" text-anchor="middle" fill="currentColor" font-size="11">观察执行结果</text>

          <path d="M119 154 H144 V64 H119" stroke="#0d9488" stroke-width="1.8" fill="none"></path>
          <path d="M125 60 L119 64 L125 68" stroke="#0d9488" fill="none"></path>
          <text x="137" y="110" text-anchor="middle" fill="#0d9488" font-size="10" transform="rotate(-90 137 110)">继续迭代</text>
          <path d="M62 170 V195" stroke="currentColor" stroke-opacity=".5"></path>
          <rect x="5" y="195" width="114" height="32" rx="6" fill="#0d9488"></rect>
          <text x="62" y="215" text-anchor="middle" fill="#fff" font-size="11">完成或终止任务</text>
        </svg>
        <div class="d-caption">多步骤观察与执行</div>
      </div>
    </div></div></div>
```

例如，用户提出一个更复杂的需求：

“帮我查询上海的天气，判断是否需要携带雨具，再计算三天的差旅费用。”

当前程序无法自动拆分并连续完成这些任务。

而具备自主控制循环的 Agent 可以根据中间结果决定下一步操作，并判断什么时候应该结束任务。

这正是第三周即将学习的内容。

## 九、第二周知识体系回顾

```svg
<svg viewBox="0 0 340 310" width="100%">
    <rect x="95" y="126" width="150" height="57" rx="10" fill="#2563eb"></rect>
    <text x="170" y="149" text-anchor="middle" fill="#fff" font-size="15" font-weight="bold">AI 应用开发基础</text>
    <text x="170" y="167" text-anchor="middle" fill="#dbeafe" font-size="11">第二周知识体系</text>

      <path d="M170 126 L77 53" fill="none" stroke="#0d9488" stroke-opacity=".45"></path>
      <rect x="2" y="3" width="150" height="50" rx="7" fill="#0d9488" fill-opacity=".12" stroke="#0d9488" stroke-opacity=".4"></rect>
      <text x="77" y="21" text-anchor="middle" fill="#0d9488" font-size="10">Day08</text>
      <text x="77" y="38" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">Prompt 基本原则</text>

      <path d="M170 126 L263 53" fill="none" stroke="#0d9488" stroke-opacity=".45"></path>
      <rect x="188" y="3" width="150" height="50" rx="7" fill="#0d9488" fill-opacity=".12" stroke="#0d9488" stroke-opacity=".4"></rect>
      <text x="263" y="21" text-anchor="middle" fill="#0d9488" font-size="10">Day09</text>
      <text x="263" y="38" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">Few-shot 示例</text>

      <path d="M170 126 L77 115" fill="none" stroke="#7c3aed" stroke-opacity=".45"></path>
      <rect x="2" y="65" width="150" height="50" rx="7" fill="#7c3aed" fill-opacity=".12" stroke="#7c3aed" stroke-opacity=".4"></rect>
      <text x="77" y="83" text-anchor="middle" fill="#7c3aed" font-size="10">Day10</text>
      <text x="77" y="100" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">任务拆分与边界</text>

      <path d="M170 126 L263 115" fill="none" stroke="#7c3aed" stroke-opacity=".45"></path>
      <rect x="188" y="65" width="150" height="50" rx="7" fill="#7c3aed" fill-opacity=".12" stroke="#7c3aed" stroke-opacity=".4"></rect>
      <text x="263" y="83" text-anchor="middle" fill="#7c3aed" font-size="10">Day11</text>
      <text x="263" y="100" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">Tool Calling</text>

      <path d="M170 183 L77 207" fill="none" stroke="#d97706" stroke-opacity=".45"></path>
      <rect x="2" y="207" width="150" height="50" rx="7" fill="#d97706" fill-opacity=".12" stroke="#d97706" stroke-opacity=".4"></rect>
      <text x="77" y="225" text-anchor="middle" fill="#d97706" font-size="10">Day12</text>
      <text x="77" y="242" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">流式与错误处理</text>

      <path d="M170 183 L263 207" fill="none" stroke="#d97706" stroke-opacity=".45"></path>
      <rect x="188" y="207" width="150" height="50" rx="7" fill="#d97706" fill-opacity=".12" stroke="#d97706" stroke-opacity=".4"></rect>
      <text x="263" y="225" text-anchor="middle" fill="#d97706" font-size="10">Day13</text>
      <text x="263" y="242" text-anchor="middle" fill="currentColor" font-size="12" font-weight="bold">模型评测</text>

    <rect x="52" y="274" width="236" height="31" rx="7" fill="#15803d"></rect>
    <text x="170" y="294" text-anchor="middle" fill="#fff" font-size="12" font-weight="bold">Day14 综合项目：工具调用助理</text>
  </svg>
```

第二周的学习目标并不是让你熟练使用某个 Agent 框架，而是让你能够理解框架内部正在做什么。

掌握这些基础之后，第三周我们就可以正式进入 Agent 核心原理。

## 十、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第二周综合项目验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/4 必做</div></div><div class="d-box d-bar" style="background:var(--d-track);height:6px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:6px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **A：运行完整项目（必做）**
      <div class="d-caption">成功查询模拟天气、计算乘法并拒绝未知工具。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **B：扩展计算器（必做）**
      <div class="d-caption">新增减法运算和对应的 Mock 请求，验证12−8=4。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **C：补充异常测试（必做）**
      <div class="d-caption">覆盖额外字段、未知工具、超范围数字、字符串数字和未知城市。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **D：增加工具调用日志（必做）**
      <div class="d-caption">记录工具名称、耗时和成功状态，不记录敏感原始输入。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **E：接入真实天气服务（选做）**
      <div class="d-caption">标记数据来源与更新时间，接口失败时不得编造天气。</div>
    </span></label><div class="d-caption">此清单仅供自我检查，尚未收到你的实际作业。</div></div>
```

提交作业时，除了源码和测试结果，还请回答一个架构设计问题：

假如未来这个助理需要接入 100 个企业业务工具，我们是否应该继续在 `execute()` 函数中编写 100 个 `if` 分支？有没有更好的工具注册与管理方式？

这个问题将成为第三周工具注册与 Schema 课程的切入点。

## 十一、参考资料

| 资料 | 学习内容 |
|---|---|
| [Python 3.11 operator 文档](https://docs.python.org/3.11/library/operator.html) | 安全的固定运算映射 |
| [Python 3.11 JSON 文档](https://docs.python.org/3.11/library/json.html) | 结构化数据序列化 |
| [Python 3.11 math 文档](https://docs.python.org/3.11/library/math.html) | 数值合法性判断 |
| [JSON Schema](https://json-schema.org/understanding-json-schema/) | 工具参数契约 |
| [OpenAI Function Calling 指南](https://platform.openai.com/docs/guides/function-calling) | 真实模型工具调用机制 |

本课使用稳定的 Python 标准库功能。上述资料为参考入口，本次未实时核验网页版本，也未调用任何供应商模型 SDK。

## 十三、课后自测与答案

```widget
<div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第14课知识测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5</div></div>
```

提交并查看答案解析

---
