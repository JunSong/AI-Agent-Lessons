---
lesson: 20
week: 3
day: 6
title: "失败重试与终止条件：防止 Agent 失控"
duration: "70 分钟"
license: CC-BY-NC-SA-4.0
---
# 第 20 课：失败重试与终止条件：防止 Agent 失控
累计推送 23.8% · 剩余64课 · 不代表实际学习完成进度

上一节课，我们学习了工具注册中心、Schema 和工具执行层。现在，Agent 已经具备了发现工具、选择工具和执行工具的基础能力。

但距离真正能够在企业中使用，还存在一个非常重要的问题：**如何保证 Agent 在遇到异常时，不会无限运行、重复执行或者产生不可控的成本？**

传统软件的异常处理通常围绕确定性的程序逻辑展开，而 Agent 的执行路径还可能受到模型输出的影响。因此，我们不仅需要处理程序异常，还需要约束模型的决策与整个任务的生命周期。

## 一、学习目标

- 理解失败分类、指数退避、随机抖动、超时和幂等性的原理。
- 掌握 Agent 的最大执行步数、重试次数、时间预算、Token 预算和循环检测机制。
- 使用原生 Python 实现一个具有失败重试和终止保护的 Agent 控制器。

| 学习环节 | 建议时间 |
|---|---|
| 基础理论 | 25 分钟 |
| 企业案例 | 10 分钟 |
| 编码实践 | 25 分钟 |
| 作业与自测 | 10 分钟 |

## 二、为什么 Agent 容易陷入无限循环？

假设我们开发了一个企业知识库 Agent，用户要求它查询公司的最新报销制度。

Agent 调用知识库检索工具，但是知识库服务暂时不可用。模型收到错误信息之后，决定再次调用工具。

第二次依然失败，模型又决定尝试一次。

如果系统没有任何限制，这个过程就可能持续下去。

没有终止保护的 Agent 控制循环

这种问题不一定是模型能力不足造成的。模型可能一直在尝试完成用户的任务，但系统没有告诉它什么时候必须停止，也没有在程序层面强制执行限制。

因此，Agent 系统必须遵循一个重要的设计原则：

**模型可以决定下一步尝试什么，但可信控制层必须决定是否允许继续执行。**

## 三、失败重试的核心原理

### 3.1 并不是所有失败都应该重试

传统开发中，有些开发者会直接捕获所有异常，然后统一重试三次。

对于 Agent 系统，这种做法存在风险。首先应该判断失败的性质。

| 失败类型 | 典型情况 | 处理策略 |
|---|---|---|
| 临时性故障 | HTTP 503、临时网络中断 | 有限重试 |
| 请求限流 | HTTP 429 | 根据限流信息等待后重试 |
| 参数错误 | HTTP 400、Schema 不合法 | 修正参数，不原样重试 |
| 身份认证失败 | HTTP 401 | 检查凭证或刷新认证 |
| 权限不足 | HTTP 403 | 拒绝执行 |
| 业务规则冲突 | 已取消的订单不能发货 | 交由业务逻辑处理 |
| 结果不确定 | 写入请求超时，服务端可能已成功 | 查询执行状态或进行幂等处理 |

这里还需要区分两个不同层面的重试。

**技术性重试**
由程序控制
工具参数正确，但服务暂时不可用，使用相同请求重新尝试。

**决策性重试**
由模型参与
工具选择错误、查询条件不合理，需要根据反馈重新制定行动。

技术性重试不一定需要再次调用模型。这样可以减少 Token 消耗，并且让错误处理更加确定。

决策性重试则可能需要模型重新理解错误信息、修改参数或者更换工具。

### 3.2 什么是指数退避？

假设一个服务因为请求量过大而发生故障，此时大量客户端立即重试，可能进一步加重服务压力。

指数退避（Exponential Backoff）就是让每次重试之间的等待时间逐渐增加。

一种常见计算方式为：

$$
d_n=\min(d_{\max},d_0\times 2^{n-1})
$$

其中，$d_0$是初始等待时间，$d_{\max}$是最大等待时间，$n$是重试序号，从1开始。

上图假设初始等待时间为1秒，最大等待时间为16秒。

指数退避能够降低持续故障期间的请求频率，给下游服务留下恢复时间。

### 3.3 什么是随机抖动？

如果有100个 Agent 同时发生故障，并且都采用完全相同的指数退避策略，那么它们可能同时等待1秒、同时等待2秒，又同时等待4秒。

请求高峰只是被延后，并没有真正分散。

随机抖动（Jitter）通过引入随机等待时间，使客户端的重试请求错开。

例如 Full Jitter 策略：

$$
d'_n\sim U(0,d_n)
$$

表示从0到当前退避上限之间随机选择等待时间。

没有随机抖动

---

加入随机抖动

示意图：横轴表示时间，圆点表示请求。随机抖动有助于分散重试压力。

对于 HTTP 429 等响应，如果服务端提供有效的 `Retry-After` 信息，还应结合该信息决定等待时间，而不是只依赖自己的退避算法。

### 3.4 交互实验：计算重试时间

指数退避计算器
最大重试次数**次**

初始等待时间**秒**

等待时间上限**秒**

单次请求超时**秒**

---

最多请求次数
次

理论最长耗时
秒

累计等待 秒。不考虑随机抖动、提前成功、任务总超时和额外程序开销。

请注意，最大重试次数为3，并不意味着最多请求3次，而是首次请求加上3次重试，共4次请求。

这是工程实践中常见的边界错误。

## 四、为什么重试必须考虑幂等性？

### 4.1 什么是幂等性？

幂等性（Idempotency）指相同操作重复执行时，其预期业务效果与执行一次相同。

例如，查询订单通常不会改变订单状态，因此在满足权限和成本限制的前提下，可以相对安全地重复查询。

但创建工单、支付、退款等操作就不同了。

假设 Agent 调用创建工单接口，服务端已经成功创建工单，但是返回响应时网络中断。

Agent 看到的结果是超时，而不是创建成功。

如果它直接重试，就可能创建第二张相同的工单。

没有幂等保护的写入重试

### 4.2 使用幂等键解决重复写入

我们可以为一次逻辑业务操作生成一个唯一标识，例如：

```text
Idempotency-Key: ticket-task-1001
```

第一次执行时，业务服务保存这个标识和执行结果。

后续重试使用相同的标识，服务端发现该操作已经成功，就直接返回之前的结果，而不是再次创建工单。

**创建工单请求**
携带稳定的 Idempotency-Key

**检查幂等记录**

不存在

执行业务操作
原子保存执行记录

已成功且参数一致

返回已有结果
不重复写入

生产环境还需要处理并发请求、相同幂等键但不同参数、执行中状态以及事务一致性。

特别注意：**幂等键应该由可信程序生成，并在同一次逻辑操作的所有重试中保持稳定，而不是让模型每次重新生成。**

## 五、Agent 的终止条件

重试策略只能解决单次调用失败的问题，不能保证整个 Agent 任务一定能够结束。

因此，我们还需要任务级别的预算控制。

### 5.1 五种核心终止保护

| 保护机制 | 示例配置 | 解决的问题 |
|---|---|---|
| 最大执行步数 | 10步 | 防止控制循环无限执行 |
| 单次工具最大重试 | 3次 | 防止持续调用故障服务 |
| 任务总超时 | 60秒 | 防止任务长期占用资源 |
| Token 预算 | 20,000 Token | 限制模型资源消耗 |
| 重复行为检测 | 连续3次无进展 | 防止模型反复执行无效动作 |

以上数值仅用于教学，不是适用于所有企业场景的默认标准。

另外，生产系统通常还需要支持用户取消、管理员强制终止、租户额度限制和等待人工审批等机制。

### 5.2 终止不等于任务失败

Agent 应该具有明确的结束状态，而不是简单地返回一个布尔值。

教学用任务状态模型。WAITING 是可恢复的暂停状态，并非最终终止状态。

例如，任务因 Token 预算耗尽而停止，但已经成功查询了订单和物流信息。这些中间结果仍然具有价值。

系统可以保存结果并向用户说明哪些工作已经完成、哪些工作尚未完成，而不是丢弃所有信息。

### 5.3 如何检测 Agent 的重复行为？

假设模型连续产生以下工具调用：

```text
search(query="报销制度")
search(query="报销制度")
search(query="报销制度")
```

如果每次返回相同结果，且任务没有取得进展，那么继续执行的价值就很低。

一种简单实现是对工具名称、规范化参数和结果生成指纹，再判断是否连续重复。

但是，仅凭工具名称相同就终止是不合理的。例如分页查询、轮询异步任务状态，都可能需要重复调用同一个工具。

因此，生产环境的循环检测应该结合任务状态变化、结果变化、分页游标和业务进展进行判断。

## 六、企业案例：智能运维 Agent

假设公司需要一个能够自动分析生产故障的运维助手。

用户提出任务：“帮我排查订单服务为什么出现大量 HTTP 500 错误。”

Agent 拥有以下工具：

| 工具 | 用途 | 执行策略 |
|---|---|---|
| query_metrics | 查询监控指标 | 有限重试 |
| search_logs | 检索应用日志 | 有限重试 |
| get_deployment | 查询部署记录 | 有限重试 |
| create_incident | 创建故障工单 | 幂等键保护 |
| restart_service | 重启生产服务 | 严格鉴权及人工审批 |

正常情况下，Agent 查询监控、日志和部署记录，整理故障原因及处理建议。

异常情况下，控制层应该按照下面的流程处理。

```mermaid
flowchart TD
    A[接收故障排查任务] --> B[检查任务预算]
    B --> C{预算是否充足}
    C -->|否| D[保存结果并终止]
    C -->|是| E[模型选择工具]
    E --> F[权限及参数校验]
    F --> G[执行工具]
    G --> H{执行结果}
    H -->|成功| I{任务完成?}
    I -->|是| J[生成故障报告]
    I -->|否| B
    H -->|临时故障| K{允许安全重试?}
    K -->|是| L[退避等待]
    L --> G
    K -->|否| D
    H -->|永久故障| M[记录错误并停止]
```

在这个场景中，Agent 可以自动收集信息和提出故障分析，但不能因为日志中出现某个错误，就擅自重启生产服务。

即使模型认为重启可以解决问题，系统也必须通过可信权限层和人工审批决定是否执行。

## 七、动手实践：实现安全 Agent 控制器

今天不引入任何 Agent 框架，也不需要调用真实模型 API。我们使用 Python 标准库和 Mock 工具模拟任务执行过程。

### 7.1 环境准备

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 外部网络 | 不需要 |
| 真实业务写入 | 无 |

创建项目：

```bash
mkdir day20-agent-controller
cd day20-agent-controller
touch controller.py
touch main.py
touch test_controller.py
```

### 7.2 实现有限重试与预算控制

创建 `controller.py`。

```python
import random
import time
from dataclasses import dataclass
from typing import Callable

class TransientError(Exception):
    """可重试的临时故障。"""

class PermanentError(Exception):
    """不可原样重试的故障。"""

class BudgetExceeded(Exception):
    """任务预算耗尽。"""

@dataclass
class Budget:
    max_steps: int = 10
    max_tokens: int = 20000
    timeout_seconds: float = 30

    steps: int = 0
    tokens: int = 0
    started_at: float = 0

    def __post_init__(self):
        self.started_at = time.monotonic()

    def remaining_time(self):
        return self.timeout_seconds - (
            time.monotonic() - self.started_at
        )

    def check(self):
        if self.remaining_time() <= 0:
            raise BudgetExceeded("TIME_LIMIT")

    def consume(self, tokens: int = 0):
        self.check()

        if tokens < 0:
            raise ValueError("INVALID_TOKEN_COUNT")

        if self.steps >= self.max_steps:
            raise BudgetExceeded("STEP_LIMIT")

        if self.tokens + tokens > self.max_tokens:
            raise BudgetExceeded("TOKEN_LIMIT")

        self.steps += 1
        self.tokens += tokens

def execute_with_retry(
    tool: Callable,
    budget: Budget,
    *,
    max_retries: int = 3,
    base_delay: float = 0.1,
    max_delay: float = 2.0,
    retry_safe: bool = False,
    jitter: bool = True,
):
    if max_retries < 0:
        raise ValueError("INVALID_RETRY_COUNT")

    if base_delay < 0 or max_delay < 0:
        raise ValueError("INVALID_DELAY")

    for attempt in range(max_retries + 1):
        budget.check()

        try:
            result = tool()
            budget.check()
            return result

        except TransientError:
            if not retry_safe:
                raise

            if attempt >= max_retries:
                raise

            delay = min(
                max_delay,
                base_delay * 2 ** attempt
            )

            if jitter:
                delay = random.uniform(0, delay)

            if delay >= budget.remaining_time():
                raise BudgetExceeded("TIME_LIMIT")

            print(
                f"retry={attempt + 1}, "
                f"delay={delay:.3f}s"
            )

            time.sleep(delay)

class LoopGuard:
    def __init__(self, max_repeat: int = 3):
        if max_repeat < 1:
            raise ValueError("INVALID_REPEAT_LIMIT")

        self.max_repeat = max_repeat
        self.last_signature = None
        self.repeat_count = 0

    def observe(self, signature: str):
        if signature == self.last_signature:
            self.repeat_count += 1
        else:
            self.last_signature = signature
            self.repeat_count = 1

        if self.repeat_count >= self.max_repeat:
            raise BudgetExceeded("LOOP_DETECTED")
```

这段代码实现了三个独立的组件。

`Budget` 管理整个任务的时间、执行步数和模拟 Token 消耗。

`execute_with_retry()` 管理单次工具调用的重试。默认情况下不允许自动重试，只有明确声明 `retry_safe=True` 才会对临时异常进行重试。

`LoopGuard` 用于检测连续出现的相同执行结果。

这里有两个重要的工程限制：

第一，`budget.check()` 不能强制中断一个已经阻塞的同步函数。真实 HTTP 请求还必须配置连接和读取超时，并结合可取消的执行机制。

第二，`consume()` 中的 Token 数量在本课是模拟数据。生产环境需要在模型调用前进行预算预留，并在调用后根据实际 usage 数据结算，不能依赖模型自行报告消耗。

### 7.3 模拟一个会发生故障的工具

创建 `main.py`。

```python
from controller import (
    Budget,
    BudgetExceeded,
    TransientError,
    PermanentError,
    LoopGuard,
    execute_with_retry,
)

class MockKnowledgeBase:
    def __init__(self):
        self.calls = 0

    def search(self):
        self.calls += 1

        if self.calls <= 2:
            raise TransientError(
                "Knowledge base unavailable"
            )

        return {
            "document": "员工报销制度",
            "content": "报销申请需经主管审批。"
        }

def run_agent():
    budget = Budget(
        max_steps=5,
        max_tokens=2000,
        timeout_seconds=10
    )

    guard = LoopGuard(max_repeat=3)
    kb = MockKnowledgeBase()

    try:
        # 模拟一次模型决策的资源消耗
        budget.consume(tokens=300)

        result = execute_with_retry(
            kb.search,
            budget,
            max_retries=3,
            retry_safe=True
        )

        guard.observe(str(result))

        return {
            "status": "SUCCESS",
            "result": result,
            "tool_calls": kb.calls,
            "steps": budget.steps,
            "tokens": budget.tokens
        }

    except BudgetExceeded as exc:
        return {
            "status": "LIMITED",
            "reason": str(exc)
        }

    except (TransientError, PermanentError) as exc:
        return {
            "status": "FAILED",
            "reason": str(exc)
        }

if __name__ == "__main__":
    print(run_agent())
```

运行程序：

```bash
python3 main.py
```

预期输出类似：

```text
retry=1, delay=0.063s
retry=2, delay=0.154s
{
  'status': 'SUCCESS',
  'result': {
    'document': '员工报销制度',
    'content': '报销申请需经主管审批。'
  },
  'tool_calls': 3,
  'steps': 1,
  'tokens': 300
}
```

由于使用了随机抖动，每次运行的等待时间可能不同。

注意这个例子中，模型决策只发生了一次，但工具执行了三次。技术性重试没有额外调用模型。

这也是为什么我们需要分别统计模型调用次数、Agent 执行步数和工具请求次数。

本示例只实现了一轮模拟决策，并不是完整的多轮 Agent。下一课的项目会进一步整合控制循环。

### 7.4 编写单元测试

创建 `test_controller.py`。

```python
import unittest

from controller import (
    Budget,
    BudgetExceeded,
    TransientError,
    PermanentError,
    LoopGuard,
    execute_with_retry,
)

class ControllerTest(unittest.TestCase):

    def test_transient_recovery(self):
        calls = []

        def tool():
            calls.append(1)

            if len(calls) < 3:
                raise TransientError("temporary")

            return "ok"

        result = execute_with_retry(
            tool,
            Budget(),
            retry_safe=True,
            base_delay=0
        )

        self.assertEqual(result, "ok")
        self.assertEqual(len(calls), 3)

    def test_retry_limit(self):
        calls = []

        def tool():
            calls.append(1)
            raise TransientError("temporary")

        with self.assertRaises(TransientError):
            execute_with_retry(
                tool,
                Budget(),
                max_retries=2,
                retry_safe=True,
                base_delay=0
            )

        self.assertEqual(len(calls), 3)

    def test_permanent_error(self):
        calls = []

        def tool():
            calls.append(1)
            raise PermanentError("invalid")

        with self.assertRaises(PermanentError):
            execute_with_retry(
                tool,
                Budget(),
                retry_safe=True
            )

        self.assertEqual(len(calls), 1)

    def test_unsafe_operation(self):
        calls = []

        def tool():
            calls.append(1)
            raise TransientError("unknown result")

        with self.assertRaises(TransientError):
            execute_with_retry(tool, Budget())

        self.assertEqual(len(calls), 1)

    def test_step_limit(self):
        budget = Budget(max_steps=2)

        budget.consume()
        budget.consume()

        with self.assertRaisesRegex(
            BudgetExceeded, "STEP_LIMIT"
        ):
            budget.consume()

    def test_token_limit(self):
        budget = Budget(max_tokens=100)

        budget.consume(60)

        with self.assertRaisesRegex(
            BudgetExceeded, "TOKEN_LIMIT"
        ):
            budget.consume(50)

        self.assertEqual(budget.tokens, 60)

    def test_time_limit(self):
        budget = Budget(timeout_seconds=0)

        with self.assertRaisesRegex(
            BudgetExceeded, "TIME_LIMIT"
        ):
            budget.check()

    def test_loop_detection(self):
        guard = LoopGuard(max_repeat=3)

        guard.observe("same")
        guard.observe("same")

        with self.assertRaisesRegex(
            BudgetExceeded, "LOOP_DETECTED"
        ):
            guard.observe("same")

    def test_loop_progress(self):
        guard = LoopGuard(max_repeat=3)

        for signature in ["A", "A", "B", "B"]:
            guard.observe(signature)

if __name__ == "__main__":
    unittest.main()
```

执行测试：

```bash
python3 -m unittest -v
```

预期结果：

```text
Ran 9 tests

OK
```

本次未实际执行上述源码，因此这是预期测试结果，不是已经通过的测试报告。

## 八、进一步理解：企业级 Agent 的保护架构

将今天的知识与之前学习的状态机、工具注册中心、模型调用结合起来，可以得到下面的系统架构。

具有安全保护的 Agent Runtime

**用户 / 企业业务系统**

Agent Controller

任务状态机

最大执行步数

Token 预算

任务时间预算

重复行为检测

取消与终止

**LLM Adapter**
模型决策

**Tool Registry**
工具发现

Tool Executor

参数校验

权限控制

请求超时

有限重试

幂等保护

人工审批

业务 API

数据库

外部工具

---

**横向保障：日志 · Trace · 审计 · 指标监控**

这里需要特别关注多层重试叠加的问题。

例如模型 SDK 最多请求3次，Agent 执行层最多请求3次，API 网关又最多请求3次。在特定的嵌套重试结构下，一次逻辑操作可能产生27次底层请求。

所以企业系统不能让每一层都独立、无协调地进行重试，而应该建立明确的重试责任边界，并共享整体任务预算。

## 九、每日作业与验收标准

Day20 作业验收清单

/8

复制作业记录

今天的作业不仅要验证正常情况，还要验证故障情况下系统能否安全退出。提交源码和测试结果之后，再进行正式批改。

## 十、课后自测

提交自测

## 十一、本课知识总结

可靠的 Agent 执行机制

**故障恢复**

失败分类

指数退避

随机抖动

**执行安全**

幂等性

请求超时

权限审批

**终止保护**

任务预算

循环检测

主动取消

学习完今天的课程，你应该逐渐认识到，Agent 开发并不是简单地把大模型、Prompt 和工具拼接起来。

一个 Agent 能完成任务，只能说明它具备一定的功能；一个 Agent 能够在失败时安全停止、保留状态、控制成本，并且避免重复产生业务副作用，才具备进一步走向企业生产环境的基础。

## 十二、参考资料

本课使用稳定的 Python 标准库，不涉及特定模型供应商的 SDK 版本。

以下为相关原理的权威参考资料入口，本次未进行在线版本核验。

| 参考资料 | 主要内容 |
|---|---|
| [AWS：Exponential Backoff and Jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/) | 指数退避与随机抖动 |
| [AWS Builders' Library](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) | 超时、重试与服务稳定性 |
| [RFC 9110：HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html) | HTTP 幂等语义与 Retry-After |
| [Python 3.11 time](https://docs.python.org/3.11/library/time.html) | 单调时钟与时间控制 |
| [Python 3.11 unittest](https://docs.python.org/3.11/library/unittest.html) | 单元测试 |

## 参考答案

| 题号 | 答案 | 知识点 |
|---|---|---|
| 1 | C | 首次请求与重试次数的区别 |
| 2 | C | 写入操作的幂等性 |
| 3 | B | 随机抖动与请求压力 |
| 4 | B | 超时与取消机制 |
| 5 | D | 可信控制层的最终控制权 |
