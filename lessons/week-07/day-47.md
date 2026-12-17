---
lesson: 47
week: 7
day: 5
title: "多 Agent 协作的原理与适用场景"
duration: "60分钟"
license: CC-BY-NC-SA-4.0
---
# 第 47 课：多 Agent 协作的原理与适用场景
已推送55.95%，不代表实际学习完成率。

**[下载本节课 Markdown 文档](sandbox:/mnt/data/Day47-多Agent协作.md)**
包含 YAML 元数据、Mermaid 图解、实践源码及作业。

---

**[下载 Python 实践源码](sandbox:/mnt/data/day47.py)**
无需 API Key，三个运行测试已通过。

上一节课，我们学习了 Agent 状态持久化与断点恢复。今天开始研究一个在 AI 领域非常热门、但也容易被过度使用的技术：Multi-Agent（多智能体协作）。

假设你要开发一个企业经营分析 Agent，它需要查询销售数据、研究市场信息、分析经营状况、生成报告并审核报告内容。

你可以让一个 Agent 完成全部工作，也可以将这些工作交给不同的 Agent。

**那么，为什么需要多个 Agent？多个 Agent 是不是一定比单个 Agent 更聪明？它们之间又是如何通信和协作的？**

这就是本节课要解决的问题。

## 一、学习目标

- 理解单 Agent、多角色工作流和多 Agent 系统的本质区别。
- 掌握 Supervisor、Worker、Handoff 等协作模式及其适用场景。
- 使用 Python 实现一个具有角色分工、预算限制和证据校验能力的协作原型。

## 二、为什么会出现多 Agent？

### 2.1 单 Agent 的能力边界

在之前的课程中，我们已经学习过 Agent 的基本运行机制：

接收任务 → 分析任务 → 选择工具 → 执行工具 → 观察结果 → 决定下一步。

一个 Agent 可以拥有很多工具，也可以完成相当复杂的任务。

图1：拥有多个工具的单 Agent 系统。

随着任务复杂度增加，单 Agent 可能面临以下问题。

| 问题 | 产生原因 |
|---|---|
| 上下文过于庞大 | 所有资料、工具结果和历史集中在一起 |
| 工具选择困难 | 工具数量增加，选择错误的可能性上升 |
| 指令相互干扰 | 同时承担研究、执行、审核等职责 |
| 权限范围过大 | 同一个执行主体可能拥有过多业务权限 |
| 执行效率受限 | 独立任务可能没有得到充分并行处理 |

这些问题并不是单 Agent 必然存在的缺陷，而是复杂系统中可能出现的工程问题。

通过上下文管理、工具筛选、普通工作流编排，也可以解决其中很多问题。

多 Agent 只是其中一种解决方案。

### 2.2 多 Agent 的基本思想

多 Agent 的核心思想，是将复杂任务拆分给多个具有相对独立的任务上下文、决策能力和行动边界的执行单元。

图2：具有独立职责的多 Agent 协作系统。

如果你有微服务开发经验，可以将多 Agent 的设计思想类比为服务职责拆分。

不过，两者并不完全相同。微服务强调服务边界和独立部署，而多 Agent 更强调智能执行主体的决策、上下文、工具权限及协作关系。

多 Agent 不一定需要部署多个服务，也不一定需要使用多个不同的大模型。

## 三、什么才是真正的多 Agent？

这是一个非常容易产生认知偏差的地方。

假设我们写了下面这段代码：

```python
research = llm("你是一名研究员")
analysis = llm("你是一名分析师")
review = llm("你是一名审核员")
```

这算不算多 Agent？

严格来说，仅凭这些代码还不能认定它是多 Agent 系统。它更接近一个多角色 LLM 工作流，因为执行顺序完全由代码决定，每个角色也未必拥有独立的决策和工具执行能力。

**第一种：单 Agent**

---

**第二种：多角色工作流**

---

**第三种：多 Agent 系统**

| 特征 | 单 Agent | 多角色工作流 | 多 Agent |
|---|---|---|---|
| 决策主体 | 一个 | 通常由程序协调 | 多个 |
| 执行顺序 | 可动态决定 | 通常预定义 | 可以动态决定 |
| 上下文 | 统一管理 | 可按角色拆分 | 可独立管理 |
| 工具权限 | 集中 | 可以分配 | 可以独立授权 |
| 工程复杂度 | 较低 | 中等 | 较高 |
| 可预测性 | 取决于设计 | 通常较高 | 取决于协调机制 |

**Agent 的数量与大模型的数量没有直接关系。**

三个 Agent 可以共同使用同一个模型 API，只是拥有不同的任务状态、指令、工具集合和执行循环。

同样，一个 Agent 也可以根据任务需要调用多个不同的模型。

## 四、多 Agent 的五种常见协作模式

### 4.1 顺序协作（Sequential）

适合具有明确先后依赖关系的任务，例如合同分析、报告生成、文档翻译与校对。

优点是容易调试和测试。缺点是整体延迟会随着执行阶段增加。

如果每个步骤都是固定的，优先使用普通工作流即可，不必强行引入自主 Agent。

### 4.2 并行协作（Parallel）

适合彼此独立的子任务。

假设三个研究任务分别耗时10秒、15秒和20秒，理想情况下，串行执行需要45秒，而并行执行接近20秒加上汇总开销。

但汇总阶段需要考虑数据冲突、分支超时、部分失败和模型服务限流。

### 4.3 Supervisor-Worker（监督者与执行者）

Supervisor 的职责包括任务分解、选择 Worker、分配执行预算、收集结果和判断是否终止。

Worker 则专注于完成授权范围内的任务。

这种模式适合执行路径无法完全预先确定的复杂任务。但 Supervisor 本身也可能判断错误，造成错误分配或者无限循环，因此需要程序级的约束。

### 4.4 Handoff（控制权交接）

Handoff 不只是让一个 Agent 给另一个 Agent 发送消息，而是将后续任务的处理控制权交给另一个执行主体。

例如，客服 Agent 识别到用户正在咨询售后问题，于是将任务交给售后 Agent。

售后 Agent 可以继续与用户交互、查询授权数据，但交接本身不能自动赋予退款等敏感操作权限。

### 4.5 Evaluator-Optimizer（评估与优化）

适合代码审查、文档优化和报告质量检查。

但是，如果生成 Agent 和审核 Agent 使用相同模型，它们可能具有相似的认知偏差。

审核 Agent 认为结果正确，不代表结果一定正确。对于金额、权限、数据一致性等硬性要求，必须由程序执行确定性校验。

## 五、Agent 之间是如何通信的？

### 5.1 不应该只传递自然语言

一种简单但不够可靠的交接方式是：

```text
研究 Agent：
我已经研究完了，请你分析一下结果。
```

接收者不知道具体任务编号、原始证据、剩余预算以及允许执行的操作。

企业系统应当建立明确的任务交接契约。

```json
{
  "task_id": "report_001",
  "from": "research_agent",
  "to": "analysis_agent",
  "objective": "分析客服工单数量",
  "evidence": [
    {
      "source_id": "S1",
      "ticket_count": 12
    }
  ],
  "allowed_tools": ["calculator"],
  "remaining_calls": 3,
  "expected_output": "report_draft"
}
```

这里的 JSON 是教学用的内部通信结构，并非某个通用协议的标准格式。

### 5.2 通信契约的关键字段

| 字段 | 作用 |
|---|---|
| task_id | 关联同一个任务 |
| from / to | 标识发送方和接收方 |
| objective | 明确子任务目标 |
| evidence | 提供可追溯的事实依据 |
| allowed_tools | 限定可使用的工具 |
| remaining_calls | 防止无限调用 |
| expected_output | 约定输出结构 |

接收 Agent 应先校验任务，再执行任务。

特别需要注意：`allowed_tools` 不能仅由模型自行声明，真正的授权必须由可信的运行时控制。

### 5.3 与上一节课的关系

多 Agent 系统同样需要状态持久化。

例如研究 Agent 已完成工作，分析 Agent 执行到一半时服务器发生故障，恢复系统应该能够确定：

研究结果是否已经提交、分析任务是否需要重新执行、剩余预算是多少，以及之前是否已经产生外部业务操作。

因此，多 Agent 并没有取代上一节学习的 Checkpoint，而是进一步增加了状态协调的复杂度。

## 六、多 Agent 的成本与性能

很多人认为多个 Agent 一起工作就一定更快、更准确。这并不成立。

### 6.1 Token 成本

假设单 Agent 与多 Agent 完成同一个报告任务时，产生以下 Token 消耗。

| 方案 | 输入 Token | 输出 Token | 合计 |
|---|---|---|---|
| 单 Agent | 3,000 | 500 | 3,500 |
| 三角色协作 | 6,000 | 1,000 | 7,000 |

以上为教学假设数据，不是真实模型评测结果。在相同模型价格、没有缓存的情况下，本例中的协作成本是单 Agent 的两倍。

### 6.2 交互实验：计算多 Agent 调用成本

多 Agent 成本模拟器

Agent 数量

**个**

每个 Agent 平均调用次数

**次**

每次调用平均总 Token

****

假设综合单价（元 / 百万 Token）

---

模型调用次数
次

单任务 Token

单任务成本
¥

每月执行1万次
¥

简化估算，不包含输入输出差异定价、缓存、重试和工具费用。

如果未来开发企业 Agent 平台，应当在整个任务层面管理预算，而不是仅仅限制某一个 Agent 的调用次数。

### 6.3 多 Agent 是否能降低执行延迟？

串行与并行执行对比

理想执行耗时
秒

相对串行节省

假设三个任务完全独立，不考虑资源竞争、限流及汇总开销。

只有能够独立执行的任务才适合并行。如果分析 Agent 必须等待研究 Agent 提供数据，那么两者之间存在依赖关系，不能简单地同时执行。

## 七、企业案例：客服经营分析系统

假设一家企业希望每天自动分析客服工单，生成运营报告。

我们设计三个执行角色。

| 执行角色 | 可以做什么 | 不可以做什么 |
|---|---|---|
| 研究 | 读取授权工单 | 修改工单、跨租户查询 |
| 分析 | 统计、生成结论 | 编造缺失的数据 |
| 审核 | 检查报告与引用 | 绕过程序校验 |
| 协调器 | 管理任务和预算 | 擅自扩大权限 |

在这个案例中，我们刻意保留了程序校验层。

即使三个角色都认为报告正确，只要报告中的数字与可信业务数据不一致，就不能自动通过。

这体现了企业 Agent 的一个重要设计原则：**模型负责处理不确定性，程序负责执行确定性约束。**

---

## 八、代码实践：实现一个多角色协作原型

### 8.1 实验环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 模型调用 | Mock，可替换接口 |
| 实践时间 | 约20分钟 |

今天先实现一个固定顺序的多角色工作流，理解任务交接和协调机制，再考虑加入自主 Agent 执行循环。

### 8.2 项目结构

```text
day47/
└── day47.py
```

整个实验不依赖 LangGraph、AutoGen 或其他 Agent 框架。

### 8.3 完整源码

```python
import json
from typing import Protocol

class Model(Protocol):
    def call(self, role: str, data: dict) -> dict:
        ...

class Mock:
    def call(self, role, data):
        if role == "research":
            return {
                "facts": [{"id": "S1", "count": 12}]
            }

        if role == "analysis":
            return {
                "count": 12,
                "sources": ["S1"]
            }

        return {"approved": True}

def run(model, limit=3):
    trace = []

    def call(role, data):
        if len(trace) >= limit:
            raise RuntimeError("budget exhausted")

        trace.append(role)
        return model.call(role, data)

    # 研究角色：收集证据
    facts = call("research", {})["facts"]

    # 分析角色：生成报告
    report = call("analysis", {
        "facts": facts
    })

    # 审核角色：检查报告
    review = call("review", {
        "facts": facts,
        "report": report
    })

    # 程序级校验：本实验使用固定可信数据
    valid = (
        facts == [{"id": "S1", "count": 12}]
        and report == {
            "count": 12,
            "sources": ["S1"]
        }
    )

    return {
        "status": (
            "draft"
            if valid and review.get("approved") is True
            else "needs_human"
        ),
        "report": report,
        "trace": trace
    }

class Bad(Mock):
    def call(self, role, data):
        if role == "analysis":
            return {
                "count": 99,
                "sources": ["S1"]
            }

        return super().call(role, data)

if __name__ == "__main__":
    result = run(Mock())

    # 测试1：正常任务
    assert result["status"] == "draft"

    # 测试2：分析结果错误
    assert run(Bad())["status"] == "needs_human"

    # 测试3：调用预算不足
    try:
        run(Mock(), 2)
    except RuntimeError:
        pass
    else:
        raise AssertionError("budget not enforced")

    print(json.dumps(result, ensure_ascii=False))
    print("3 tests passed")
```

[下载完整源码 day47.py](sandbox:/mnt/data/day47.py)

### 8.4 关键代码讲解

**第一处：定义可替换的模型接口。**

```python
class Model(Protocol):
    def call(self, role: str, data: dict) -> dict:
        ...
```

我们将模型调用与工作流执行逻辑分离。

以后可以实现 OpenAIModel、DeepSeekModel 或其他模型适配器，而不必修改整个工作流的结构。

这与传统软件开发中的依赖倒置思想类似。

**第二处：任务交接。**

```python
report = call("analysis", {
    "facts": facts
})
```

研究角色的输出成为分析角色的输入。

实际系统中，还应增加任务编号、Schema 校验、数据来源及权限检查。

**第三处：全局预算控制。**

```python
if len(trace) >= limit:
    raise RuntimeError("budget exhausted")
```

所有角色共享同一个调用预算。

这样即使未来加入动态调度和审核重试，也能够限制整个任务的最大调用次数。

本实验只限制调用次数，真实系统还需要管理 Token、费用、执行时间和工具调用预算。

**第四处：确定性校验。**

```python
valid = (
    facts == [{"id": "S1", "count": 12}]
    and report == {
        "count": 12,
        "sources": ["S1"]
    }
)
```

这里使用固定的可信事实作为测试依据。

即使审核角色返回 `approved=True`，只要报告数据错误，程序也会拒绝将它标记为有效草稿。

生产系统中的可信事实应该来自经过授权的业务系统，而不是硬编码。

### 8.5 启动与测试

执行：

```bash
python day47.py
```

预期输出：

```text
{"status": "draft", "report": {"count": 12, "sources": ["S1"]}, "trace": ["research", "analysis", "review"]}
3 tests passed
```

**本次实际代码运行结果**

3/3 通过

**正常协作测试**
生成有效报告草稿

**错误数据测试**
错误报告转人工处理

**预算限制测试**
拒绝超出预算的第三次调用

### 8.6 交互实验：为什么模型审核不能代替程序校验？

模拟客服报告协作系统

研究角色 · 可信业务数据
12 条工单
证据编号：S1

分析角色 · 报告中的工单数量

- 审核 Agent 认为报告正确

- 启用程序级数据校验

---

****

尝试将报告中的工单数量改成99，然后关闭程序级校验。

你会发现，即使存在审核 Agent，错误数据仍然可能通过审核。这就是为什么企业系统不能将模型之间的相互审核当成可靠的安全边界。

## 九、企业系统到底什么时候需要多 Agent？

| 场景 | 建议优先采用 |
|---|---|
| 简单知识库问答 | 单 Agent 或 RAG |
| 固定步骤的报表生成 | 普通工作流 |
| 文档翻译与校对 | 多角色工作流 |
| 多来源独立市场研究 | 并行工作流或多 Agent |
| 动态任务分解与专家选择 | Supervisor-Worker |
| 跨业务领域的客服处理 | Handoff |
| 涉及资金和审批的业务 | 受控工作流与人工审批 |

多 Agent 架构选型的基本决策路径。

建议先建立单 Agent 或普通工作流的基准版本，然后再通过评测判断多 Agent 是否值得引入。

如果增加三个 Agent 之后，任务成功率没有明显提升，成本和延迟却增加了，那么这种拆分很可能没有产生足够的业务价值。

## 十、每日作业

第47课作业清单

/4

提交作业自查记录

## 十一、课后自测

知识掌握测试

/5 已答

提交并查看答案

## 十二、本节知识总结

本节课最重要的认知是：多 Agent 的价值不在于增加智能体数量，而在于合理拆分决策、上下文、权限和任务职责。

在企业系统中，通常应该先追求可控性和可验证性，再追求更高程度的自主协作。

## 十三、参考学习资料

**[Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)**
Anthropic · 2024年12月19日
理解工作流与 Agent 的区别，以及路由、并行、协调者和评估优化等模式。

---

**[AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation](https://arxiv.org/abs/2308.08155)**
2023年论文
了解基于多智能体对话的应用开发思想。

本次未实时访问上述参考网页，因此将其列为延伸阅读资料。本节实践没有使用变化频繁的第三方 SDK。
