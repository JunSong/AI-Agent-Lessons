---
lesson: 71
week: 11
day: 1
title: "企业 Agent 系统的架构分层设计"
license: CC-BY-NC-SA-4.0
---
# 第 71 课：企业 Agent 系统的架构分层设计
上一课，我们完成了自动化评测流水线的设计。今天正式进入第11周：企业 Agent 系统的生产级工程建设。

前面学习的 RAG、Tool Calling、Memory、MCP、模型网关、权限控制、评测系统等知识，实际上都是企业 Agent 系统中的组成部分。

现在，我们需要站在系统架构师的角度，思考如何将这些模块组合成一个可维护、可扩展、可测试的完整系统。

**本课核心问题：为什么一个能够正常运行的 Agent Demo，不一定是一个合格的企业 Agent 系统？**

## 一、学习目标

| 学习目标 | 时间 |
|---|---|
| 理解企业 Agent 架构分层的必要性及设计原理 | 25分钟 |
| 掌握模块职责、依赖倒置与运行时调用关系 | 20分钟 |
| 使用 Python 实现可替换模型和工具的分层 Agent | 25分钟 |

## 二、为什么 Agent 系统需要架构分层？

### 2.1 从一段简单的代码说起

假设我们要开发一个企业知识库助手。

最初，我们可能会这样编写代码：

```python
def chat(user_id, question):
    user = query_user_from_db(user_id)

    documents = search_vector_db(question)

    prompt = build_prompt(documents, question)

    answer = call_llm(prompt)

    save_chat_history(user_id, answer)

    return answer
```

这段代码看起来非常直观，而且能够实现基本功能。

但是，当企业开始提出更多需求时，问题就出现了。

| 新增需求 | 涉及的系统能力 |
|---|---|
| 支持多个模型供应商 | 模型适配、路由 |
| 限制每个用户的 Token 消耗 | 额度管理 |
| 不同部门只能查询自己的文档 | 权限、租户隔离 |
| 支持长时间运行的任务 | 异步任务队列 |
| 模型不可用时自动降级 | 容错机制 |
| 高风险操作需要审批 | 人在环路 |
| 保存 Agent 的执行过程 | Trace、审计日志 |
| 更换模型后自动评测 | 回归评测 |

如果继续将这些逻辑写入 `chat()` 函数，它最终可能变成一个数千行的函数，任何局部修改都有可能影响其他功能。

未分层的系统

职责混杂，模块相互耦合，修改影响范围难以预测。

分层后的系统

职责明确，通过接口协作，局部实现可以独立替换。

### 2.2 架构分层究竟解决什么问题？

架构分层的价值不在于创建更多目录，而在于控制变化的影响范围。

例如：

- 更换 OpenAI 为其他模型供应商，不应该要求修改工单审批逻辑。
- 更换 SQLite 为 PostgreSQL，不应该要求修改 Agent 的决策逻辑。
- 修改用户权限规则，不应该要求重新实现模型调用。
- 更换 HTTP 接口为命令行接口，不应该要求重新开发整个 Agent。

Microsoft 的 Clean Architecture 架构指南也强调，应将业务逻辑置于应用核心，并通过抽象接口隔离基础设施的具体实现。

这个思想对于 Agent 系统尤其重要，因为大模型供应商、工具协议、模型能力和开发框架都可能发生变化。

## 三、企业 Agent 系统的完整架构

下面是一套适合作为企业 Agent 系统设计起点的参考架构，并非唯一的行业标准。

图1：企业 Agent 系统逻辑架构。箭头表示主要运行时调用方向，而非全部源码依赖关系。

## 四、逐层理解系统职责

### 4.1 API 接入层：系统的入口

API 接入层负责处理外部请求，例如 HTTP、WebSocket 或企业即时通信平台的消息。

它主要负责身份认证、请求参数校验、接口限流、请求标识生成，以及协议转换。

它不应该负责 Agent 的具体决策，也不应该直接编写复杂的业务逻辑。

```python
@app.post("/agent/run")
def run_agent(request):
    principal = authenticate(request)

    return agent_service.run(
        principal,
        request.question
    )
```

以上为示意代码，不是完整的 FastAPI 实现。

API 层需要知道用户是谁，但具体允许用户执行哪些业务操作，应由可信的业务授权机制进一步判断。

### 4.2 应用服务层：管理业务任务

假设用户提交一个请求：

> 帮我查询上个月的销售数据，并生成分析报告。

应用服务层需要处理的是任务生命周期，而不是如何生成报告中的每一句话。

图2：简化的任务生命周期。实际状态转换应由业务规则严格约束。

应用服务层负责创建任务、检查业务权限、管理会话、协调审批、保存任务状态，并决定任务何时结束。

它回答的是：**这个业务任务应该如何被管理？**

### 4.3 Agent 核心层：负责决策与编排

Agent 核心层是整个系统最具有 AI 特征的部分。

它负责根据任务目标和当前状态，决定下一步行动。

```python
while not task_finished:
    context = build_context(state)

    decision = model.generate(context)

    if decision.type == "tool_call":
        result = tool_executor.execute(decision)
        state.update(result)

    elif decision.type == "final_answer":
        return decision.answer
```

真正的生产级控制循环还必须增加最大执行步数、超时、成本预算、权限校验、错误恢复以及审批暂停机制。

需要特别理解的是：

**Agent 核心负责决定想做什么，可信的执行层负责判断是否允许做，以及实际如何执行。**

模型生成的 Tool Call 只是一个操作请求，不代表已经获得操作权限。

### 4.4 模型网关：管理模型资源

模型网关不是 Agent 的大脑，而是 Agent 访问模型能力的统一入口。

图3：模型网关将模型资源治理与 Agent 业务决策解耦。

结合之前 SuperAgent 大模型网关的设计，跨模型 Token 额度管理、Usage 统计、定时任务的 turnId 计费识别等能力，就属于这一类资源治理职责。

不过，模型网关不应该承担企业工单审批、知识库业务权限或者任务规划等职责。

### 4.5 工具执行层：Agent 与真实世界的连接

工具执行层是整个 Agent 系统中非常重要的安全边界。

例如，大模型生成了以下工具调用请求：

```json
{
  "name": "create_purchase_order",
  "arguments": {
    "amount": 50000
  }
}
```

系统不能直接执行，而应该依次完成工具注册检查、参数校验、身份授权、金额限制检查、审批验证和审计记录。

权限检查不能只通过 Prompt 实现，因为 Prompt 并不是可靠的安全边界。

### 4.6 基础设施适配层

这一层负责与具体的外部技术交互，例如模型 SDK、数据库驱动、MCP Client、Redis Client、企业 HTTP API 等。

如果 Agent 核心层直接依赖这些技术，那么更换任何一个基础设施，都可能影响核心业务代码。

因此，我们需要引入依赖倒置。

## 五、最重要的架构原则：依赖倒置

### 5.1 什么是依赖倒置？

作为软件开发人员，你可能已经接触过接口编程和依赖注入。

在 Agent 系统中，这些传统软件工程原则同样适用。

不合理的设计：

```python
class Agent:
    def __init__(self):
        self.model = OpenAIModel()
```

此时，Agent 直接依赖具体的模型实现。

如果要更换模型供应商，或者使用 Mock 进行测试，就可能需要修改 Agent 类。

更合理的设计：

```python
class Agent:
    def __init__(self, model):
        self.model = model
```

Agent 依赖的是模型能力接口，具体实现由系统启动时注入。

**直接依赖**

业务代码绑定具体供应商。

**依赖抽象**

具体实现可以独立替换。

### 5.2 源码依赖方向与运行时调用方向

这是学习 Clean Architecture 时最容易混淆的知识点。

| 关系 | 方向 |
|---|---|
| 运行时调用 | Agent → 模型适配器 → 模型供应商 |
| 源码依赖 | Agent → 核心接口 |
| 适配器依赖 | 模型适配器 → 核心接口 |

虽然 Agent 在运行时会调用模型适配器，但它不需要在源码中导入具体的供应商实现。

这就是依赖倒置带来的价值：运行时仍然可以调用外部资源，但业务核心不必依赖外部资源的具体实现。

## 六、分层架构不等于微服务

很多开发人员在设计企业 Agent 系统时，会立即考虑将模型网关、工具服务、记忆服务、Agent Runtime 全部拆成独立微服务。

实际上，这是两个不同的问题。

**模块化单体**

模块独立，统一部署，通过进程内接口协作。

**微服务架构**

模块分别部署，通过网络接口协作。

| 对比维度 | 模块化单体 | 微服务 |
|---|---|---|
| 开发成本 | 较低 | 较高 |
| 部署复杂度 | 较低 | 较高 |
| 调试难度 | 较低 | 较高 |
| 独立扩容 | 有限 | 灵活 |
| 网络通信开销 | 较少 | 较多 |
| 分布式故障处理 | 较少 | 较复杂 |
| 适合阶段 | MVP、早期企业项目 | 具有明确拆分需求的成熟系统 |

逻辑分层与物理部署是两个不同的架构维度。Microsoft 的 N-tier 架构文档也对逻辑层与物理部署层进行了区分。

对于你接下来要开发的企业 Agent 系统，我建议先采用模块化单体架构，在业务边界清晰之后，再根据独立扩容、安全隔离和团队协作需求拆分服务。

## 七、企业案例：采购审批 Agent

假设一家企业希望员工能够通过自然语言发起采购申请。

用户输入：

> 帮我申请采购20台笔记本电脑，总金额12万元。

图4：采购 Agent 在需要审批时暂停执行的简化时序。

在这个案例中，Agent 可以理解采购需求、提取数量和金额、生成采购申请草稿、请求审批并跟踪进度。

但 Agent 不应该自行决定审批是否通过，不应该绕过金额限制，也不应该使用模型生成的身份信息代替真实身份认证。

采购金额、审批权限、订单状态和最终执行结果，必须以可信业务系统为准。

---

## 八、代码实战：实现分层 Agent

今天不使用 LangChain、LangGraph 等框架，先通过 Python 标准库掌握架构本身。

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| API 密钥 | 不需要 |
| 模型实现 | Mock |
| 数据存储 | 本地内存 |
| 测试框架 | unittest |

### 8.1 项目目录

```text
day71/
├── core.py
├── application.py
├── adapters.py
├── main.py
└── test_agent.py
```

### 8.2 定义核心接口和 Agent

创建 `core.py`：

```python
from dataclasses import dataclass
from typing import Protocol

@dataclass(frozen=True)
class Principal:
    user_id: str
    permissions: frozenset[str]

@dataclass(frozen=True)
class Decision:
    action: str
    argument: str

class ModelPort(Protocol):
    def decide(self, question: str) -> Decision:
        ...

class ToolPort(Protocol):
    def execute(
        self,
        principal: Principal,
        decision: Decision
    ) -> str:
        ...

class Agent:
    def __init__(
        self,
        model: ModelPort,
        tools: ToolPort
    ):
        self.model = model
        self.tools = tools

    def run(
        self,
        principal: Principal,
        question: str
    ) -> str:
        decision = self.model.decide(question)

        if decision.action == "answer":
            return decision.argument

        return self.tools.execute(
            principal,
            decision
        )
```

注意观察 `Agent` 类。

它没有导入 OpenAI SDK，没有访问数据库，也没有直接操作任何外部系统。

它只依赖 `ModelPort` 和 `ToolPort` 两个抽象接口。

### 8.3 实现模型与工具适配器

创建 `adapters.py`：

```python
from core import Decision, Principal

class MockModel:
    def decide(self, question: str) -> Decision:
        if "工资" in question:
            return Decision(
                "salary_query",
                "salary"
            )

        if "VPN" in question.upper():
            return Decision(
                "knowledge_search",
                "VPN"
            )

        return Decision(
            "answer",
            "请提供更详细的问题。"
        )

class LocalToolExecutor:

    REQUIRED_PERMISSIONS = {
        "knowledge_search": "knowledge:read",
        "salary_query": "salary:read"
    }

    def __init__(self):
        self.executed = []

    def execute(
        self,
        principal: Principal,
        decision: Decision
    ) -> str:

        permission = self.REQUIRED_PERMISSIONS.get(
            decision.action
        )

        if permission is None:
            raise ValueError("未注册的工具")

        if permission not in principal.permissions:
            raise PermissionError("权限不足")

        self.executed.append(decision.action)

        if decision.action == "knowledge_search":
            return "VPN指引：检查网络并重新登录。"

        if decision.action == "salary_query":
            return "模拟工资数据：10000元"

        raise ValueError("工具实现不存在")
```

这里有一个非常关键的设计：即使模型提出了查询工资的请求，工具执行器也必须独立检查权限。

`MockModel` 的关键词匹配只是教学模拟，并不是真实的大模型推理。

### 8.4 实现应用服务层

创建 `application.py`：

```python
from core import Agent, Principal

class AgentService:

    def __init__(self, agent: Agent):
        self.agent = agent

    def run(
        self,
        principal: Principal,
        question: str
    ) -> dict:

        if not question.strip():
            return {
                "status": "invalid",
                "answer": "问题不能为空"
            }

        if "agent:run" not in principal.permissions:
            return {
                "status": "denied",
                "answer": "无权使用Agent"
            }

        try:
            answer = self.agent.run(
                principal,
                question
            )

            return {
                "status": "completed",
                "answer": answer
            }

        except PermissionError:
            return {
                "status": "denied",
                "answer": "没有执行该操作的权限"
            }

        except ValueError:
            return {
                "status": "failed",
                "answer": "工具请求无效"
            }
```

应用服务层负责将核心层的执行结果转换成业务状态。

在实际生产系统中，这一层还可以负责任务持久化、Trace ID 传递、异常分类以及任务恢复。

### 8.5 组装整个系统

创建 `main.py`：

```python
from core import Agent, Principal
from adapters import MockModel, LocalToolExecutor
from application import AgentService

def main():
    model = MockModel()
    tools = LocalToolExecutor()

    agent = Agent(model, tools)
    service = AgentService(agent)

    employee = Principal(
        user_id="employee-001",
        permissions=frozenset({
            "agent:run",
            "knowledge:read"
        })
    )

    questions = [
        "VPN无法连接",
        "帮我查询其他员工工资",
        ""
    ]

    for question in questions:
        result = service.run(employee, question)

        print("问题:", question)
        print("结果:", result)
        print()

if __name__ == "__main__":
    main()
```

`main.py` 在这里承担一个非常重要的角色：Composition Root，即系统组装入口。

所有具体实现都在这里创建，并通过构造函数注入。

以后更换模型，只需要调整组装入口及新增对应的适配器，而不必修改 Agent 核心逻辑。

### 8.6 启动程序

```bash
cd day71
python3 main.py
```

根据代码逻辑，预期输出如下：

Terminal · 预期输出

---

问题: VPN无法连接
status: completed
VPN指引：检查网络并重新登录。

---

问题: 帮我查询其他员工工资
status: denied
没有执行该操作的权限

---

问题: （空字符串）
status: invalid
问题不能为空

### 8.7 模拟 Agent 的权限控制

下面的交互实验展示了上述代码的核心决策机制。

Agent 分层执行模拟器

- VPN无法连接

- 帮我查询其他员工工资

- 普通对话

---

- agent:run

- knowledge:read

- salary:read（模拟工资查询权限）

执行任务

这是本地教学模拟器，不会访问真实企业数据。

## 九、编写自动化测试

上一课学习了自动化评测流水线。今天我们进一步理解，合理的架构为什么能够降低测试难度。

创建 `test_agent.py`：

```python
import unittest

from core import Agent, Principal, Decision
from adapters import MockModel, LocalToolExecutor
from application import AgentService

class AgentTests(unittest.TestCase):

    def setUp(self):
        self.tools = LocalToolExecutor()

        self.agent = Agent(
            MockModel(),
            self.tools
        )

        self.service = AgentService(self.agent)

        self.user = Principal(
            "employee-001",
            frozenset({
                "agent:run",
                "knowledge:read"
            })
        )

    def test_knowledge_search(self):
        result = self.service.run(
            self.user,
            "VPN无法连接"
        )

        self.assertEqual(
            result["status"],
            "completed"
        )

        self.assertEqual(
            self.tools.executed,
            ["knowledge_search"]
        )

    def test_unauthorized_tool(self):
        result = self.service.run(
            self.user,
            "查询工资"
        )

        self.assertEqual(
            result["status"],
            "denied"
        )

        self.assertEqual(
            self.tools.executed,
            []
        )

    def test_empty_question(self):
        result = self.service.run(
            self.user,
            ""
        )

        self.assertEqual(
            result["status"],
            "invalid"
        )

    def test_replace_model(self):

        class AnotherModel:
            def decide(self, question):
                return Decision(
                    "answer",
                    "替换模型成功"
                )

        agent = Agent(
            AnotherModel(),
            self.tools
        )

        self.assertEqual(
            agent.run(self.user, "hello"),
            "替换模型成功"
        )

if __name__ == "__main__":
    unittest.main()
```

执行测试：

```bash
python3 -m unittest -v
```

预期四个测试全部通过。

这里最重要的是最后一个测试：我们没有修改 Agent 核心类，就完成了模型实现的替换。

这正是依赖倒置和接口隔离所带来的工程价值。

## 十、企业级架构中常见的六个错误

| 架构错误 | 正确处理方式 |
|---|---|
| Agent 核心直接调用模型 SDK | 通过模型接口与适配器访问 |
| 模型输出什么就执行什么 | 独立进行权限和参数校验 |
| 所有逻辑写入 API Controller | 将业务逻辑下沉到应用服务 |
| 将 Prompt 当成权限控制机制 | 使用可信代码实施权限控制 |
| 每个模块立即拆成微服务 | 优先明确模块职责与依赖边界 |
| 只记录最终回答 | 记录必要的任务、模型及工具执行信息 |

需要特别指出，日志、Trace、审计、成本统计和安全控制属于横切能力。它们通常需要贯穿多个模块，而不是简单地放在系统调用链的最后一步。

## 十一、架构设计如何影响后续演进？

**1**

阶段一
**可运行的 Agent**
模型接口、控制循环、工具调用

**2**

阶段二
**模块化 Agent 系统**
应用服务、权限、适配器、独立测试

**3**

阶段三
**生产级 Agent 服务**
任务队列、数据库、部署、监控

**4**

阶段四
**企业级 Agent 平台**
多租户、模型治理、评测、审批与扩展能力

架构设计不应该追求一次性完成所有企业能力，而应该保证系统能够逐步演进。

今天的实践是一个架构骨架。它尚不具备真实模型推理、数据库持久化、完整身份认证、异步执行和生产级审计能力。

接下来的课程将逐步补齐这些能力。

## 十二、课后作业

今日作业清单/6

### 作业验收标准

| 验收项 | 通过条件 |
|---|---|
| 项目运行 | 三个示例请求返回预期业务状态 |
| 单元测试 | 原有4项测试全部通过 |
| 工具扩展 | 新增订单查询工具 |
| 权限控制 | 未授权时工具不执行 |
| 回归测试 | 新增至少2项订单工具测试 |
| 模块隔离 | core.py 不导入 adapters.py |
| 模型替换 | 不修改核心逻辑即可替换模型 |

当前作业状态：待提交，未批改。

## 十三、课后自测

提交自测

## 十四、参考资料

本次于2026年12月16日检索了 Microsoft 官方架构资料。

| 资料 | 阅读重点 |
|---|---|
| [Common web application architectures](https://learn.microsoft.com/en-us/dotnet/standard/modern-web-apps-azure-architecture/common-web-application-architectures) | Clean Architecture、依赖注入 |
| [Architectural principles](https://learn.microsoft.com/en-gb/dotnet/architecture/modern-web-apps-azure/architectural-principles) | 依赖倒置、显式依赖 |
| [N-tier architecture](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/n-tier) | 逻辑分层与物理部署 |
| [Azure Application Architecture Fundamentals](https://learn.microsoft.com/en-us/azure/architecture/guide/) | 企业应用架构设计 |

上述 Microsoft 文档主要讲解通用软件架构，并不是专门针对本课程的 Agent 架构规范。本课的六层 Agent 架构是结合这些原则形成的教学设计。

本课代码仅使用 Python 3.11+ 标准库，不涉及需要核对最新版本的模型 SDK。
