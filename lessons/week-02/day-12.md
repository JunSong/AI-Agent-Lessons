---
lesson: 12
week: 2
day: 5
title: "流式响应与错误处理"
license: CC-BY-NC-SA-4.0
---
# 第 12 课：流式响应与错误处理
学习时间
**75 分钟**

学习难度
**基础进阶**

实践项目
**可靠的流式模型客户端**

上一课，我们实现了 Tool Calling Runtime，让大模型能够通过受控的工具执行器访问外部系统。

但是，如果模型响应需要等待几十秒怎么办？如果生成到一半网络断开怎么办？如果模型服务限流，而 Agent 正在执行一项重要的企业任务，又该怎么办？

这些问题看似属于普通的软件工程范畴，但在 AI Agent 系统中，由于模型输出的不确定性、多轮调用以及工具操作的副作用，处理起来会更加复杂。

今天，我们学习如何让一个 AI 应用从“能够运行”逐渐走向“可靠运行”。

## 一、学习目标

- 理解 Streaming、SSE、增量响应、首 Token 延迟以及工具参数流的工作原理。
- 掌握超时控制、异常分类、指数退避、重试边界和幂等性的设计原则。
- 使用 Python 实现一个支持流式输出、故障模拟、有限重试和完整性检查的模型客户端。

## 二、为什么大模型需要流式响应？

### 2.1 传统 HTTP 请求与大模型请求

在传统企业软件中，一个查询接口可能只需要几十毫秒就能返回完整的 JSON 数据。

而大模型不同。以自回归语言模型为例，模型通常需要根据已有上下文逐步生成后续 Token。

假设某次请求具有以下性能参数：

| 指标 | 示例值 |
|---|---|
| 首 Token 延迟 | 800ms |
| 输出速度 | 40 Token/s |
| 输出长度 | 800 Token |
| 总生成时间 | 约 20.8 秒 |

如果采用普通的非流式响应，用户可能需要等待约 20 秒才能看到回答。

如果采用流式响应，用户可能在约 800ms 后就开始看到生成内容。

流式响应主要缩短用户感知到的等待时间，不代表模型本身的生成速度一定变快。

### 2.2 三个重要的性能指标

| 指标 | 英文 | 含义 |
|---|---|---|
| 首 Token 延迟 | TTFT | 发出请求到收到首个输出 Token 的时间 |
| 每 Token 时间 | TPOT | 首 Token 之后平均生成一个 Token 的时间 |
| 端到端延迟 | E2E Latency | 从请求开始到完整响应结束的时间 |

对于聊天应用，TTFT 会明显影响交互体验。

对于后台自动生成报表的任务，端到端延迟和吞吐量可能更加重要。

对于企业 Agent，还需要关注工具执行耗时、模型调用次数、任务成功率等指标。

### 2.3 交互实验：感受流式响应的价值

输出长度

**Token**

生成速度

**Token/s**

首 Token 延迟

**ms**

---

非流式：开始看到内容
s

流式：开始看到内容
s

非流式等待时间

流式首内容等待时间

理想化估算，不包含额外网络传输、排队及客户端缓冲时间。

## 三、Streaming 的底层原理

### 3.1 普通响应与增量响应

普通响应一次性返回完整内容：

```json
{
  "content": "您的工单目前正在处理中。"
}
```

流式响应则可能分多次传递增量内容：

```json
{"delta": "您的"}
{"delta": "工单"}
{"delta": "目前"}
{"delta": "正在"}
{"delta": "处理中。"}
```

客户端负责将这些增量拼接起来。

```python
answer = ""

for chunk in stream:
    answer += chunk["delta"]
    print(chunk["delta"], end="", flush=True)
```

这里需要区分三个概念：

- Token：模型处理和生成的基本单位。
- Chunk：传输层或 SDK 交付的一段数据。
- Event：应用协议中具有明确语义的一条事件。

三者不一定一一对应。一个事件可能包含多个 Token，也可能不包含任何文本，例如工具调用完成事件。

### 3.2 SSE 是什么？

SSE 全称为 Server-Sent Events，即服务器发送事件。

它是一种基于 HTTP 的服务端向客户端持续发送事件的机制，许多大模型 API 使用 SSE 作为流式响应的传输格式。

典型的 SSE 响应内容如下：

```text
event: text_delta
data: {"text":"您的"}

event: text_delta
data: {"text":"工单"}

event: completed
data: {"status":"completed"}
```

SSE 使用空行作为事件边界。一个事件可以包含多行 `data:` 字段。

以上事件名称是教学示例，并非某个模型厂商的原生协议。

### 3.3 SSE、WebSocket 和普通 HTTP 的区别

| 特性 | 普通 HTTP | SSE | WebSocket |
|---|---|---|---|
| 通信方式 | 请求与响应 | 服务端持续推送 | 双向通信 |
| 实时增量输出 | 可通过流式 HTTP 实现 | 支持 | 支持 |
| 协议复杂度 | 较低 | 较低 | 相对较高 |
| 典型场景 | REST API | AI 文本生成 | 实时语音、多人交互 |
| 消息方向 | 请求后响应 | 单向事件流 | 双向消息 |

普通的 AI 聊天应用并不一定需要 WebSocket。对于用户发出一次请求、服务端持续生成文本的场景，SSE 通常就能满足需求。

## 四、工具调用也可以流式传输

上一课，我们学习了 Tool Calling。

模型返回的工具参数，在流式模式下也可能被拆成多个增量事件。

例如，完整参数是：

```json
{"ticket_id":"IT-1001"}
```

模型服务可能分三次返回：

```text
{"ticket_
id":"IT-
1001"}
```

单独解析任何一个不完整的片段，都可能产生 JSON 解析异常。

正确做法是先累积参数，等待工具参数完成事件，再进行完整解析和校验。

**工具参数流式拼接实验**

---

当前参数缓冲区

尚未收到参数完成事件，禁止执行工具

重新开始

这里有一个非常重要的原则：

**即使当前缓冲区已经能够解析为合法 JSON，也不能仅凭这一点认定工具调用已经结束。**

应该以对应协议规定的完成事件为准。

当存在多个并行工具调用时，还需要根据调用 ID 或协议定义的索引分别维护参数缓冲区。

## 五、大模型应用为什么容易出现异常？

大模型应用不仅依赖自身代码，还依赖模型服务、网络、工具服务、数据库等多个组件。

一次 Agent 请求可能经过多个独立的故障域。

### 5.1 常见 HTTP 错误分类

| 状态码 | 常见原因 | 默认处理策略 |
|---|---|---|
| 400 | 请求参数错误 | 修正参数，不盲目重试 |
| 401 | API Key 无效 | 检查认证信息 |
| 403 | 权限不足 | 检查权限配置 |
| 404 | 模型或资源不存在 | 检查资源配置 |
| 408 | 请求超时 | 根据执行状态决定是否重试 |
| 429 | 限流或额度不足 | 区分限流与额度耗尽 |
| 500 | 服务内部错误 | 有限重试 |
| 502 | 上游网关错误 | 有限重试 |
| 503 | 服务暂时不可用 | 有限重试 |
| 504 | 网关超时 | 检查执行状态后处理 |

不能简单地认为所有 429 或 5xx 错误都应该重试。

例如，429 如果是因为账户余额耗尽，那么重复请求通常没有意义。

同样，HTTP 504 并不一定代表上游业务操作没有执行成功。

## 六、超时机制

### 6.1 为什么不能只设置一个 Timeout？

假设你给模型请求设置了 30 秒超时。

如果模型已经开始输出，并且每秒都在返回内容，但是完整回答需要 60 秒，那么是否应该在第 30 秒强行终止？

这取决于你的超时类型和业务要求。

| 超时类型 | 控制对象 |
|---|---|
| Connect Timeout | 建立网络连接的时间 |
| First Event Timeout | 等待首个有效事件的时间 |
| Read / Idle Timeout | 等待后续数据的时间 |
| Total Timeout | 整个请求的总耗时 |
| Tool Timeout | 单次工具执行的耗时 |
| Task Deadline | 整个 Agent 任务的时间预算 |

在 Agent 系统中，还应建立整个任务的 Deadline，避免每个子步骤都在各自允许的时间内运行，但所有步骤加起来远远超过业务允许的时间。

## 七、重试与指数退避

### 7.1 为什么不能立即重试？

假设有 1000 个客户端同时请求模型服务，而模型服务因为负载过高返回 429。

如果所有客户端立即重试，就可能形成新一轮流量高峰。

这就是常见的重试风暴问题。

指数退避的基本形式是：

$$
d_n=\min(d_{\max},d_0\times2^n)
$$

其中：

- $d_0$：初始等待时间。
- $n$：重试序号，从 0 开始。
- $d_{\max}$：等待时间上限。

为了避免大量客户端同时重试，还可以加入随机抖动（Jitter）。

例如 Full Jitter 策略：

$$
wait_n\sim U(0,d_n)
$$

即在 0 到当前退避上限之间随机选择等待时间。

**指数退避模拟器**

初始等待

**s**

最大重试次数

**次**

单次退避上限

**s**

---

---

最大累计退避时间
s

Full Jitter 期望等待
s

不包含每次实际请求的耗时。最大重试次数为 5 时，总请求次数最多为 6。

如果服务端提供有效的 `Retry-After` 信息，客户端还应将其纳入重试决策，并检查是否会超过整个任务的时间预算。

## 八、为什么 Agent 不能盲目重试？

这是本节课最重要的知识点之一。

假设用户要求 Agent 创建一张报销审批单。

Agent 调用企业审批 API，服务端成功创建审批单，但是在返回结果时网络断开。

客户端看到的是超时异常，但真实业务操作可能已经成功。

```mermaid
sequenceDiagram
    participant A as Agent
    participant S as 审批系统
    participant D as 数据库
    A->>S: 创建审批单
    S->>D: 保存审批单
    D-->>S: 保存成功
    S--xA: 响应传输失败
    Note over A: Agent只知道请求超时
    A->>S: 盲目重试创建审批单
    S->>D: 再次保存
    Note over D: 可能产生重复审批单
```

### 8.1 什么是幂等性？

幂等性（Idempotency）是指重复执行同一个逻辑操作，其预期业务效果与执行一次相同。

例如，将某个工单的状态设置为“已关闭”，在不考虑额外副作用时，重复设置通常不会改变最终状态。

但是创建订单、增加余额、发送邮件等操作，重复执行可能产生新的业务效果。

| 工具操作 | 重试风险 |
|---|---|
| 查询工单 | 通常较低 |
| 查询天气 | 通常较低 |
| 执行纯计算 | 通常较低 |
| 创建订单 | 可能重复创建 |
| 发送邮件 | 可能重复发送 |
| 转账付款 | 可能重复扣款 |
| 创建审批 | 可能重复提交 |

### 8.2 幂等键如何解决问题？

客户端在第一次提交业务操作时生成一个稳定的操作标识：

```json
{
  "employee_id": "E1001",
  "amount": 500,
  "idempotency_key": "expense-request-001"
}
```

如果请求超时，再次提交时使用相同的幂等键。

服务端通过持久化记录、唯一约束和事务等机制，识别这是否是已经处理过的业务操作。

需要注意，客户端生成一个幂等键并不意味着已经实现幂等性。服务端必须真正支持它。

上一课学习的 `call_id` 主要用于关联模型工具请求与执行结果，并不天然等于跨请求的业务幂等键。

## 九、企业案例：智能客服流式助手

假设我们正在开发一个企业内部客服助手。

员工提出问题：

> 我的 VPN 无法连接，请告诉我如何处理，并查询之前提交的工单。

系统需要完成三个阶段：

| 阶段 | 执行内容 | 失败处理 |
|---|---|---|
| 1 | 查询工单 | 只读查询可有限重试 |
| 2 | 查询知识库 | 超时后可降级或提示资料不可用 |
| 3 | 生成解决建议 | 流式输出，异常时标记回答未完成 |

助手可以查询员工有权访问的工单和知识库，并根据查询结果生成建议。

助手不能在没有授权的情况下修改工单、重置账号密码或执行服务器命令，也不能在查询失败时编造工单状态。

### 9.1 流式响应中断后的正确处理

假设模型已经输出：

```text
您的 VPN 工单目前正在处理中。
建议您首先检查网络连接，然后……
```

此时连接断开。

如果客户端自动重新调用模型，并把新的输出直接追加到旧回答后面，就可能出现重复文本、内容矛盾或者错误拼接。

**异常处理决策实验**

- 模型尚未输出，发生临时限流

- 已经输出部分文本，网络断开

- API Key 无效

- 创建审批单后，响应超时

- 账户额度已经耗尽

---

**停止重试并提示额度问题**

等待额度恢复或使用经过授权的替代模型。

## 十、动手实践：实现可靠的流式模型客户端

今天仍然不使用复杂框架。我们先通过 Python 标准库理解流式处理和错误恢复的核心机制。

### 10.1 项目结构

```text
ai-agent-course/
└── day12/
    ├── mock_provider.py
    ├── streaming_client.py
    └── test_streaming.py
```

环境要求：Python 3.11+，无第三方依赖，无需 API Key。

```bash
mkdir -p ai-agent-course/day12
cd ai-agent-course/day12
python3 --version
```

### 10.2 实现可模拟故障的模型服务

创建 `mock_provider.py`：

```python
import time

class ProviderError(Exception):
    def __init__(self, code, retryable=False):
        super().__init__(code)
        self.code = code
        self.retryable = retryable

class MockProvider:

    def __init__(self, scenario="normal", delay=0.05):
        self.scenario = scenario
        self.delay = delay
        self.attempts = 0

    def stream(self, prompt):
        self.attempts += 1

        if self.scenario == "auth":
            raise ProviderError("UNAUTHORIZED")

        if self.scenario == "quota":
            raise ProviderError("QUOTA_EXCEEDED")

        if self.scenario == "always_busy":
            raise ProviderError("RATE_LIMIT", True)

        if (
            self.scenario == "rate_limit"
            and self.attempts == 1
        ):
            raise ProviderError("RATE_LIMIT", True)

        parts = [
            "您的工单",
            "目前正在",
            "处理中。",
            "请耐心等待。",
        ]

        for index, part in enumerate(parts):
            time.sleep(self.delay)

            yield {
                "type": "text_delta",
                "delta": part,
            }

            if (
                self.scenario == "disconnect"
                and index == 1
            ):
                raise ProviderError(
                    "CONNECTION_LOST", True
                )

        if self.scenario != "missing_done":
            yield {"type": "completed"}
```

这个 Mock Provider 支持以下故障模拟：

| 模式 | 行为 |
|---|---|
| normal | 正常流式输出 |
| rate_limit | 第一次请求限流 |
| always_busy | 每次请求均限流 |
| auth | 认证失败 |
| quota | 额度耗尽 |
| disconnect | 输出部分文本后断开 |
| missing_done | 流结束但缺少完成事件 |

它不是真实大模型，也不理解传入的 Prompt，而是专门用于验证客户端行为的测试替身。

### 10.3 实现重试策略与流式客户端

创建 `streaming_client.py`：

```python
import random
import time
from dataclasses import dataclass

from mock_provider import ProviderError

@dataclass(frozen=True)
class RetryPolicy:
    max_retries: int = 3
    base_delay: float = 0.5
    max_delay: float = 8.0
    total_timeout: float = 30.0

    def delay(self, retry_index):
        upper = min(
            self.max_delay,
            self.base_delay * 2 ** retry_index,
        )
        return random.uniform(0, upper)

def consume(
    provider,
    prompt,
    policy=None,
    on_delta=None,
    sleep=time.sleep,
):
    policy = policy or RetryPolicy()
    on_delta = on_delta or (lambda text: None)

    started = time.monotonic()
    deadline = started + policy.total_timeout

    trace = []
    attempts = 0

    def result(status, text="", error=None):
        return {
            "status": status,
            "text": text,
            "error": error,
            "attempts": attempts,
            "trace": trace,
        }

    for index in range(policy.max_retries + 1):
        if time.monotonic() >= deadline:
            return result(
                "failed",
                error="DEADLINE_EXCEEDED",
            )

        attempts += 1
        parts = []
        completed = False
        stream = None

        try:
            stream = provider.stream(prompt)

            for event in stream:
                if time.monotonic() >= deadline:
                    raise ProviderError(
                        "DEADLINE_EXCEEDED"
                    )

                event_type = event["type"]

                if event_type == "text_delta":
                    text = event["delta"]
                    parts.append(text)
                    on_delta(text)

                elif event_type == "completed":
                    completed = True
                    break

                else:
                    raise ProviderError(
                        "INVALID_EVENT"
                    )

            if not completed:
                raise ProviderError(
                    "INCOMPLETE_STREAM", True
                )

            trace.append({
                "attempt": attempts,
                "status": "completed",
            })

            return result(
                "completed",
                "".join(parts),
            )

        except ProviderError as exc:
            partial = "".join(parts)

            trace.append({
                "attempt": attempts,
                "status": "failed",
                "error": exc.code,
            })

            if partial:
                return result(
                    "incomplete",
                    partial,
                    exc.code,
                )

            if (
                not exc.retryable
                or index >= policy.max_retries
            ):
                return result(
                    "failed",
                    error=exc.code,
                )

            delay = policy.delay(index)

            if time.monotonic() + delay >= deadline:
                return result(
                    "failed",
                    error="DEADLINE_EXCEEDED",
                )

            sleep(delay)

        finally:
            if stream is not None:
                stream.close()

    return result(
        "failed",
        error="RETRY_LIMIT",
    )
```

### 10.4 理解核心代码

这里有五个重要设计。

**第一，有限重试。** `max_retries=3` 表示第一次请求失败后最多再尝试三次，而不是无限循环。

**第二，使用单调时钟。** `time.monotonic()` 适合测量持续时间，不会因为系统时间调整而产生普通墙上时钟的跳变问题。

**第三，区分完整与部分响应。** 已经输出文本后发生异常，返回 `incomplete`，而不是直接重新生成并拼接。

**第四，显式完成事件。** 连接结束并不代表业务响应一定完整，因此必须检查 `completed`。

**第五，关闭生成器。** 使用 `finally` 清理流对象，为后续接入真实网络客户端建立资源管理意识。

不过，这里的 Deadline 检查只能在程序获得控制权时执行。如果真实网络读取永久阻塞，单靠这段代码无法及时中断读取，还需要 HTTP 客户端的网络超时和取消机制。

### 10.5 添加命令行入口

在 `streaming_client.py` 末尾添加：

```python
if __name__ == "__main__":
    import argparse
    import json

    from mock_provider import MockProvider

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--scenario",
        default="normal",
    )

    args = parser.parse_args()

    provider = MockProvider(args.scenario)

    response = consume(
        provider,
        "查询我的工单",
        on_delta=lambda text: print(
            text,
            end="",
            flush=True,
        ),
    )

    print("\n\n执行结果：")

    print(json.dumps(
        response,
        ensure_ascii=False,
        indent=2,
    ))
```

启动正常模式：

```bash
python3 streaming_client.py --scenario normal
```

预期结果：

```json
{
  "status": "completed",
  "text": "您的工单目前正在处理中。请耐心等待。",
  "error": null,
  "attempts": 1,
  "trace": [
    {
      "attempt": 1,
      "status": "completed"
    }
  ]
}
```

模拟限流：

```bash
python3 streaming_client.py --scenario rate_limit
```

预期第一次请求失败，第二次请求成功。

模拟流式中断：

```bash
python3 streaming_client.py --scenario disconnect
```

预期结果：

```json
{
  "status": "incomplete",
  "text": "您的工单目前正在",
  "error": "CONNECTION_LOST",
  "attempts": 1,
  "trace": [
    {
      "attempt": 1,
      "status": "failed",
      "error": "CONNECTION_LOST"
    }
  ]
}
```

这说明程序没有丢弃部分输出，也没有盲目重新生成。

## 十一、自动化测试

创建 `test_streaming.py`：

```python
import unittest

from mock_provider import MockProvider
from streaming_client import consume, RetryPolicy

class StreamingTests(unittest.TestCase):

    def execute(self, scenario):
        provider = MockProvider(
            scenario,
            delay=0,
        )

        return consume(
            provider,
            "查询工单",
            policy=RetryPolicy(max_retries=2),
            sleep=lambda _: None,
        )

    def test_normal(self):
        result = self.execute("normal")
        self.assertEqual(
            result["status"], "completed"
        )
        self.assertEqual(result["attempts"], 1)

    def test_rate_limit(self):
        result = self.execute("rate_limit")
        self.assertEqual(
            result["status"], "completed"
        )
        self.assertEqual(result["attempts"], 2)

    def test_retry_limit(self):
        result = self.execute("always_busy")
        self.assertEqual(
            result["status"], "failed"
        )
        self.assertEqual(result["attempts"], 3)

    def test_auth_failure(self):
        result = self.execute("auth")
        self.assertEqual(result["attempts"], 1)
        self.assertEqual(
            result["error"], "UNAUTHORIZED"
        )

    def test_quota_failure(self):
        result = self.execute("quota")
        self.assertEqual(result["attempts"], 1)
        self.assertEqual(
            result["error"], "QUOTA_EXCEEDED"
        )

    def test_partial_stream(self):
        result = self.execute("disconnect")
        self.assertEqual(
            result["status"], "incomplete"
        )
        self.assertEqual(result["attempts"], 1)
        self.assertTrue(result["text"])

    def test_missing_done(self):
        result = self.execute("missing_done")
        self.assertEqual(
            result["status"], "incomplete"
        )
        self.assertEqual(
            result["error"], "INCOMPLETE_STREAM"
        )

    def test_deadline(self):
        result = consume(
            MockProvider(delay=0),
            "查询工单",
            policy=RetryPolicy(total_timeout=0),
        )
        self.assertEqual(result["attempts"], 0)
        self.assertEqual(
            result["error"], "DEADLINE_EXCEEDED"
        )

if __name__ == "__main__":
    unittest.main()
```

执行测试：

```bash
python3 -m unittest -v
```

预期结果：

```text
Ran 8 tests

OK
```

本次未实际执行上述源码，因此这里提供的是预期测试结果，而非已经验证通过的测试报告。

## 十二、扩展实践：实现流式工具参数缓冲区

将上一课的 Tool Calling 与今天的 Streaming 结合起来。

```python
import json

class ToolArgumentBuffer:

    def __init__(self):
        self.buffers = {}
        self.finished = set()

    def append(self, call_id, delta):
        if call_id in self.finished:
            raise ValueError("CALL_ALREADY_FINISHED")

        self.buffers.setdefault(
            call_id, []
        ).append(delta)

    def finish(self, call_id):
        if call_id in self.finished:
            raise ValueError("DUPLICATE_COMPLETION")

        if call_id not in self.buffers:
            raise ValueError("UNKNOWN_CALL")

        raw = "".join(self.buffers.pop(call_id))
        self.finished.add(call_id)

        args = json.loads(raw)

        if not isinstance(args, dict):
            raise ValueError("INVALID_ARGUMENTS")

        return args
```

测试：

```python
buffer = ToolArgumentBuffer()

buffer.append("call_001", '{"ticket_')
buffer.append("call_002", '{"a":12,')
buffer.append("call_001", 'id":"IT-1001"}')
buffer.append("call_002", '"b":3,"op":"*"}')

print(buffer.finish("call_001"))
print(buffer.finish("call_002"))
```

预期输出：

```text
{'ticket_id': 'IT-1001'}
{'a': 12, 'b': 3, 'op': '*'}
```

这段代码解决了多个工具参数流交错传输时的基本拼接问题。

但参数拼接完成后，仍然需要交给上一课的工具执行器进行 Schema 校验、业务校验和权限检查。

生产环境还需要限制缓冲区大小、并发调用数量、等待时间，并处理异常事件和资源释放。

## 十三、企业级模型网关中的错误处理

结合你此前研究的大模型网关，可以进一步理解今天这些机制应该放在哪一层。

### 13.1 避免多层重试放大

假设 Agent 层、模型客户端层和模型网关层都设置了最多重试三次。

每一层最多执行四次，那么在某些持续故障场景下，最坏情况可能产生：

$$
4\times4\times4=64
$$

次上游模型请求。

**多层重试放大模拟器**

---

理论最坏情况下的上游请求次数
次
假设每层均耗尽重试次数，并且没有共享预算或提前终止机制。

因此，企业架构设计中应该明确哪一层负责哪一种重试，并建立统一的时间和成本预算。

### 13.2 流式响应与 Token 计费

对于按 Token 计费的模型网关，还需要考虑以下场景：

| 场景 | 需要解决的问题 |
|---|---|
| 用户主动取消 | 上游是否已经停止生成 |
| 网络中断 | 是否还能获得实际用量 |
| 模型重试 | 多次推理是否分别产生费用 |
| 流式响应未完成 | 是否缺少最终 usage 信息 |
| 模型切换 | 如何关联不同模型的消耗记录 |
| 客户端重复请求 | 如何避免内部重复记账 |

不能因为客户端没有收到完整回答，就直接认为本次模型调用没有产生费用。

也不能简单地将用户可见文本的 Token 数量视为模型服务的最终计费用量。输入 Token、隐藏推理 Token、缓存计费规则等，都可能影响实际成本。

这也是模型网关需要将逻辑任务、模型调用尝试和实际用量记录区分开的原因。

## 十四、课后作业

**必做作业**

/5

### 选做作业

使用 SQLite 实现一个支持幂等键的模拟审批创建服务。

要求将幂等键设置为唯一约束，并保证同一逻辑操作重复提交时不会创建多条审批记录。相同幂等键对应不同业务参数时，应拒绝请求。

验收标准：模拟服务端创建成功但响应丢失，客户端再次提交相同请求，数据库最终只有一条审批记录。

## 十五、知识自测

提交并查看答案

## 十六、本课知识结构图

## 十七、参考资料

以下为本课相关的官方规范和技术资料。它们可用于进一步学习，但本次没有重新在线核验其最新版本。

| 资料 | 阅读重点 |
|---|---|
| [OpenAI Streaming API 文档](https://platform.openai.com/docs/guides/streaming-responses) | 模型流式事件 |
| [OpenAI Error Codes](https://platform.openai.com/docs/guides/error-codes) | 模型 API 异常 |
| [MDN Server-Sent Events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events) | SSE 格式与事件机制 |
| [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html) | HTTP 语义与幂等性 |
| [AWS Exponential Backoff and Jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/) | 指数退避与随机抖动 |
| [Python 3.11 time](https://docs.python.org/3.11/library/time.html) | 单调时钟与耗时统计 |
| [Python 3.11 unittest](https://docs.python.org/3.11/library/unittest.html) | 自动化测试 |

本课实践使用自定义 Mock 协议和 Python 标准库，没有依赖特定版本的模型 SDK，也不需要付费 API。

## 参考答案

1.B、2.C、3.B、4.D、5.C。

**本课核心认知：** Streaming 解决交互体验问题，错误处理解决系统可靠性问题，幂等性解决重复执行带来的业务安全问题。一个能够在正常情况下运行的 Agent 只是原型，一个能够正确处理异常情况的 Agent 才具备走向企业生产环境的基础。
