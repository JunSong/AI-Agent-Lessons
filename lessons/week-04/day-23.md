---
lesson: 23
week: 4
day: 2
title: "LLM SDK 封装与模型适配器"
duration: "70分钟"
license: CC-BY-NC-SA-4.0
---
# 第 23 课：LLM SDK 封装与模型适配器
```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">W4 · Day2｜Agent 工程开发</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计学习时间：70分钟</div></div>
```

```widget
<div class="d-row" style=""><span style="color:var(--d-t2);font-size:.86em;">课程推送进度</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>23 / 84</strong></p></div>
```

27.4% · 从业务服务走向可替换的模型能力

上一节课，我们使用 FastAPI 将工单分析程序封装成了一个 HTTP 服务，建立了 API 接入层与业务服务层之间的边界。

今天，我们要解决另一个非常重要的工程问题：

**如果一个 Agent 最初使用 OpenAI 的模型，后来需要切换到 DeepSeek、Claude 或企业内部部署的模型，是否需要修改整个 Agent 系统？**

一个设计合理的 Agent 系统，不应该因为更换模型供应商，就被迫重写业务代码。

今天学习的模型适配器，也是理解大模型网关底层设计的重要基础。

## 一、学习目标

- 理解模型、模型 API、SDK、Model Client、Adapter 和 Model Gateway 之间的区别。
- 掌握依赖倒置、适配器模式、统一请求响应结构以及模型异常转换。
- 使用 Python 实现一个可替换模型供应商、可统计 Token、支持无密钥测试的模型调用层。

| 学习环节 | 建议时间 |
|---|---|
| 核心概念与原理 | 20分钟 |
| 模型适配器架构 | 15分钟 |
| 企业案例 | 10分钟 |
| 编码实践 | 20分钟 |
| 自测 | 5分钟 |

## 二、先理解今天要学习的组件

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#2563eb12;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Agent Runtime</strong></p><div class="d-caption">理解任务、规划、执行、状态管理</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div><div class="d-box d-border" style="background:#2563eb0c;border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Model Client</div><div class="d-caption">今天要实现的统一模型调用层</div><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">统一请求</span></div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">统一响应</span></div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Token 统计</span></div>
        </div><div class="d-grid-item">
          <div class="d-box d-center" style="background:var(--d-panel);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">异常转换</span></div>
        </div></div></div><svg viewBox="0 0 320 35" width="100%">
    <path d="M160 0 V15 H40 V35 M160 15 H120 V35 M160 15 H200 V35 M160 15 H280 V35" fill="none" stroke="currentColor" opacity=".5"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(4,minmax(0,1fr));gap:calc(var(--d-unit)*1);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;font-weight:600;">OpenAI</span>
          <div class="d-caption">Adapter</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;font-weight:600;">Claude</span>
          <div class="d-caption">Adapter</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;font-weight:600;">DeepSeek</span>
          <div class="d-caption">Adapter</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span style="font-size:.86em;font-weight:600;">Mock</span>
          <div class="d-caption">Adapter</div>
        </div>
      </div></div><div class="d-caption">目标架构示意，本课实现 OpenAI Adapter 与 Mock Adapter。</div></div>
```

这里有一个很重要的设计原则：上层 Agent 只关心模型能提供什么能力，不应该关心模型供应商具体如何实现这些能力。

## 三、模型、API、SDK 到底有什么区别？

### 3.1 六个容易混淆的概念

| 概念 | 主要职责 |
|---|---|
| LLM | 执行模型推理，生成内容 |
| Model API | 对外提供模型访问协议 |
| SDK | 帮助开发者调用供应商 API |
| Model Client | 应用内部统一的模型调用接口 |
| Adapter | 将供应商接口转换为内部接口 |
| Model Gateway | 集中管理模型访问、路由、额度和治理 |

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box" style="background:#2563eb12;border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>业务代码</strong></p><div class="d-caption">我需要分析这条客服工单</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div><div class="d-box" style="background:#2563eb12;border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Model Client</strong></p><div class="d-caption">generate(messages)</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div><div class="d-box" style="background:#0d948812;border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Adapter</strong></p><div class="d-caption">转换请求、响应与异常</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div><div class="d-box" style="background:#7c3aed12;border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>供应商 SDK</strong></p><div class="d-caption">封装 HTTP 请求与通信细节</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div><div class="d-box" style="background:#d9770612;border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Model API</strong></p><div class="d-caption">接收模型推理请求</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div><div class="d-box" style="background:#64748b12;border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>大语言模型</strong></p><div class="d-caption">执行推理并生成 Token</div></div></div>
```

SDK 并不是模型本身。它通常只是运行在我们应用程序中的一个客户端库，负责请求序列化、身份认证、网络通信、响应解析等工作。

例如，你通过 Python SDK 调用一个云端大模型，并不意味着这个模型运行在你的 Mac 上。

真正的推理通常发生在供应商的服务器上。

### 3.2 Model Client 和 Model Gateway 有什么区别？

这是两个不同层次的抽象。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>Model Client</strong>
      <div class="d-caption">应用内部组件</div>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">Agent 应用</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">Model Client</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">模型 API</div>
      <span style="font-size:.86em;">主要解决代码解耦、协议适配和可测试性。</span>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);">
      <strong>Model Gateway</strong>
      <div class="d-caption">独立服务或集中治理层</div>
      <div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">多个 Agent 应用</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-center" style="background:#0d948815;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">Model Gateway</div>
      <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
      <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">多个模型 API</div>
      <span style="font-size:.86em;">主要解决集中路由、权限、计量和额度治理。</span>
    </div>
  </div></div>
```

两者并不互斥。一个 Agent 可以通过自己的 Model Client 调用企业统一的大模型网关，再由网关选择实际供应商。

本节课不开发完整网关，而是先建立应用内部的模型抽象。

## 四、为什么不能直接在业务代码中使用 SDK？

假设我们开发了一个企业客服工单 Agent。

最简单的写法可能是：

```python
from openai import OpenAI

client = OpenAI()

def analyze_ticket(ticket):
    response = client.chat.completions.create(
        model="your-model",
        messages=[
            {
                "role": "user",
                "content": ticket
            }
        ]
    )

    return response.choices[0].message.content
```

这段代码可以作为快速验证，但随着系统规模扩大，会产生一些问题。

### 4.1 供应商耦合

业务代码直接依赖了供应商的 SDK、消息格式、响应格式和异常类型。

一旦更换供应商，这些代码可能全部需要调整。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">直接依赖 SDK</div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">客服 Agent</span></div></div><div class="d-grid-item"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">报表 Agent</span></div></div><div class="d-grid-item"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">知识库 Agent</span></div></div></div><svg viewBox="0 0 320 35" width="100%">
    <path d="M53 0 V15 H160 V35 M160 0 V15 M267 0 V15 H160" fill="none" stroke="#dc2626"></path>
  </svg><div class="d-box d-center" style="background:#dc262610;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>供应商 SDK</strong></p><div class="d-caption">更换供应商可能影响多个业务模块</div></div><hr class="d-divider"/><div class="d-title" style="font-size:1.14em">依赖统一接口</div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">客服 Agent</span></div></div><div class="d-grid-item"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">报表 Agent</span></div></div><div class="d-grid-item"><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">知识库 Agent</span></div></div></div><svg viewBox="0 0 320 35" width="100%">
    <path d="M53 0 V15 H160 V35 M160 0 V15 M267 0 V15 H160" fill="none" stroke="currentColor" opacity=".5"></path>
  </svg><div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">Model Client Interface</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item"><div class="d-box d-center" style="background:#0d948812;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Adapter A</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:#0d948812;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Adapter B</span></div></div><div class="d-grid-item"><div class="d-box d-center" style="background:#0d948812;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Mock</span></div></div></div><div class="d-caption">供应商差异被限制在适配器内部。</div></div>
```

### 4.2 重复实现公共逻辑

如果有十个业务模块分别调用模型 SDK，那么可能出现十套超时配置、异常处理、Token 统计和日志记录逻辑。

更严重的是，这十套实现可能不一致。

例如，有的模块遇到超时会重试三次，有的会重试十次，有的没有设置超时。这会直接影响企业系统的稳定性与成本。

### 4.3 难以进行自动化测试

如果业务函数直接调用真实模型，每次运行测试都可能产生费用，而且模型输出并不总是完全一致。

使用 Mock Model Client 后，我们就可以在不调用真实模型的情况下，验证业务流程是否正确。

## 五、适配器模式与依赖倒置

### 5.1 什么是 Adapter Pattern？

适配器模式是一种结构型设计模式，其作用是让原本接口不兼容的组件能够协同工作。

可以把它理解成电源转换插头。

```svg
<svg viewBox="0 0 340 160" width="100%">
    <rect x="10" y="35" width="90" height="85" rx="12" fill="#2563eb12" stroke="#648bc8"></rect>
    <rect x="35" y="51" width="12" height="27" rx="3" fill="#64748b"></rect>
    <rect x="63" y="51" width="12" height="27" rx="3" fill="#64748b"></rect>
    <text x="55" y="104" font-size="12" fill="currentColor" text-anchor="middle">统一接口</text>
    <path d="M102 77 H127" stroke="currentColor" stroke-width="1.5"></path>
    <rect x="127" y="24" width="87" height="107" rx="13" fill="#0d948818" stroke="#0d9488"></rect>
    <path d="M148 50 H193 M148 62 H193 M148 74 H193" stroke="#0d9488" stroke-width="3" stroke-linecap="round"></path>
    <text x="170" y="103" font-size="12" text-anchor="middle" fill="currentColor">Adapter</text>
    <path d="M214 77 H239" stroke="currentColor" stroke-width="1.5"></path>
    <rect x="239" y="35" width="90" height="85" rx="12" fill="#d9770612" stroke="#d97706"></rect>
    <circle cx="268" cy="65" r="7" fill="#64748b"></circle>
    <circle cx="300" cy="65" r="7" fill="#64748b"></circle>
    <text x="284" y="104" font-size="12" text-anchor="middle" fill="currentColor">供应商接口</text>
    <text x="170" y="151" font-size="11" text-anchor="middle" fill="currentColor">保持上层接口稳定，转换底层差异</text>
  </svg>
```

不同模型供应商可能拥有不同的接口，但我们可以在自己的系统中规定统一的调用方式：

```python
result = model_client.generate(messages)
```

至于底层调用的是哪家供应商，由具体适配器负责。

### 5.2 什么是依赖倒置？

依赖倒置原则强调，高层模块和低层模块应该依赖抽象，而不是让高层模块直接依赖低层实现。

在 Java 中，你可能使用 `interface`。

在 TypeScript 中，你可能使用接口类型。

Python 中可以使用 `Protocol` 或抽象基类实现类似的设计。

```text
from typing import Protocol

class ModelClient(Protocol):
    def generate(self, messages):
        ...
```

业务代码依赖的是 `ModelClient` 这个接口，而不是某个具体供应商。

值得注意的是，Python 的 `Protocol` 主要用于结构化类型检查，并不会自动完成运行时数据校验。

### 5.3 什么是依赖注入？

依赖注入是将业务模块需要的依赖从外部传入，而不是让业务模块自己创建依赖对象。

```python
class TicketAgent:

    def __init__(self, model_client):
        self.model_client = model_client
```

创建对象时：

```python
agent = TicketAgent(MockModelClient())
```

或者：

```python
agent = TicketAgent(OpenAIAdapter(...))
```

`TicketAgent` 不需要知道模型客户端是如何创建的。

这使得模型切换和单元测试都更加容易。

## 六、如何设计统一的模型请求和响应？

### 6.1 请求模型

对于最基础的文本生成任务，我们可以定义以下字段。

| 字段 | 含义 |
|---|---|
| messages | 输入消息列表 |
| role | 消息角色 |
| content | 消息内容 |
| model | 目标模型，由适配器配置 |
| timeout | 网络请求超时配置 |

在实际企业系统中，还可能需要支持多模态输入、工具定义、结构化输出和推理配置。

但是我们不应该为了追求所谓的万能接口，在第一版就把所有供应商的所有能力塞进同一个数据结构。

### 6.2 响应模型

假设两个模型供应商返回不同格式的响应。

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
      <div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <strong>供应商 A</strong>
        <span style="font-size:.86em;white-space:pre-wrap;word-break:break-word;display:block;font-family:"SF Mono",Menlo,Consolas,monospace;line-height:1.55;">choices[0]
  .message.content

usage
  .prompt_tokens
  .completion_tokens</span>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);">
        <strong>供应商 B</strong>
        <span style="font-size:.86em;white-space:pre-wrap;word-break:break-word;display:block;font-family:"SF Mono",Menlo,Consolas,monospace;line-height:1.55;">content[]
  .text

usage
  .input_tokens
  .output_tokens</span>
      </div>
    </div></div>
```

```svg
<svg viewBox="0 0 320 35" width="100%">
    <path d="M80 0 V15 H160 V35 M240 0 V15 H160" fill="none" stroke="currentColor" opacity=".5"></path>
  </svg>
```

**统一 ModelResponse**
{
  "text": "工单分析结果",
  "provider": "...",
  "model": "...",
  "input_tokens": 120,
  "output_tokens": 80,
  "finish_reason": "stop"
}

不同响应结构经过 Adapter 转换为内部统一结构。

需要特别注意：**统一字段不等于统一语义。**

不同模型对停止原因、缓存 Token、推理 Token、工具调用以及上下文的处理可能不同。

成熟的模型适配层应该保留必要的供应商原始信息，而不是为了统一接口丢失重要数据。

### 6.3 不支持的能力应该怎么办？

| 模型能力 | 模型 A | 模型 B | 模型 C |
|---|---|---|---|
| 文本生成 | 支持 | 支持 | 支持 |
| 工具调用 | 支持 | 支持 | 不支持 |
| 图片输入 | 支持 | 不支持 | 不支持 |
| 结构化输出 | 支持 | 支持 | 不支持 |

这是一个虚构的能力矩阵，用于说明设计问题。

如果业务要求工具调用，但当前模型不支持，适配器应该明确返回能力不支持的错误，而不是静默忽略工具参数。

后续可以设计 `ModelCapabilities` 来描述模型支持的能力，并在任务执行前进行检查。

## 七、Token Usage 与成本统计

在第3课，我们学习了 Token 和上下文窗口。现在要把这些知识应用到实际工程中。

模型调用结束后，供应商可能返回本次请求的 Token 使用量。

```json
{
  "input_tokens": 1200,
  "output_tokens": 300,
  "total_tokens": 1500
}
```

在简单计费模型下：

$$
Cost =
\frac{T_{in}P_{in}+T_{out}P_{out}}{10^6}
$$

其中价格单位为每百万 Token 的价格。

### 交互实验：模型调用成本计算器

```widget
<div class="d-box d-card" style=""><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <span class="d-label">每次输入 Token</span>
      <input class="d-field d-input" type="number" data-sid="c1" value="1200" placeholder=""/>
    </div><div class="d-grid-item">
      <span class="d-label">每次输出 Token</span>
      <input class="d-field d-input" type="number" data-sid="c2" value="300" placeholder=""/>
    </div><div class="d-grid-item">
      <span class="d-label">输入价格（美元/百万 Token）</span>
      <input class="d-field d-input" type="number" data-sid="c3" value="2" placeholder=""/>
    </div><div class="d-grid-item">
      <span class="d-label">输出价格（美元/百万 Token）</span>
      <input class="d-field d-input" type="number" data-sid="c4" value="8" placeholder=""/>
    </div></div><span class="d-label">每月模型调用次数</span><input class="d-field d-input" type="number" data-sid="c5" value="10000" placeholder=""/><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">单次调用成本</div>
      <div class="d-title" style="font-size:1.28em">$0.004800</div>
    </div><div class="d-grid-item">
      <div class="d-caption">预计每月成本</div>
      <div class="d-title" style="font-size:1.55em">$48</div>
    </div></div><div class="d-box d-bar" style="background:var(--d-panel2);height:22px;border-radius:6px;display:flex;flex-direction:row;overflow:hidden;"><div class="d-box" style="background:#2563eb;width:50%;"></div><div class="d-box d-col" style="background:#0d9488;flex:1 1 0%;"></div></div><div class="d-row" style=""><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#2563eb;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">输入成本</div></div><div style="flex:1;min-width:4px"></div><div class="d-row" style="align-items:center;gap:calc(var(--d-unit)*1);"><div class="d-box d-dot" style="background:#0d9488;width:10px;height:10px;display:inline-flex;align-items:center;justify-content:center;border-radius:4px;"></div><div class="d-caption">输出成本</div></div></div><div class="d-caption">使用虚构价格进行教学计算，不代表任何供应商的实际报价。未计入缓存折扣、工具费用和其他计费项目。</div></div>
```

对于企业 Agent，Token 统计还需要考虑以下情况：

- 一次 Agent 任务可能包含多次模型调用。
- 失败、超时和重试的请求也可能产生费用。
- 缓存 Token 和推理 Token 的计费规则可能不同。
- 供应商没有返回 Usage 时，应标记为未知，而不是直接记录为零。
- 额度检查、实际用量结算和账单对账是不同的环节。

例如，一个 Agent 执行任务时调用了三次模型：

```chart
{"chartType":"bar","xKey":"step","series":[{"dataKey":"input","label":"输入 Token"},{"dataKey":"output","label":"输出 Token"}],"data":[{"step":"任务规划","input":1200,"output":200},{"step":"分析数据","input":2400,"output":500},{"step":"生成报告","input":1800,"output":800}]}
```

整个任务的总消耗为 6900 Token，而不是最后一次调用的 2600 Token。

这就是为什么企业 Agent 通常需要同时记录任务级标识与模型调用级标识。

## 八、统一异常处理

模型调用可能失败。

但业务层不应该直接处理每个供应商 SDK 的全部异常类型。

我们可以建立统一的错误分类。

| 错误类型 | 常见原因 | 处理建议 |
|---|---|---|
| Authentication | API Key 无效 | 检查配置，不盲目重试 |
| RateLimit | 请求频率或额度限制 | 判断具体原因，必要时退避 |
| Timeout | 请求等待超时 | 在预算内有限重试 |
| Connection | 网络连接失败 | 检查网络，有限重试 |
| InvalidRequest | 参数不合法 | 修正请求 |
| ProviderError | 供应商服务异常 | 有限重试或受控降级 |
| InvalidResponse | 返回内容不符合契约 | 拒绝结果或进入异常处理 |

OpenAI Python SDK 提供了连接错误、超时错误、HTTP 状态错误等异常分类，同时支持配置请求超时和自动重试次数。

### 为什么不能无限重试？

假设一个 Agent 的每次模型请求都允许 SDK 重试两次，而 Agent 自己又允许额外重试两次。

那么一次逻辑模型调用最多可能触发：

$$
(1+2)\times(1+2)=9
$$

次实际请求尝试。

这就是多层重试放大问题。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">Agent 重试层：最多3次尝试</p></div><svg viewBox="0 0 320 30" width="100%">
    <path d="M160 0 V12 H53 V30 M160 12 V30 M160 12 H267 V30" stroke="currentColor" opacity=".5" fill="none"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-caption">第1次</div>

            <div class="d-box d-center" style="background:#d9770615;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">SDK 尝试 1</span></div>

            <div class="d-box d-center" style="background:#d9770615;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">SDK 尝试 2</span></div>

            <div class="d-box d-center" style="background:#d9770615;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">SDK 尝试 3</span></div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-caption">第2次</div>

            <div class="d-box d-center" style="background:#d9770615;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">SDK 尝试 1</span></div>

            <div class="d-box d-center" style="background:#d9770615;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">SDK 尝试 2</span></div>

            <div class="d-box d-center" style="background:#d9770615;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">SDK 尝试 3</span></div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-caption">第3次</div>

            <div class="d-box d-center" style="background:#d9770615;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">SDK 尝试 1</span></div>

            <div class="d-box d-center" style="background:#d9770615;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">SDK 尝试 2</span></div>

            <div class="d-box d-center" style="background:#d9770615;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);"><span style="font-size:.86em;">SDK 尝试 3</span></div>

        </div>
      </div></div><div class="d-title" style="font-size:1.28em">最多 9 次请求尝试</div><div class="d-caption">前提是各层均触发了允许重试的错误。</div></div>
```

企业系统应该明确重试由哪一层负责，并统一控制请求次数、截止时间和成本预算。

本节实践将关闭 SDK 自动重试，暂不实现上层自动重试。

## 九、企业案例：多模型客服工单分析

假设一家企业每天收到大量客服工单。

企业希望使用不同模型完成不同任务：

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><span class="d-icon" style="font-size:1.5em;">🎧</span><p class="d-p"><strong>客服工单系统</strong></p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">工单分析 Agent</p></div><svg viewBox="0 0 320 30" width="100%">
    <path d="M160 0 V12 H53 V30 M160 12 V30 M160 12 H267 V30" stroke="currentColor" opacity=".5" fill="none"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">◆</span>
          **简单分类**
          <div class="d-caption">低成本模型</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🧠</span>
          **复杂投诉**
          <div class="d-caption">高能力模型</div>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          <span class="d-icon" style="font-size:1.5em;">🛡️</span>
          **敏感工单**
          <div class="d-caption">内部模型</div>
        </div>
      </div></div><svg viewBox="0 0 320 30" width="100%">
    <path d="M53 0 V12 H160 V30 M160 0 V12 M267 0 V12 H160" stroke="currentColor" opacity=".5" fill="none"></path>
  </svg><div class="d-box d-center" style="background:#0d948812;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>统一结果与用量统计</strong></p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><span class="d-icon" style="font-size:1.5em;">👤</span><p class="d-p">人工客服审核</p></div></div>
```

这里的模型选择策略可以由企业规则、模型能力、数据敏感等级、成本预算等因素决定。

不是所有任务都应该交给最强的模型。

本案例中的 Agent 可以生成工单分类建议、摘要和处理建议，但不能直接批准退款、修改订单或将敏感工单发送给未经授权的外部供应商。

本课只实现模型适配层，尚不实现上述自动路由和敏感数据治理。

## 十、动手实践：实现统一 Model Client

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><span class="d-icon">📁</span><p class="d-p"><strong>day23-model-client/</strong></p></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:12px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>model_client.py</strong></p><div class="d-caption">统一接口、数据结构和异常</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:12px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>adapters.py</strong></p><div class="d-caption">Mock 与 OpenAI 适配器</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:12px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>main.py</strong></p><div class="d-caption">工单分析业务代码</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:12px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>test_model.py</strong></p><div class="d-caption">无密钥单元测试</div></div></div><div class="d-row" style="align-items:center;"><div class="d-box" style="width:12px;padding:0;margin:0;"></div><span class="d-icon" style="color:var(--d-t2);">📜</span><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>requirements.txt</strong></p><div class="d-caption">真实模型 SDK 依赖</div></div></div></div>
```

本节提供两种运行模式：

| 模式 | 是否需要 API Key | 是否产生模型费用 |
|---|---|---|
| Mock | 不需要 | 不产生 |
| OpenAI Adapter | 需要 | 可能产生 |

### 10.1 初始化项目

```bash
mkdir day23-model-client
cd day23-model-client

python3 -m venv .venv
source .venv/bin/activate
```

Mock 模式仅使用 Python 3.11+ 标准库，无需安装第三方依赖。

真实模型模式需要安装 OpenAI Python SDK。由于本次没有可用的已安装 SDK 环境进行兼容性测试，暂不声称某个版本已经通过实测。

```bash
python -m pip install openai
python -m pip show openai
```

安装后可以将实际版本固定到 `requirements.txt` 中。

### 10.2 定义统一接口

文件：`model_client.py`

```text
from dataclasses import dataclass
from typing import Protocol, Literal

@dataclass(frozen=True)
class Message:
    role: Literal["system", "user", "assistant"]
    content: str

@dataclass(frozen=True)
class Usage:
    input_tokens: int | None
    output_tokens: int | None

    @property
    def total_tokens(self) -> int | None:
        if (
            self.input_tokens is None
            or self.output_tokens is None
        ):
            return None

        return self.input_tokens + self.output_tokens

@dataclass(frozen=True)
class ModelResponse:
    text: str
    provider: str
    model: str
    usage: Usage
    finish_reason: str | None = None
    request_id: str | None = None

class ModelError(Exception):

    def __init__(self, code: str):
        self.code = code
        super().__init__(code)

class ModelClient(Protocol):

    def generate(
        self,
        messages: list[Message]
    ) -> ModelResponse:
        ...
```

这里有几个设计细节。

`dataclass` 用于定义内部数据结构；`frozen=True` 避免对象字段被随意修改；`Protocol` 定义适配器应该遵循的接口；`Usage` 使用 `None` 表示未知用量。

注意，`dataclass` 不会自动检查所有类型注解，因此在真实系统中仍需要对外部响应进行必要的校验。

### 10.3 实现 Mock Adapter

文件：`adapters.py`

```python
from model_client import (
    Message,
    Usage,
    ModelResponse,
    ModelError,
)

class MockModelClient:

    def generate(
        self,
        messages: list[Message]
    ) -> ModelResponse:

        return ModelResponse(
            text="物流问题，建议人工跟进。",
            provider="mock",
            model="mock-v1",
            usage=Usage(
                input_tokens=100,
                output_tokens=20
            ),
            finish_reason="stop"
        )
```

这个 Mock 客户端不进行真实推理。

它的作用是模拟一个符合接口约定的模型响应，从而帮助我们验证业务代码。

其中 100 和 20 是固定测试数据，不是真实 Token 消耗。

### 10.4 实现 OpenAI Adapter

继续在 `adapters.py` 中添加：

```python
class OpenAIAdapter:

    def __init__(self, model: str):

        from openai import OpenAI

        self.model = model

        self.client = OpenAI(
            timeout=20.0,
            max_retries=0
        )

    def generate(
        self,
        messages: list[Message]
    ) -> ModelResponse:

        import openai

        try:
            response = (
                self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": m.role,
                            "content": m.content
                        }
                        for m in messages
                    ]
                )
            )

        except openai.AuthenticationError as e:
            raise ModelError("AUTHENTICATION") from e

        except openai.RateLimitError as e:
            raise ModelError("RATE_LIMIT") from e

        except openai.APITimeoutError as e:
            raise ModelError("TIMEOUT") from e

        except openai.APIConnectionError as e:
            raise ModelError("CONNECTION") from e

        except openai.BadRequestError as e:
            raise ModelError("INVALID_REQUEST") from e

        except openai.APIError as e:
            raise ModelError("PROVIDER_ERROR") from e

        if not response.choices:
            raise ModelError("INVALID_RESPONSE")

        choice = response.choices[0]

        if (
            choice.finish_reason != "stop"
            or not choice.message.content
        ):
            raise ModelError("INCOMPLETE_RESPONSE")

        usage = response.usage

        return ModelResponse(
            text=choice.message.content,
            provider="openai",
            model=response.model,
            usage=Usage(
                input_tokens=(
                    usage.prompt_tokens
                    if usage else None
                ),
                output_tokens=(
                    usage.completion_tokens
                    if usage else None
                )
            ),
            finish_reason=choice.finish_reason,
            request_id=getattr(
                response, "_request_id", None
            )
        )

    def close(self):
        self.client.close()
```

这个适配器主要做了三件事：

1. 将内部 `Message` 转换为供应商的请求格式。
2. 将供应商异常转换为内部统一异常。
3. 将供应商响应转换为内部 `ModelResponse`。

本次选择 Chat Completions 接口作为基础教学示例，不涉及 Responses API、流式输出或工具调用协议。

官方 SDK 文档中仍提供 Chat Completions 调用方式，并支持上述异常、超时与重试配置。

需要注意，当前实现只接受正常结束的纯文本响应。这是有意限制的接口能力，而不是完整的模型适配器实现。

## 十一、实现不依赖供应商的业务代码

文件：`main.py`

```python
import os

from dataclasses import asdict

from model_client import (
    ModelClient,
    ModelResponse,
    Message
)

from adapters import (
    MockModelClient,
    OpenAIAdapter
)

class TicketAgent:

    def __init__(
        self,
        model_client: ModelClient
    ):
        self.model_client = model_client

    def analyze(
        self,
        ticket: str
    ) -> ModelResponse:

        messages = [
            Message(
                role="system",
                content=(
                    "你是客服工单分析助手。"
                    "只提供分类和处理建议，"
                    "不得执行退款或修改订单。"
                )
            ),
            Message(
                role="user",
                content=ticket
            )
        ]

        return self.model_client.generate(
            messages
        )

def main():

    provider = os.getenv(
        "MODEL_PROVIDER", "mock"
    )

    if provider == "mock":
        client = MockModelClient()

    elif provider == "openai":
        client = OpenAIAdapter(
            model=os.environ["MODEL_NAME"]
        )

    else:
        raise ValueError(
            "Unsupported model provider"
        )

    try:
        agent = TicketAgent(client)

        result = agent.analyze(
            "订单三天没有发货，"
            "客户要求查询物流进度。"
        )

        print(asdict(result))

        print(
            "Total tokens:",
            result.usage.total_tokens
        )

    finally:
        close = getattr(client, "close", None)

        if close:
            close()

if __name__ == "__main__":
    main()
```

请重点观察 `TicketAgent` 这个类。

它没有导入 OpenAI SDK，没有读取 API Key，也没有解析供应商响应格式。

它只依赖 `ModelClient`。

这意味着将来增加其他供应商时，我们可以新增适配器，而不必修改工单分析业务逻辑。

严格来说，当前 `TicketAgent` 只是一个单次模型调用的业务组件，还没有接入此前课程的完整 Agent 控制循环。

## 十二、启动与验证

### 12.1 无密钥模式

```bash
python main.py
```

预期输出：

```text
{
  'text': '物流问题，建议人工跟进。',
  'provider': 'mock',
  'model': 'mock-v1',
  'usage': {
    'input_tokens': 100,
    'output_tokens': 20
  },
  'finish_reason': 'stop',
  'request_id': None
}

Total tokens: 120
```

实际 Python 字典打印格式可能不同，但字段内容应一致。

### 12.2 真实模型模式

此步骤需要有效 API Key，并可能产生费用。

在 Mac 的默认 zsh 环境中：

```bash
read -rs 'OPENAI_API_KEY?API Key: '
echo
export OPENAI_API_KEY

export MODEL_PROVIDER=openai
export MODEL_NAME=your-available-model

python main.py
```

请将 `your-available-model` 替换成你实际拥有访问权限、支持 Chat Completions 的模型名称。

不要将 API Key 硬编码到源码中，也不要提交到 GitHub 仓库。

运行完成后，可以清除当前终端的配置：

```bash
unset OPENAI_API_KEY
unset MODEL_PROVIDER
unset MODEL_NAME
```

## 十三、一次模型调用的完整时序

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 350 355" width="100%">

      <rect x="3" y="5" width="74" height="30" rx="5" fill="#2563eb15" stroke="#648bc8"></rect>
      <text x="40" y="24" font-size="10" text-anchor="middle" fill="currentColor">Agent</text>
      <path d="M40 35 V345" stroke="currentColor" stroke-opacity=".3" stroke-dasharray="4 4"></path>

      <rect x="93" y="5" width="74" height="30" rx="5" fill="#2563eb15" stroke="#648bc8"></rect>
      <text x="130" y="24" font-size="10" text-anchor="middle" fill="currentColor">Adapter</text>
      <path d="M130 35 V345" stroke="currentColor" stroke-opacity=".3" stroke-dasharray="4 4"></path>

      <rect x="183" y="5" width="74" height="30" rx="5" fill="#2563eb15" stroke="#648bc8"></rect>
      <text x="220" y="24" font-size="10" text-anchor="middle" fill="currentColor">SDK</text>
      <path d="M220 35 V345" stroke="currentColor" stroke-opacity=".3" stroke-dasharray="4 4"></path>

      <rect x="273" y="5" width="74" height="30" rx="5" fill="#2563eb15" stroke="#648bc8"></rect>
      <text x="310" y="24" font-size="10" text-anchor="middle" fill="currentColor">Model API</text>
      <path d="M310 35 V345" stroke="currentColor" stroke-opacity=".3" stroke-dasharray="4 4"></path>

      <path d="M40 65 H130" stroke="currentColor" fill="none"></path>
      <path d="M124 61 L130 65 L124 69" stroke="currentColor" fill="none"></path>
      <text x="85" y="58" text-anchor="middle" font-size="10" fill="currentColor">generate()</text>

      <path d="M130 137 H220" stroke="currentColor" fill="none"></path>
      <path d="M214 133 L220 137 L214 141" stroke="currentColor" fill="none"></path>
      <text x="175" y="130" text-anchor="middle" font-size="10" fill="currentColor">供应商请求</text>

      <path d="M220 175 H310" stroke="currentColor" fill="none"></path>
      <path d="M304 171 L310 175 L304 179" stroke="currentColor" fill="none"></path>
      <text x="265" y="168" text-anchor="middle" font-size="10" fill="currentColor">HTTP 请求</text>

      <path d="M310 220 H220" stroke="currentColor" fill="none"></path>
      <path d="M226 216 L220 220 L226 224" stroke="currentColor" fill="none"></path>
      <text x="265" y="213" text-anchor="middle" font-size="10" fill="currentColor">HTTP 响应</text>

      <path d="M220 255 H130" stroke="currentColor" fill="none"></path>
      <path d="M136 251 L130 255 L136 259" stroke="currentColor" fill="none"></path>
      <text x="175" y="248" text-anchor="middle" font-size="10" fill="currentColor">SDK 响应对象</text>

      <path d="M130 335 H40" stroke="currentColor" fill="none"></path>
      <path d="M46 331 L40 335 L46 339" stroke="currentColor" fill="none"></path>
      <text x="85" y="328" text-anchor="middle" font-size="10" fill="currentColor">ModelResponse</text>

    <rect x="88" y="83" width="84" height="35" rx="5" fill="#d9770615" stroke="#d97706"></rect>
    <text x="130" y="104" font-size="11" fill="currentColor" text-anchor="middle">请求转换</text>
    <rect x="88" y="270" width="84" height="44" rx="5" fill="#0d948815" stroke="#0d9488"></rect>
    <text x="130" y="287" font-size="10" fill="currentColor" text-anchor="middle">响应转换</text>
    <text x="130" y="301" font-size="10" fill="currentColor" text-anchor="middle">Usage 提取</text>
  </svg><div class="d-caption">一次成功的非流式模型调用过程。</div></div>
```

如果模型调用失败，适配器就会进入异常转换分支，而不是返回一个伪造的成功响应。

## 十四、编写自动化测试

文件：`test_model.py`

```python
import unittest

from adapters import MockModelClient

from main import TicketAgent

from model_client import (
    Usage,
    ModelError
)

class FailingModelClient:

    def generate(self, messages):
        raise ModelError("TIMEOUT")

class RecordingModelClient:

    def __init__(self):
        self.messages = []

    def generate(self, messages):

        self.messages = messages

        return MockModelClient().generate(
            messages
        )

class ModelTests(unittest.TestCase):

    def test_mock_model(self):

        agent = TicketAgent(
            MockModelClient()
        )

        result = agent.analyze("测试工单")

        self.assertEqual(
            result.provider, "mock"
        )

        self.assertEqual(
            result.usage.total_tokens, 120
        )

    def test_unknown_usage(self):

        usage = Usage(None, 20)

        self.assertIsNone(
            usage.total_tokens
        )

    def test_error_propagation(self):

        agent = TicketAgent(
            FailingModelClient()
        )

        with self.assertRaises(ModelError) as ctx:
            agent.analyze("测试工单")

        self.assertEqual(
            ctx.exception.code, "TIMEOUT"
        )

    def test_message_construction(self):

        client = RecordingModelClient()

        agent = TicketAgent(client)

        agent.analyze("物流异常")

        self.assertEqual(
            client.messages[0].role,
            "system"
        )

        self.assertEqual(
            client.messages[1].content,
            "物流异常"
        )

if __name__ == "__main__":
    unittest.main()
```

运行：

```bash
python -m unittest -v
```

预期结果：

```text
test_error_propagation ... ok
test_message_construction ... ok
test_mock_model ... ok
test_unknown_usage ... ok

Ran 4 tests

OK
```

以上是预期验收结果。本次没有实际执行完整课程源码，因此不能将这些测试标记为已经通过。

### 为什么这里不需要真实模型？

因为这些测试验证的是业务代码能否正确构造请求、处理响应、统计用量和传播异常。

它们不验证模型是否真的能够准确识别工单分类。

后者属于模型效果评测，需要使用真实模型和专门的评测数据集。我们会在第十周深入学习。

## 十五、模型适配器与企业级网关的差距

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box" style="background:#2563eb12;border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><p class="d-p"><strong>业务 Agent</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">外部组件</div></div><span style="font-size:.86em;">任务规划、工具调用、业务逻辑</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div><div class="d-box" style="background:#2563eb12;border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><p class="d-p"><strong>Model Client</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">本课基础实现</div></div><span style="font-size:.86em;">统一请求、响应、异常</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div><div class="d-box" style="background:#0d948812;border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><p class="d-p"><strong>模型治理层</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">尚未实现</div></div><span style="font-size:.86em;">路由、权限、额度、限流、重试预算</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div><div class="d-box" style="background:#7c3aed12;border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><p class="d-p"><strong>供应商 Adapter</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">本课基础实现</div></div><span style="font-size:.86em;">协议转换、能力适配、Usage 提取</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon" style="color:var(--d-t2);">↕️</span></div><div class="d-box" style="background:#64748b12;border-radius:6px;padding:calc(var(--d-unit) * 3);"><div class="d-row" style=""><p class="d-p"><strong>模型供应商</strong></p><div style="flex:1;min-width:4px"></div><div class="d-caption">外部组件</div></div><span style="font-size:.86em;">云端模型、自部署模型</span></div></div>
```

| 能力 | 本课实现情况 |
|---|---|
| 统一 Model Client 接口 | 已提供源码 |
| Mock Adapter | 已提供源码 |
| OpenAI Adapter | 已提供源码，未实测 |
| Token Usage 归一化 | 基础实现 |
| 统一异常类型 | 基础实现 |
| 多模型自动路由 | 未实现 |
| 自动故障转移 | 未实现 |
| 流式响应 | 未实现 |
| Tool Calling 适配 | 未实现 |
| 模型能力注册 | 未实现 |
| 月度额度控制 | 未实现 |
| 租户隔离 | 未实现 |
| 持久化调用账本 | 未实现 |

尤其对于按 Token 计量的企业大模型网关，不能仅依靠模型适配器返回的 `total_tokens` 就完成可靠计费。

还需要考虑调用唯一标识、重复结算、并发额度预占、失败请求用量以及供应商账单对账等问题。

## 十六、每日作业与验收标准

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第23课作业验收清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/8</div></div><div class="d-box d-bar" style="background:#88888825;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：实现统一 Model Client 接口**
      <div class="d-caption">业务层不直接依赖供应商 SDK。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行 Mock 模式**
      <div class="d-caption">不配置 API Key 也能返回模拟结果。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证 Token Usage**
      <div class="d-caption">已知用量正确求和，未知用量返回 None。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：执行单元测试**
      <div class="d-caption">4项测试全部通过，并保存实际运行记录。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：新增第二个 Mock Adapter**
      <div class="d-caption">返回不同文本与模型名称，不修改 TicketAgent 类即可切换。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：接入真实模型**
      <div class="d-caption">记录实际 SDK 版本、模型名称、请求ID和Usage，不记录密钥。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：接入第22课 FastAPI**
      <div class="d-caption">新增工单分析接口，通过依赖注入使用 Model Client。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c8" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：设计模型调用账本**
      <div class="d-caption">使用 SQLite 保存调用ID、任务ID、供应商、模型、Token和执行状态。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="第23课作业记录
- [ ] 实现统一 Model Client 接口：业务层不直接依赖供应商 SDK。
- [ ] 运行 Mock 模式：不配置 API Key 也能返回模拟结果。
- [ ] 验证 Token Usage：已知用量正确求和，未知用量返回 None。
- [ ] 执行单元测试：4项测试全部通过，并保存实际运行记录。
- [ ] 新增第二个 Mock Adapter：返回不同文本与模型名称，不修改 TicketAgent 类即可切换。
- [ ] 接入真实模型：记录实际 SDK 版本、模型名称、请求ID和Usage，不记录密钥。
- [ ] 接入第22课 FastAPI：新增工单分析接口，通过依赖注入使用 Model Client。
- [ ] 设计模型调用账本：使用 SQLite 保存调用ID、任务ID、供应商、模型、Token和执行状态。"><span class="d-icon" style="font-size:0.9em;">⧉</span> 复制验收记录</button></div>
```

今天最重要的作业不是成功调用某一个真实模型，而是验证更换模型客户端时，业务代码是否可以保持不变。

## 十七、课后自测

提交自测

## 十八、本课知识总结

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#2563eb15;border-radius:8px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">LLM SDK 封装</div><div class="d-caption">让 Agent 不依赖具体模型供应商</div></div><svg viewBox="0 0 320 30" width="100%">
    <path d="M160 0 V12 H53 V30 M160 12 V30 M160 12 H267 V30" stroke="currentColor" opacity=".5" fill="none"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **设计原则**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">适配器模式</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">依赖倒置</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">依赖注入</span></div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **接口契约**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">ModelClient</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">ModelResponse</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Token Usage</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">ModelError</span></div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **工程治理**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">超时控制</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">重试预算</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">Mock 测试</span></div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 2);"><span style="font-size:.86em;">模型配置</span></div>

        </div>
      </div></div></div>
```

今天最值得记住的一句话：

**模型是可替换的基础能力，Agent 才是承载业务逻辑的系统。不要将两者绑定在一起。**

## 十九、参考资料

资料检索日期：2026年12月13日。

```widget
<div class="d-box" style=""><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="https://github.com/openai/openai-python" target="_blank" rel="noopener">OpenAI Python SDK 官方文档</a></strong></p><div class="d-caption">SDK 调用方式、客户端配置、超时、重试和异常处理。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="https://github.com/openai/openai-python/blob/main/src/openai/_exceptions.py" target="_blank" rel="noopener">OpenAI SDK 异常类型源码</a></strong></p><div class="d-caption">异常继承关系与错误分类。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="https://docs.python.org/3/library/typing.html" target="_blank" rel="noopener">Python typing</a></strong></p><div class="d-caption">Protocol 与结构化类型系统，延伸阅读。</div></div></div><hr class="d-divider"/><div class="d-row" style="align-items:start;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong><a href="https://docs.python.org/3/library/dataclasses.html" target="_blank" rel="noopener">Python dataclasses</a></strong></p><div class="d-caption">数据类定义，延伸阅读。</div></div></div></div>
```

本次核对了 OpenAI 官方 SDK 文档及异常类型源码，但未完成具体 SDK 发布版本的安装验证。因此真实模型部分仍需要按实际安装版本进行兼容性测试。

## 参考答案

| 题号 | 答案 | 核心知识点 |
|---|---|---|
| 1 | B | 适配器模式 |
| 2 | A | 依赖倒置 |
| 3 | C | Token 用量真实性 |
| 4 | D | 多层重试放大 |
| 5 | C | Mock 测试边界 |
