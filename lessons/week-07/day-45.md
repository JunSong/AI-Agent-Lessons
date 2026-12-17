---
lesson: 45
week: 7
day: 3
title: "LangGraph 与无框架开发对比"
duration: "65分钟"
license: CC-BY-NC-SA-4.0
---
# 第 45 课：LangGraph 与无框架开发对比
已推送53.57%，实际学习完成情况以作业验收为准。

**本节课程 Markdown 文档**
包含 YAML 元数据、Mermaid 图解、完整源码、作业及参考资料
[下载 Day45 课程文档](sandbox:/mnt/data/Day45-LangGraph与无框架开发对比.md)

**Python 实践源码**
包含纯 Python 和 LangGraph 两种实现
[下载 day45.py](sandbox:/mnt/data/day45.py)

前两节课，我们已经学习了如何自行实现 DAG 工作流执行器，以及如何通过异步编程提高执行效率。

今天需要思考一个更贴近实际软件开发的问题：

**既然我们自己就能实现 Agent 工作流，为什么还需要 LangGraph 这样的框架？企业开发 Agent 时，究竟应该选择开源框架，还是自主研发？**

理解这个问题，比单纯学会调用框架 API 更重要。

---

## 一、学习目标

- 理解 LangGraph 出现的原因，以及 State、Node、Edge、Reducer、Runtime 等核心概念。
- 使用同一组业务函数，分别通过纯 Python 和 LangGraph 实现一个企业工作流。
- 建立 Agent 框架技术选型能力，理解框架的收益、成本和能力边界。

## 二、为什么需要 Agent 框架？

### 2.1 从一个简单的 Agent 开始

假设我们需要开发一个企业客服 Agent。

最初的需求非常简单：接收用户问题，查询知识库，调用大模型生成答案。

简单的线性工作流

使用普通 Python 函数就能完成：

```python
def agent(question):
    documents = search(question)
    answer = call_llm(question, documents)
    return answer
```

这种情况下，引入复杂的 Agent 框架可能反而增加开发和维护成本。

但是随着业务发展，产品经理不断提出新的需求。

| 新增需求 | 开发者需要解决的问题 |
|---|---|
| 同时查询多个知识库 | 并发调度 |
| 根据问题选择不同工具 | 条件路由 |
| 检索结果不够准确时重新搜索 | 循环与终止条件 |
| 用户申请退款时转人工 | 人工介入 |
| 审批可能持续两天 | 状态持久化 |
| 服务重启后继续执行 | 断点恢复 |
| 模型调用失败时重试 | 容错机制 |
| 查看每一步执行结果 | 可观测性 |

如果全部自行实现，你最终可能不只是在开发一个客服 Agent，而是在开发一个通用的 Agent 运行时。

这就是 LangGraph 等编排框架存在的工程价值。

### 2.2 Agent 框架在系统中的位置

企业 Agent 系统概念分层：框架主要承担编排与运行时职责。

框架不是大模型，也不是企业业务系统。

它负责组织模型、工具、状态和任务之间的关系，并提供可以复用的执行机制。

**引入 Agent 框架，不代表 Agent 就会变得更聪明。** 模型能力、知识质量、业务规则和系统编排是不同层次的问题。

## 三、认识 LangGraph

LangGraph 是面向有状态、长时间运行的 Agent 和工作流的编排框架及运行时。它允许开发者显式定义任务之间的执行关系，并提供持久化、流式输出和人工介入等机制。

### 3.1 LangChain、LangGraph、LangSmith 有什么区别？

**LangChain**
模型集成与高层 Agent 开发
提供模型接口、工具集成和 Agent 抽象。

---

**LangGraph**
工作流编排与执行运行时
负责状态图、控制流、任务恢复和人工介入。

---

**LangSmith**
可观测性、评测与部署平台
用于追踪执行过程、评估输出和监控应用。

LangGraph 可以独立使用，并不要求你必须采用 LangChain 的高层 Agent 接口。

例如，你完全可以使用自己的模型网关、工具注册中心和企业 API，再使用 LangGraph 负责工作流编排。

### 3.2 LangGraph 的核心概念

LangGraph 的 Graph API 主要围绕 State、Node 和 Edge 构建。

| 核心概念 | 作用 | 类比传统开发 |
|---|---|---|
| State | 保存当前业务数据 | Context、DTO |
| Node | 执行具体任务 | Service 方法 |
| Edge | 定义节点间的执行关系 | 控制流 |
| Conditional Edge | 根据状态选择下一步 | if / switch |
| Reducer | 定义状态更新的合并规则 | 数据合并函数 |
| Checkpoint | 保存执行状态 | 执行快照 |
| Runtime | 管理工作流执行 | 调度引擎 |

这些概念并不是 LangGraph 凭空创造出来的，它们与状态机、图论、工作流引擎和分布式系统中的很多思想都有联系。

## 四、深入理解状态图

### 4.1 DAG 和状态图有什么区别？

上一课我们使用了 DAG，即有向无环图。

DAG 适合执行依赖关系明确、不会反复回到前置节点的任务。但是 Agent 经常需要根据执行结果重新尝试。

**DAG 工作流**

不允许形成循环。

**可循环状态图**

允许重新执行检索节点。

状态图可以表达更加灵活的执行逻辑，但也引入了新的风险：无限循环。

例如，Agent 一直认为知识库检索结果不够好，就可能持续调用检索工具和模型。

因此，企业 Agent 必须设计最大执行步数、最大重试次数、Token 预算、总执行时间以及失败退出策略。框架能够提供部分运行限制，但业务预算仍需要应用层控制。

### 4.2 State 为什么重要？

假设我们定义一个工单处理状态：

```python
from typing import TypedDict

class TicketState(TypedDict):
    ticket_id: str
    question: str
    risk_level: str
    retry_count: int
    answer: str
```

每个节点不再需要通过复杂的函数调用链传递所有数据，而是读取自己需要的状态，并返回相应更新。

```python
def classify(state):
    return {
        "risk_level": "high"
    }
```

其他字段不必重新返回。

需要注意，`TypedDict` 主要提供静态类型信息，不代表输入已经经过运行时安全校验。来自模型或外部系统的数据仍然需要验证。

### 4.3 Reducer：并发状态更新如何合并？

假设两个知识库检索节点同时执行。

节点 A 返回：

```python
{"documents": ["员工手册"]}
```

节点 B 返回：

```python
{"documents": ["报销制度"]}
```

两个节点都在更新 `documents`，那么最终状态应该是什么？

如果没有明确的合并规则，并发更新同一普通状态字段可能产生冲突。

可以使用 Reducer 定义列表合并行为：

```python
from typing import Annotated, TypedDict
import operator

class State(TypedDict):
    documents: Annotated[
        list[str], operator.add
    ]
```

列表拼接只是最简单的合并策略。真实 RAG 系统还可能需要文档去重、相关性排序和 Token 数量控制。

LangGraph 的状态字段可以分别定义更新策略，默认更新会替换旧值。

### 4.4 Runtime 到底做了什么？

当我们执行：

```python
graph.invoke(initial_state)
```

可以从概念上将运行过程理解为：

教学简化图，并非 LangGraph 内部源码的逐行调用关系。

LangGraph 使用受 Pregel 计算模型启发的 super-step 执行方式。可以并发执行的节点在同一个步骤内推进，状态更新按照运行时规则合并，再继续后续步骤。

这与上一课自行实现的分批 DAG 调度器存在相似之处，但 LangGraph 支持更丰富的状态图语义。

---

## 五、企业案例：客服工单处理 Agent

假设我们正在开发一个电商企业的客服工单助手。

业务要求如下：普通物流问题由 Agent 生成回复草稿；涉及退款的工单必须转人工；Agent 不允许直接执行退款操作。

工单路由交互实验

- 用户：我的快递什么时候到？

- 用户：我要申请订单退款。

---

当前 State

本实验使用确定性规则模拟风险分类，不调用真实大模型。

这个案例的关键并不是让模型决定是否退款，而是让模型或规则辅助识别问题，再由受控的业务工作流执行后续操作。

| Agent 可以做什么 | Agent 不可以做什么 |
|---|---|
| 理解用户问题 | 擅自修改订单 |
| 查询授权范围内的信息 | 绕过退款审批 |
| 生成客服回复草稿 | 自行授予业务权限 |
| 提交人工审核请求 | 未经授权执行资金操作 |

框架可以帮助实现执行路径，但业务权限仍然必须由企业系统负责。

## 六、代码实践：两种实现方式对比

### 6.1 实验环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| LangGraph | 1.x API |
| API Key | 不需要 |
| 模型调用 | Mock |
| 数据库 | 本节不需要 |
| 实践目标 | 对比两种编排方式 |

本次已查阅 LangGraph 官方 Graph API 文档，核对日期为2026年12月14日。未核实最新补丁版本，因此使用 1.x 版本范围，并要求安装后记录实际版本。

### 6.2 首先实现独立的业务逻辑

良好的工程设计应该尽量避免业务逻辑与框架强耦合。

创建 `day45.py`：

```python
from typing import TypedDict

class State(TypedDict, total=False):
    ticket: str
    risk: str
    result: str

def classify(s: State) -> State:
    return {
        "risk": (
            "high"
            if "退款" in s["ticket"]
            else "low"
        )
    }

def route(s: State) -> str:
    return (
        "review"
        if s["risk"] == "high"
        else "draft"
    )

def review(s: State) -> State:
    return {"result": "等待人工审批"}

def draft(s: State) -> State:
    return {"result": "已生成回复草稿"}
```

这里的四个业务函数没有依赖 LangGraph。

这是刻意设计的：无论未来使用哪一种框架，核心业务逻辑都可以保留。

### 6.3 方案一：纯 Python 实现

```python
def plain(ticket: str) -> State:
    s: State = {"ticket": ticket}

    s.update(classify(s))

    handlers = {
        "review": review,
        "draft": draft
    }

    handler = handlers[route(s)]

    s.update(handler(s))

    return s
```

执行：

```python
print(plain("查询物流"))
print(plain("申请退款"))
```

这种实现非常简单，而且具备明确的业务分支。

如果企业需求仅仅如此，我会优先采用纯 Python，而不是立即引入框架。

### 6.4 方案二：LangGraph 实现

安装依赖：

```bash
python3 -m venv .venv
source .venv/bin/activate

python -m pip install 'langgraph>=1,<2'

python -m pip show langgraph
```

然后使用之前定义的业务函数构建状态图。

```python
def build_graph():
    from langgraph.graph import (
        StateGraph,
        START,
        END
    )

    g = StateGraph(State)

    g.add_node("classify", classify)
    g.add_node("review", review)
    g.add_node("draft", draft)

    g.add_edge(START, "classify")

    g.add_conditional_edges(
        "classify",
        route,
        {
            "review": "review",
            "draft": "draft"
        }
    )

    g.add_edge("review", END)
    g.add_edge("draft", END)

    return g.compile()
```

调用工作流：

```python
graph = build_graph()

result = graph.invoke({
    "ticket": "申请退款"
})

print(result)
```

### 6.5 逐步理解框架代码

| API | 作用 |
|---|---|
| `StateGraph(State)` | 定义状态图及状态结构 |
| `add_node()` | 注册任务节点 |
| `add_edge()` | 注册固定执行路径 |
| `add_conditional_edges()` | 注册条件执行路径 |
| `compile()` | 构建可执行工作流 |
| `invoke()` | 执行工作流 |

注意，LangGraph 并没有替我们实现退款风险判断。真正的业务逻辑仍然来自我们之前定义的 `classify()` 和 `route()`。

框架接管的是控制流和状态管理，而不是业务决策本身。

### 6.6 运行完整测试

将以下测试代码添加到文件末尾，或者直接使用本节提供的完整源码。

```python
if __name__ == "__main__":
    import sys

    graph = (
        build_graph()
        if "--graph" in sys.argv
        else None
    )

    cases = [
        ("查询物流", "已生成回复草稿"),
        ("申请退款", "等待人工审批")
    ]

    for ticket, expected in cases:
        result = plain(ticket)

        assert result["result"] == expected

        if graph is not None:
            graph_result = graph.invoke({
                "ticket": ticket
            })

            assert graph_result == result

        print(result)

    print("PASS")
```

运行纯 Python 版本：

```bash
python day45.py
```

运行 LangGraph 版本，并比较两种实现的结果：

```bash
python day45.py --graph
```

锁定实际安装的依赖版本：

```bash
python -m pip freeze > requirements.lock.txt
```

**本次实际测试结果**

纯 Python 通过

{'ticket': '查询物流',
 'risk': 'low',
 'result': '已生成回复草稿'}

{'ticket': '申请退款',
 'risk': 'high',
 'result': '等待人工审批'}

PASS

已使用 Python 3.13.5 实际执行纯 Python 测试。当前环境未安装 LangGraph，因此框架版本尚未执行验证。

[下载完整实践源码 day45.py](sandbox:/mnt/data/day45.py)

需要特别注意：本节中的“等待人工审批”只是业务状态返回，并不是真正的工作流中断和恢复。我们将在后续课程中实现真正的持久化执行。

---

## 七、框架与自研方案的深度对比

### 7.1 框架到底帮我们节省了什么？

| 对比维度 | 自研执行引擎 | LangGraph |
|---|---|---|
| 初始开发 | 简单场景较快 | 需要学习框架 |
| 固定工作流 | 容易实现 | 支持 |
| 动态路由 | 自行实现 | 提供图路由 |
| 循环执行 | 自行实现 | 支持 |
| 状态合并 | 自行设计 | 提供 Reducer |
| 并发调度 | 自行实现 | 提供运行时机制 |
| 状态持久化 | 自行设计 | 提供 Checkpointer 接口 |
| 人工介入 | 自行管理生命周期 | 提供中断与恢复机制 |
| 业务权限 | 自行实现 | 仍需自行实现 |
| 模型额度 | 自行实现 | 仍需应用层或网关控制 |
| 依赖升级 | 自主控制 | 需要关注框架兼容性 |
| 底层控制权 | 较高 | 受框架抽象约束 |

框架的优势主要体现在复杂工作流中，而不是每一种 Agent 应用中。

### 7.2 Checkpoint 不是数据库事务

这是一个非常容易被误解的概念。

假设一个 Agent 正在处理退款业务：

退款 API 已经执行成功，但 Agent 尚未来得及保存最新执行状态，服务就发生了崩溃。

恢复工作流时，退款节点可能重新执行。

因此，必须为业务操作设计幂等键，例如：

```python
idempotency_key = f"refund:{order_id}:{request_id}"
```

并由退款服务负责识别重复请求。

LangGraph 的恢复机制可能涉及节点重新执行，因此不能把 Checkpoint 当作外部业务操作的事务回滚机制。

这是企业 Agent 从 Demo 走向生产环境时必须解决的问题。

### 7.3 什么时候应该引入框架？

Agent 框架选型辅助评估
选择你的项目实际存在的需求。

---

框架引入倾向

分

建议优先使用普通函数、状态机或轻量级工作流执行器。

这是本课程设计的启发式评估工具，并非官方标准或经过统计验证的选型模型。

## 八、企业级 Agent 的推荐架构

无论最终选择 LangGraph 还是自主研发，都建议将核心业务能力与框架解耦。

推荐的概念架构：业务能力、模型网关和安全治理不应完全依赖编排框架。

例如，可以先定义一个自己的工作流执行接口：

```python
from typing import Protocol

class WorkflowEngine(Protocol):

    async def execute(
        self,
        workflow_id: str,
        state: dict
    ) -> dict:
        ...
```

然后分别提供 `LangGraphEngine` 和 `CustomWorkflowEngine` 实现。

不过，这种抽象也存在成本。不同框架的状态模型、恢复机制和执行语义并不完全相同，不能指望仅靠一个接口就实现所有框架之间的无损切换。

在需求尚不明确时，不必过早设计一个兼容所有框架的通用平台。

---

## 九、每日作业

第45课作业清单

/5

提交作业自查记录

正式验收需要提供源码、依赖版本及运行日志。目前尚未收到本节作业，不计为学习完成。

## 十、课后自测

知识掌握测试

/5 已答

提交并查看答案

## 十一、本节知识总结

今天最重要的认知是：**Agent 框架解决的是通用工程问题，而不是企业特有的业务问题。**

一个成熟的 Agent 开发者，不仅应该知道如何使用框架，还应该知道框架内部在解决什么问题、哪些能力不能交给框架，以及什么时候根本不需要框架。

## 十二、官方学习资料

本节已实际查阅以下官方文档：

**[LangGraph Overview](https://docs.langchain.com/oss/python/langgraph/overview)**
框架定位、能力边界及 LangChain 生态关系。

---

**[Graph API Overview](https://docs.langchain.com/oss/python/langgraph/graph-api)**
State、Node、Edge、Reducer、Super-step 及图编译机制。

文档核对日期：2026年12月14日。
