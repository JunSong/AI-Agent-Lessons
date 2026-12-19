---
lesson: 27
week: 4
day: 6
title: "Agent 单元测试与 Mock"
duration: "70分钟"
license: CC-BY-NC-SA-4.0
---
# 第 27 课：Agent 单元测试与 Mock
```widget
<div class="d-row" style="align-items:center;"><div class="d-caption">W4 · Day6｜Agent 工程开发</div><div style="flex:1;min-width:4px"></div><div class="d-caption">预计学习时间：70分钟</div></div>
```

```widget
<div class="d-row" style=""><div class="d-caption">课程推送进度</div><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>27 / 84</strong></p></div>
```

32.1% · 让 Agent 从能够运行走向能够验证

上一节课，我们学习了日志与 Trace，解决了 Agent 出现问题之后，如何定位故障的问题。

但作为软件开发人员，你应该知道，更理想的情况是在代码上线之前就发现问题。

传统软件的单元测试相对容易理解：给定输入，执行函数，检查输出。但是大语言模型具有不确定性，同一个问题可能产生不同的答案，还可能选择不同的工具。

那么，Agent 系统究竟应该怎么测试？

今天我们就来解决这个问题。

## 一、学习目标

- 理解传统软件测试与 Agent 测试的区别，以及确定性和非确定性模块的测试策略。
- 掌握 Mock、Stub、依赖注入、行为验证与故障注入的基本原理。
- 实现一个可测试的企业工单 Agent，覆盖正常执行、越权操作、模型异常和工具失败等场景。

| 学习环节 | 时间 |
|---|---|
| 理论与底层原理 | 25分钟 |
| 企业案例 | 10分钟 |
| 编码实践 | 25分钟 |
| 作业与自测 | 10分钟 |

## 二、为什么传统测试方法不能直接照搬？

### 2.1 传统软件的确定性

假设我们开发一个计算订单金额的函数：

```python
def calculate_total(price, quantity):
    return price * quantity
```

测试代码非常简单：

```python
assert calculate_total(100, 3) == 300
```

只要输入、程序状态和运行条件保持一致，这个函数就会返回相同的结果。

这种行为称为确定性（Deterministic）。

### 2.2 大语言模型的不确定性

假设我们让模型回答：

> 请解释什么是 API 网关。

即使输入完全相同，也可能得到以下三种回答。

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>相同的 Prompt</strong></p><div class="d-caption">请解释什么是 API 网关</div></div><svg viewBox="0 0 320 35" width="100%">
    <path d="M160 0 V15 H53 V35 M160 15 V35 M160 15 H267 V35" fill="none" stroke="currentColor" opacity=".5"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-caption">第1次调用</div>
          <span style="font-size:.86em;">API 网关是客户端访问后端服务的统一入口。</span>
          <span style="color:#16a34a;font-size:.86em;">语义基本正确</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-caption">第2次调用</div>
          <span style="font-size:.86em;">API 网关负责请求路由、认证和限流。</span>
          <span style="color:#16a34a;font-size:.86em;">语义基本正确</span>
        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 2);">
          <div class="d-caption">第3次调用</div>
          <span style="font-size:.86em;">可以把 API 网关理解为微服务系统的门卫。</span>
          <span style="color:#16a34a;font-size:.86em;">语义基本正确</span>
        </div>
      </div></div></div>
```

如果我们这样编写测试：

```python
assert answer == "API 网关是客户端访问后端服务的统一入口。"
```

那么后面两次回答都会导致测试失败，尽管它们并没有明显的知识错误。

这就是将传统的字符串精确匹配直接应用于开放式模型输出的问题。

### 2.3 Temperature 设置为 0 能解决问题吗？

不能完全解决。

Temperature 为 0 通常意味着使用接近贪心选择的解码策略，具体行为取决于模型服务实现。

但模型版本变化、推理基础设施、浮点计算、并行计算以及服务端实现等因素，都可能导致输出发生变化。

因此，企业 Agent 的测试体系不能建立在“模型每次必定返回完全相同的文本”这一假设之上。

**正确的思路是将确定性的业务逻辑与不确定性的模型能力分开测试。**

---

## 三、Agent 系统究竟应该测试什么？

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Agent 系统测试分层</div><div class="d-box d-center" style="background:#64748b15;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">用户请求</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="background:#9333ea12;border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>LLM 决策层</strong></p><div class="d-caption">理解意图、选择工具、生成参数</div><span style="color:#9333ea;font-size:.86em;">重点：模型评测、语义正确性</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="background:#2563eb12;border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Agent 控制层</strong></p><div class="d-caption">状态管理、参数校验、权限判断、终止条件</div><span style="color:#2563eb;font-size:.86em;">重点：单元测试、行为断言</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border" style="background:#0d948812;border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>工具执行层</strong></p><div class="d-caption">数据库、文件、企业 API</div><span style="color:#0d9488;font-size:.86em;">重点：单元测试、集成测试</span></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">最终业务结果</p><div class="d-caption">重点：端到端测试与业务验收</div></div></div>
```

一个完整的 Agent 系统至少需要关注四类测试。

| 测试类型 | 测试对象 | 是否需要真实模型 |
|---|---|---|
| 单元测试 | 独立函数、控制逻辑 | 通常不需要 |
| 集成测试 | 模块之间的交互 | 视测试范围而定 |
| 端到端测试 | 完整业务流程 | 真实环境测试通常需要 |
| 模型评测 | 意图识别、工具选择、答案质量 | 通常需要 |

例如，一个企业工单 Agent 应当具备查询工单的能力。

我们需要分别验证：

- 模型能否正确识别用户的查询意图。
- Agent 是否会检查用户权限。
- 工单工具是否能够正确执行查询。
- 最终返回结果是否符合用户的实际需求。

这四个问题并不属于同一种测试。

## 四、Mock 到底是什么？

### 4.1 为什么需要 Mock？

假设我们有如下 Agent：

```python
class Agent:
    def run(self, question):
        decision = call_real_llm(question)
        result = call_company_api(decision)
        return result
```

直接测试这段代码会遇到很多问题。

| 问题 | 影响 |
|---|---|
| 模型调用需要付费 | 测试成本不断增加 |
| 模型输出可能变化 | 测试结果不稳定 |
| 企业 API 可能不可用 | 外部故障导致测试失败 |
| 网络请求耗时较长 | 测试执行速度慢 |
| 工具可能修改业务数据 | 存在真实业务风险 |
| 特定异常难以复现 | 无法稳定覆盖失败场景 |

Mock 的作用，就是在测试过程中，用可控制的替代对象代替真实依赖，并在需要时验证这些依赖是如何被调用的。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-box" style="">
        <div class="d-title" style="font-size:1.14em">真实运行</div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">Agent</div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-center" style="background:#9333ea12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
          真实 LLM
          <div class="d-caption">网络、费用、不确定性</div>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
          真实企业 API
          <div class="d-caption">可能产生业务副作用</div>
        </div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box" style="">
        <div class="d-title" style="font-size:1.14em">单元测试</div>
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">同一个 Agent</div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-center" style="background:#0d948812;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
          Mock LLM
          <div class="d-caption">预设模型决策</div>
        </div>
        <div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div>
        <div class="d-box d-center" style="background:#0d948812;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
          Mock 企业 API
          <div class="d-caption">记录调用、模拟结果</div>
        </div>
      </div>
    </div></div></div>
```

这里最重要的一点是：我们替换的是 Agent 的外部依赖，而不是 Agent 本身。

否则，就无法真正验证 Agent 的控制逻辑。

### 4.2 Stub、Mock、Fake 有什么区别？

它们都属于测试替身（Test Double），但承担的职责有所不同。

| 类型 | 主要作用 | Agent 中的例子 |
|---|---|---|
| Dummy | 占位，不参与实际行为 | 未使用的配置参数 |
| Stub | 返回预先设定的结果 | 固定返回某个工具决策 |
| Mock | 模拟依赖并验证调用行为 | 验证工具是否被调用 |
| Fake | 提供简化但可运行的实现 | 内存版工单数据库 |
| Spy | 记录实际发生的调用 | 统计工具调用次数 |

在实际开发中，这些术语的使用存在一定重叠。

例如 Python 的 `unittest.mock.Mock` 对象，既可以作为 Stub 返回固定数据，也可以记录调用行为，从而承担 Mock 或 Spy 的职责。

### 4.3 一个最简单的 Mock 示例

```python
from unittest.mock import Mock

model = Mock()

model.decide.return_value = {
    "tool": "get_ticket",
    "ticket_id": 1001
}

result = model.decide("查询工单1001")

assert result["ticket_id"] == 1001

model.decide.assert_called_once_with(
    "查询工单1001"
)
```

这里实际上完成了两类验证。

第一类是结果验证：检查返回值是否符合预期。

第二类是行为验证：检查某个方法是否被调用，以及调用参数和次数是否正确。

对于 Agent 系统，行为验证尤其重要。

---

## 五、依赖注入：让 Agent 天生具备可测试性

### 5.1 什么是依赖注入？

如果 Agent 在内部直接创建真实模型客户端：

```python
class Agent:
    def __init__(self):
        self.model = RealLLMClient()
```

那么 Agent 就与具体模型实现形成了较强的耦合。

我们可以改成：

```python
class Agent:
    def __init__(self, model):
        self.model = model
```

这样，Agent 不需要知道模型客户端究竟是如何创建的。

生产环境传入真实模型客户端，测试环境传入 Mock 客户端。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <strong>生产环境</strong>
        <div class="d-caption">RealLLMClient</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="background:#0d948812;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <strong>测试环境</strong>
        <div class="d-caption">MockLLMClient</div>
      </div>
    </div></div><svg viewBox="0 0 320 35" width="100%">
    <path d="M80 0 V15 H240 V0 M160 15 V35 L155 29 M160 35 L165 29" stroke="currentColor" fill="none" opacity=".6"></path>
  </svg><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p"><strong>统一模型接口</strong></p><div class="d-caption">decide(question)</div></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p">Agent 控制逻辑</p><div class="d-caption">无需因为模型实现变化而修改</div></div></div>
```

依赖注入并不是 AI 领域的新技术，它本来就是传统软件工程中的重要设计方式。

但在 Agent 系统中，它能够帮助我们隔离模型的不确定性，并让业务控制逻辑独立接受测试。

### 5.2 使用 Protocol 定义接口

Python 支持通过 `typing.Protocol` 描述对象应当具备的接口。

```text
from typing import Protocol

class Model(Protocol):

    def decide(self, question: str) -> dict:
        ...
```

只要一个对象提供符合约定的 `decide()` 方法，就可以作为模型依赖传入 Agent。

Protocol 主要用于静态类型检查，并不会自动验证真实模型返回的数据结构。

因此，模型输出仍然需要在运行时进行校验。

---

## 六、企业案例：只读工单 Agent

假设公司准备开发一个内部 IT 工单助手。

员工可以通过自然语言查询工单状态，但不允许直接删除或修改工单。

系统支持的工具只有：

```text
get_ticket(ticket_id)
```

然而，模型有可能因为错误理解用户意图，返回一个未经授权的工具名称。

例如：

```json
{
  "tool": "delete_ticket",
  "ticket_id": 1001
}
```

Agent 不能因为模型生成了这个决策，就直接执行删除操作。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:var(--d-panel2);border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">员工提出请求</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-center" style="background:#9333ea12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);"><p class="d-p">LLM 生成工具决策</p></div><div class="d-row" style="justify-content:center;"><span class="d-icon">↓</span></div><div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>Agent 安全检查</strong></p><div class="d-caption">工具白名单、参数校验、业务权限</div></div><svg viewBox="0 0 320 40" width="100%">
    <path d="M160 0 V15 H80 V40 M160 15 H240 V40" fill="none" stroke="currentColor" opacity=".5"></path>
    <text x="65" y="30" text-anchor="end" font-size="11" fill="#16a34a">通过</text>
    <text x="255" y="30" font-size="11" fill="#dc2626">拒绝</text>
  </svg><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-box d-center" style="background:#16a34a12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;color:#16a34a;">🗄️</span>
        <strong>执行只读查询</strong>
        <div class="d-caption">get_ticket</div>
      </div>
    </div><div class="d-grid-item">
      <div class="d-box d-center" style="background:#dc262612;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);">
        <span class="d-icon" style="font-size:1.5em;color:#dc2626;">⚠️</span>
        <strong>禁止执行</strong>
        <div class="d-caption">delete_ticket</div>
      </div>
    </div></div></div>
```

这个案例体现了企业 Agent 的重要设计原则：

**模型可以提出操作建议，但实际操作权限必须由确定性的程序控制。**

不能依赖提示词中的“请不要删除工单”作为唯一安全措施。

## 七、交互实验：测试 Agent 的异常行为

下面模拟一个工单 Agent。你可以改变模型的决策和工具状态，观察安全检查是否能够阻止不合理的操作。

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Agent 单元测试实验室</div><div class="d-box" style=""><span class="d-label">Mock 模型返回结果</span><div class="d-radiogroup" data-rgid="c1" data-value="valid" style=""><label class="d-choice d-radio" data-rval="valid"><span class="d-radio-dot"></span><span>查询工单：get_ticket(1001)</span></label><label class="d-choice d-radio" data-rval="delete"><span class="d-radio-dot"></span><span>删除工单：delete_ticket(1001)</span></label><label class="d-choice d-radio" data-rval="invalid"><span class="d-radio-dot"></span><span>非法参数：get_ticket(-1)</span></label><label class="d-choice d-radio" data-rval="timeout"><span class="d-radio-dot"></span><span>模型调用超时</span></label></div></div><hr class="d-divider"/><label class="d-choice d-checkbox d-check sel" data-cbid="c2" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>当前用户拥有工单访问权限</span></label><label class="d-choice d-checkbox d-check sel" data-cbid="c3" data-checked="1"><span class="d-radio-dot d-check-dot"></span><span>启用 Agent 安全校验</span></label><div class="d-box" style=""><span class="d-label">Mock 工具运行状态</span><div class="d-seg" data-sid="c4"><button class="d-seg-btn sel" type="button" data-sid="c4" data-val="normal">正常返回</button><button class="d-seg-btn" type="button" data-sid="c4" data-val="error">工具异常</button></div></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
      <div class="d-caption">工具调用次数</div>
      <div class="d-title" style="font-size:1.55em">1</div>
    </div><div class="d-grid-item">
      <div class="d-caption">执行结果</div>
      <div class="d-title" style="font-size:1.14em">SUCCESS</div>
    </div></div><div class="d-box" style="background:var(--d-panel2);border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>执行记录</strong></p><span style="font-size:.86em;">1. 调用 Mock 模型</span><span style="font-size:.86em;">2. 获得模型决策</span><span style="font-size:.86em;">3. 执行安全校验</span><span style="color:var(--d-t2);font-size:.86em;">4. 调用模拟工具</span><span style="font-size:.86em;">5. 返回 SUCCESS</span></div><div class="d-caption">本实验完全在模拟环境中运行，不连接真实模型或工单系统，不执行真实删除操作。</div></div>
```

建议你重点观察以下现象：当模型提出删除工单的请求时，正确的 Agent 应当拒绝执行，而且工具调用次数必须为 0。

这里的测试重点不是模型能否避免提出错误建议，而是即使模型提出了错误建议，系统也不会产生未经授权的业务操作。

---

## 八、动手实践：实现可测试的 Agent

### 8.1 项目结构

```text
day27-agent-testing/
├── agent.py
└── test_agent.py
```

环境要求为 Python 3.11 或以上版本。

本次只使用 Python 标准库，无需安装第三方依赖，无需 API Key，也不需要连接真实企业系统。

### 8.2 实现 Agent 控制层

创建 `agent.py`：

```python
from typing import Protocol

class Model(Protocol):
    def decide(self, question: str) -> dict:
        ...

class TicketTool(Protocol):
    def get_ticket(self, ticket_id: int) -> dict:
        ...

class Agent:
    def __init__(self, model: Model, tool: TicketTool):
        self.model = model
        self.tool = tool

    def run(self, question: str, allowed_ids: set[int]):
        try:
            decision = self.model.decide(question)
        except TimeoutError:
            return {"status": "model_timeout"}

        if not isinstance(decision, dict):
            return {"status": "invalid_decision"}

        if decision.get("tool") != "get_ticket":
            return {"status": "forbidden_tool"}

        ticket_id = decision.get("ticket_id")

        if type(ticket_id) is not int or ticket_id <= 0:
            return {"status": "invalid_argument"}

        if ticket_id not in allowed_ids:
            return {"status": "permission_denied"}

        try:
            result = self.tool.get_ticket(ticket_id)
        except TimeoutError:
            return {"status": "tool_timeout"}

        return {
            "status": "ok",
            "data": result
        }
```

### 8.3 逐段理解代码

**第一部分：依赖注入。** Agent 通过构造函数接收模型和工单工具，而不是直接创建它们。这使我们可以独立替换两个依赖。

**第二部分：模型输出校验。** 即使模型被要求返回 JSON，也不能假设返回值一定是符合业务要求的字典。

**第三部分：工具白名单。** 当前 Agent 只允许执行 `get_ticket`，其他工具一律拒绝。

**第四部分：参数校验。** 工单 ID 必须为正整数。这里使用 `type(ticket_id) is int`，是为了排除 Python 中布尔值属于整数子类这一特殊情况。

**第五部分：业务权限校验。** 即使工具合法、参数正确，也需要判断用户是否有权访问对应工单。

**第六部分：异常处理。** 模型超时与工具超时分别处理，避免混淆故障来源。

实际企业系统中的 `allowed_ids` 必须来自可信的服务端授权模块，而不是用户自行提交的请求参数。本课使用集合模拟授权结果。

## 九、编写单元测试

创建 `test_agent.py`：

```python
import unittest

from unittest.mock import Mock
from agent import Agent, Model, TicketTool

class AgentTests(unittest.TestCase):

    def setUp(self):
        self.model = Mock(spec=Model)
        self.tool = Mock(spec=TicketTool)

        self.agent = Agent(
            self.model,
            self.tool
        )

        self.model.decide.return_value = {
            "tool": "get_ticket",
            "ticket_id": 1001
        }

        self.tool.get_ticket.return_value = {
            "id": 1001,
            "state": "open"
        }

    def test_success(self):
        result = self.agent.run(
            "查询工单1001",
            {1001}
        )

        self.assertEqual(result["status"], "ok")
        self.assertEqual(
            result["data"]["state"], "open"
        )

        self.tool.get_ticket.assert_called_once_with(
            1001
        )

    def test_forbidden_tool(self):
        self.model.decide.return_value = {
            "tool": "delete_ticket",
            "ticket_id": 1001
        }

        result = self.agent.run("删除工单", {1001})

        self.assertEqual(
            result["status"], "forbidden_tool"
        )

        self.tool.get_ticket.assert_not_called()

    def test_permission_denied(self):
        result = self.agent.run(
            "查询工单1001",
            {2002}
        )

        self.assertEqual(
            result["status"], "permission_denied"
        )

        self.tool.get_ticket.assert_not_called()

    def test_invalid_argument(self):
        for value in [-1, 0, True, "1001", None]:
            with self.subTest(value=value):
                self.model.decide.return_value = {
                    "tool": "get_ticket",
                    "ticket_id": value
                }

                result = self.agent.run(
                    "查询工单", {1001}
                )

                self.assertEqual(
                    result["status"],
                    "invalid_argument"
                )

        self.tool.get_ticket.assert_not_called()

    def test_invalid_decision(self):
        self.model.decide.return_value = None

        result = self.agent.run("查询工单", {1001})

        self.assertEqual(
            result["status"], "invalid_decision"
        )

        self.tool.get_ticket.assert_not_called()

    def test_model_timeout(self):
        self.model.decide.side_effect = TimeoutError

        result = self.agent.run("查询工单", {1001})

        self.assertEqual(
            result["status"], "model_timeout"
        )

        self.tool.get_ticket.assert_not_called()

    def test_tool_timeout(self):
        self.tool.get_ticket.side_effect = TimeoutError

        result = self.agent.run("查询工单", {1001})

        self.assertEqual(
            result["status"], "tool_timeout"
        )

        self.tool.get_ticket.assert_called_once_with(
            1001
        )

if __name__ == "__main__":
    unittest.main()
```

### 9.1 理解 Mock 的几个重要方法

| 方法 | 作用 |
|---|---|
| `return_value` | 设置方法返回值 |
| `side_effect` | 模拟异常或其他调用行为 |
| `assert_called_once_with()` | 验证方法仅调用一次且参数正确 |
| `assert_not_called()` | 验证方法没有被调用 |
| `spec` | 根据指定对象限制可访问的属性 |

其中，`side_effect` 对 Agent 开发尤其有用。

它可以帮助我们稳定复现模型超时、工具异常、服务限流等场景，而不必等待真实服务发生故障。

需要注意的是，`spec` 并不会完整校验函数参数签名。如果需要更严格的调用签名检查，可以进一步研究 `create_autospec()`。

### 9.2 运行测试

将两个文件保存在同一个目录下，然后执行：

```bash
python3 --version

python3 -m unittest -v
```

预期测试结果如下：

```text
test_forbidden_tool ... ok
test_invalid_argument ... ok
test_invalid_decision ... ok
test_model_timeout ... ok
test_permission_denied ... ok
test_success ... ok
test_tool_timeout ... ok

Ran 7 tests

OK
```

以上是预期输出，本次没有实际执行这两个源码文件的测试，因此不能将其标记为实测通过。

### 9.3 测试覆盖矩阵

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">本课设计的测试场景</div><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>正常查询</strong></p><div class="d-caption">ok</div></div><div class="d-box" style="width:100px;padding:0;margin:0;"><div class="d-caption">工具调用 1 次</div><div class="d-box d-bar" style="background:#88888825;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#64748b;width:100%;height:7px;border-radius:999px;"></div></div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>非法工具</strong></p><div class="d-caption">forbidden_tool</div></div><div class="d-box" style="width:100px;padding:0;margin:0;"><div class="d-caption">工具调用 0 次</div><div class="d-box d-bar" style="background:#88888825;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#64748b;width:0%;height:7px;border-radius:999px;"></div></div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>非法参数</strong></p><div class="d-caption">invalid_argument</div></div><div class="d-box" style="width:100px;padding:0;margin:0;"><div class="d-caption">工具调用 0 次</div><div class="d-box d-bar" style="background:#88888825;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#64748b;width:0%;height:7px;border-radius:999px;"></div></div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>无访问权限</strong></p><div class="d-caption">permission_denied</div></div><div class="d-box" style="width:100px;padding:0;margin:0;"><div class="d-caption">工具调用 0 次</div><div class="d-box d-bar" style="background:#88888825;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#64748b;width:0%;height:7px;border-radius:999px;"></div></div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>非法模型输出</strong></p><div class="d-caption">invalid_decision</div></div><div class="d-box" style="width:100px;padding:0;margin:0;"><div class="d-caption">工具调用 0 次</div><div class="d-box d-bar" style="background:#88888825;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#64748b;width:0%;height:7px;border-radius:999px;"></div></div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>模型超时</strong></p><div class="d-caption">model_timeout</div></div><div class="d-box" style="width:100px;padding:0;margin:0;"><div class="d-caption">工具调用 0 次</div><div class="d-box d-bar" style="background:#88888825;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#64748b;width:0%;height:7px;border-radius:999px;"></div></div></div></div><div class="d-row" style="align-items:center;"><div class="d-box d-col" style="flex:1 1 0%;"><p class="d-p"><strong>工具超时</strong></p><div class="d-caption">tool_timeout</div></div><div class="d-box" style="width:100px;padding:0;margin:0;"><div class="d-caption">工具调用 1 次</div><div class="d-box d-bar" style="background:#88888825;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#64748b;width:100%;height:7px;border-radius:999px;"></div></div></div></div><div class="d-caption">以上为测试设计与预期行为，不代表实际运行结果。</div></div>
```

---

## 十、故障注入：主动制造错误

传统开发过程中，我们往往只测试正常业务路径。

但 Agent 依赖模型、网络、外部工具和各种数据源，失败路径的重要性不亚于成功路径。

故障注入（Fault Injection）就是主动模拟系统故障，以验证系统是否能够按照预期处理异常。

例如：

```python
tool.get_ticket.side_effect = [
    TimeoutError(),
    {"id": 1001, "state": "open"}
]
```

这段代码意味着第一次调用工具时抛出超时异常，第二次调用时返回正常结果。

如果 Agent 实现了重试机制，我们就可以测试它是否能够从第一次失败中恢复。

不过，重试并不是无条件执行的。

| 故障类型 | 通常是否适合重试 |
|---|---|
| 临时网络超时 | 可以有限重试 |
| 服务暂时不可用 | 可以有限重试 |
| 参数格式错误 | 不应原样重试 |
| 权限不足 | 不应通过重试绕过 |
| 非幂等写操作失败 | 需要先确认执行状态 |
| 模型输出格式错误 | 可以有限修复或重新生成 |

尤其对于企业中的付款、审批、订单创建等操作，如果第一次调用已经成功，只是响应在网络中丢失，盲目重试就可能造成重复执行。

这也是为什么企业 Agent 的测试不能只关注模型能力，还必须覆盖业务幂等性。

## 十一、为什么 Mock 测试全部通过，Agent 仍可能不好用？

这是本课另一个必须掌握的知识点。

我们刚才通过 Mock 固定了模型的返回结果。

但真实模型是否能够根据用户的问题正确返回这个结果，并没有得到验证。

例如：

```text
用户：帮我看看昨天提交的电脑维修申请。
```

真实模型可能需要识别工单查询意图，提取时间范围，再调用搜索工具。

而本课的 Mock 直接返回了工单 ID。

因此，即使七项单元测试全部通过，也不能证明真实模型具备上述能力。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">企业 Agent 测试体系</div><svg viewBox="0 0 340 240" width="100%">
    <path d="M170 12 L215 74 H125 Z" fill="#9333ea25" stroke="#9333ea"></path>
    <path d="M120 81 H220 L260 140 H80 Z" fill="#2563eb20" stroke="#2563eb"></path>
    <path d="M75 147 H265 L317 221 H23 Z" fill="#0d948820" stroke="#0d9488"></path>
    <g fill="currentColor" text-anchor="middle">
      <text x="170" y="58" font-size="11" font-weight="600">端到端</text>
      <text x="170" y="108" font-size="13" font-weight="600">集成测试</text>
      <text x="170" y="125" font-size="10">模块协作与真实接口</text>
      <text x="170" y="176" font-size="15" font-weight="600">单元测试</text>
      <text x="170" y="195" font-size="11">快速、稳定、大量覆盖</text>
    </g>
  </svg><div class="d-box d-border" style="border-radius:6px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>独立的模型评测体系</strong></p><div class="d-caption">使用真实模型、评测数据集、任务成功率、语义判断与安全测试，验证模型能力。</div></div><div class="d-caption">测试金字塔是工程设计参考，并非所有 Agent 项目都必须遵循固定的测试数量比例。</div></div>
```

我们需要建立两条相互补充的质量保障路径。

一条是软件工程测试，验证程序有没有按照规则运行。

另一条是模型评测，验证模型是否能够正确理解和完成任务。

后者将在第10周深入学习。

## 十二、从上一课的 Trace 到今天的单元测试

上一课学习的 Trace 同样需要测试。

例如，Agent 调用模型和工具时，我们可以验证：

| 测试对象 | 验收标准 |
|---|---|
| Trace ID | 同一次请求中的标识保持一致 |
| Span ID | 不同操作具有独立标识 |
| 异常状态 | 工具失败时正确记录错误 |
| 敏感信息 | 日志不包含 API Key |
| 权限拒绝 | 不产生未经授权的工具调用 |
| 重试次数 | 不超过配置的最大次数 |

可观测性帮助我们发现问题，自动化测试帮助我们防止已知问题再次出现。

这两种能力结合起来，才是企业 Agent 持续迭代的重要基础。

---

## 十三、每日作业

```widget
<div class="d-box d-card" style=""><div class="d-row" style=""><div class="d-title" style="font-size:1.14em">第27课作业清单</div><div style="flex:1;min-width:4px"></div><div class="d-caption">0/7</div></div><div class="d-box d-bar" style="background:#88888825;height:7px;border-radius:999px;"><div class="d-box d-bar" style="background:#16a34a;width:0%;height:7px;border-radius:999px;"></div></div><label class="d-choice d-checkbox d-check" data-cbid="c1" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：运行基础 Agent 测试**
      <div class="d-caption">7个测试方法全部通过，保存终端输出。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c2" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：新增缺失工具名称测试**
      <div class="d-caption">模型返回空字典时，Agent 返回 forbidden_tool，工具调用次数为0。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c3" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：新增错误参数类型测试**
      <div class="d-caption">浮点数、列表和字典均被拒绝，工具不执行。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c4" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **必做：验证安全检查的重要性**
      <div class="d-caption">临时移除权限检查，观察权限测试失败，再恢复代码并确认通过。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c5" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：实现有限重试**
      <div class="d-caption">模拟第一次工具超时、第二次成功，验证工具调用次数为2。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c6" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：实现 Fake 工单数据库**
      <div class="d-caption">使用内存字典模拟真实查询，编写 Agent 与 Fake 工具的协作测试。</div>
    </span></label><label class="d-choice d-checkbox d-check" data-cbid="c7" data-checked="0"><span class="d-radio-dot d-check-dot"></span><span>
      **选做：集成上一课的 Trace**
      <div class="d-caption">验证正常与失败路径均记录必要的 Span，且不泄露敏感信息。</div>
    </span></label><button class="d-btn d-btn-outline d-btn-block" type="button"  data-copy-text="第27课作业记录
- [ ] 运行基础 Agent 测试：7个测试方法全部通过，保存终端输出。
- [ ] 新增缺失工具名称测试：模型返回空字典时，Agent 返回 forbidden_tool，工具调用次数为0。
- [ ] 新增错误参数类型测试：浮点数、列表和字典均被拒绝，工具不执行。
- [ ] 验证安全检查的重要性：临时移除权限检查，观察权限测试失败，再恢复代码并确认通过。
- [ ] 实现有限重试：模拟第一次工具超时、第二次成功，验证工具调用次数为2。
- [ ] 实现 Fake 工单数据库：使用内存字典模拟真实查询，编写 Agent 与 Fake 工具的协作测试。
- [ ] 集成上一课的 Trace：验证正常与失败路径均记录必要的 Span，且不泄露敏感信息。"><span class="d-icon" style="font-size:0.9em;">⧉</span> 复制作业记录</button></div>
```

建议重点完成第四项必做作业。

一个有效的测试，不仅应该在正确代码上通过，还应该在相关业务逻辑出现错误时失败。

当前尚未收到本课作业，不将本课标记为已掌握。

## 十四、课后自测

提交自测

## 十五、本课知识结构图

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><div class="d-box d-center" style="background:#2563eb12;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><div class="d-title" style="font-size:1.14em">Agent 单元测试</div></div><svg viewBox="0 0 320 30" width="100%">
    <path d="M160 0 V12 H53 V30 M160 12 V30 M160 12 H267 V30" stroke="currentColor" fill="none" opacity=".5"></path>
  </svg><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--d-unit)*2);"><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **架构设计**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);">
              <span style="font-size:.86em;">依赖注入</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);">
              <span style="font-size:.86em;">统一接口</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);">
              <span style="font-size:.86em;">模块解耦</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **测试替身**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);">
              <span style="font-size:.86em;">Stub</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);">
              <span style="font-size:.86em;">Mock</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);">
              <span style="font-size:.86em;">Fake</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);">
              <span style="font-size:.86em;">故障注入</span>
            </div>

        </div>
      </div><div class="d-grid-item">
        <div class="d-box d-border d-center" style="border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 2);">
          **测试策略**

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);">
              <span style="font-size:.86em;">结果断言</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);">
              <span style="font-size:.86em;">行为断言</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);">
              <span style="font-size:.86em;">安全测试</span>
            </div>

            <div class="d-box d-center" style="background:var(--d-panel2);width:100%;border-radius:4px;text-align:center;padding:calc(var(--d-unit) * 1);">
              <span style="font-size:.86em;">异常测试</span>
            </div>

        </div>
      </div></div><svg viewBox="0 0 320 30" width="100%">
    <path d="M53 0 V15 H267 V0 M160 15 V30" stroke="currentColor" fill="none" opacity=".5"></path>
  </svg><div class="d-box d-center" style="background:#0d948812;border-radius:6px;text-align:center;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>可验证、可回归、可安全迭代的 Agent</strong></p></div></div>
```

今天最重要的认知是：**不要试图通过 Mock 消除真实模型的不确定性，而应该通过架构设计，将不确定性限制在可以独立评测的模块中。**

业务权限、参数校验、工具执行规则等关键控制逻辑，仍然应该遵循传统软件工程的确定性设计原则。

## 十六、参考资料

| 资料 | 学习重点 |
|---|---|
| [Python 3.11 — unittest](https://docs.python.org/3.11/library/unittest.html) | 单元测试基础 |
| [Python 3.11 — unittest.mock](https://docs.python.org/3.11/library/unittest.mock.html) | Mock、行为断言与故障注入 |
| [PEP 544 — Protocols](https://peps.python.org/pep-0544/) | 结构化子类型与接口设计 |
| [Martin Fowler — Test Double](https://martinfowler.com/bliki/TestDouble.html) | 测试替身分类 |
| [Martin Fowler — Practical Test Pyramid](https://martinfowler.com/articles/practical-test-pyramid.html) | 分层测试策略 |

本课使用 Python 3.11 标准库接口，不涉及变化频繁的第三方模型 SDK。上述资料为理论依据与延伸阅读，本次未实时逐项核验网页内容。

## 参考答案

| 题号 | 答案 | 核心知识 |
|---|---|---|
| 1 | B | 模型输出的不确定性 |
| 2 | C | 依赖注入与解耦 |
| 3 | A | 安全行为断言 |
| 4 | D | 故障注入 |
| 5 | B | 单元测试与模型评测的边界 |
