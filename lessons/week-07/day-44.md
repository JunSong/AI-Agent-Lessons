---
lesson: 44
week: 7
day: 2
title: "并发与异步：让 Agent 工作流高效执行"
license: CC-BY-NC-SA-4.0
---
# 第 44 课：并发与异步：让 Agent 工作流高效执行
已推送52.38%的课程，实际学习及作业完成情况另行统计。

上一节课，我们从零实现了一个基于 DAG 的工作流执行器。虽然它能够正确处理节点依赖关系，但所有节点都是依次执行的。

假设一个企业 Agent 需要查询五个业务系统，每个系统的响应时间都是两秒。如果依次查询，仅数据获取就需要十秒。如果这些查询不存在相互依赖关系，为什么不能同时发起请求呢？

今天，我们就来解决这个问题。

## 一、学习目标

- 理解同步、异步、阻塞、非阻塞、并发、并行的本质区别，以及 Python 事件循环的运行原理。
- 掌握 `asyncio` 中的协程、Task、TaskGroup、Semaphore、超时与任务取消机制。
- 在上一课工作流执行器的基础上，实现支持依赖关系、并发限制和异常处理的异步 DAG 执行器。

## 二、理论知识

### 2.1 为什么 Agent 特别需要异步编程？

传统的软件系统中，很多操作的耗时并不是来自 CPU 计算，而是来自等待外部资源。

Agent 系统尤其如此。

| Agent 操作 | 主要耗时来源 | 任务类型 |
|---|---|---|
| 调用大模型 API | 网络与远程模型推理 | I/O 密集型 |
| 查询企业数据库 | 数据库响应 | I/O 密集型 |
| 搜索知识库 | 检索服务响应 | I/O 密集型 |
| 调用天气 API | 网络请求 | I/O 密集型 |
| 本地大规模矩阵计算 | CPU/GPU 运算 | 计算密集型 |
| 等待人工审批 | 人工操作 | 外部事件等待 |

当 Agent 发起一个远程模型请求后，本地程序可能有数秒时间什么都不用计算，只需要等待响应。

异步编程的价值，就是让程序利用这些等待时间处理其他任务。

### 2.2 同步执行与异步执行

假设一个企业助手需要获取三个系统的数据。

**同步执行：总耗时约 9 秒**

---

**异步并发执行：总耗时约 3 秒**

假设三个请求互相独立，外部服务允许并发，且忽略调度开销。

注意，异步并没有让单个请求变快，而是让多个请求的等待时间发生重叠。

这是理解异步编程最重要的第一步。

### 2.3 六个容易混淆的概念

| 概念 | 核心含义 |
|---|---|
| 同步 Synchronous | 调用方按同步方式等待或获取操作结果 |
| 异步 Asynchronous | 操作可以通过协程、事件等机制在之后交付结果 |
| 阻塞 Blocking | 当前执行线程无法继续处理其他工作 |
| 非阻塞 Non-blocking | 操作不会让当前线程一直等待 |
| 并发 Concurrency | 多个任务在重叠的时间段内推进 |
| 并行 Parallelism | 多个任务在同一时刻实际执行 |

同步与异步主要描述调用和结果交付方式；阻塞与非阻塞描述等待行为；并发与并行描述多个任务的执行关系。

它们不是三组可以互相替代的概念。

**并发：单线程交替推进**

多个任务交替获得执行机会。

**并行：多个执行单元**

多个任务真正同时执行。

Python 的 `asyncio` 主要用于实现协作式并发，而不是自动让 Python 代码使用多个 CPU 核心。

如果你熟悉 JavaScript 和 Node.js，那么接下来的事件循环原理应该会比较容易理解。

### 2.4 Python 事件循环到底是怎么工作的？

事件循环（Event Loop）是 `asyncio` 的核心调度机制。

假设有三个协程：

```python
async def query_order():
    await fetch_order()

async def query_inventory():
    await fetch_inventory()

async def query_customer():
    await fetch_customer()
```

当订单查询遇到尚未完成的异步 I/O 操作时，它可以暂停执行，把控制权交还给事件循环。事件循环随后调度库存查询和客户查询。

等订单查询的 I/O 操作完成后，事件循环再安排相应协程恢复执行。

事件循环不会一直等待某个网络请求，而是调度其他已经就绪的任务。

这里有一个非常重要的细节：`await` 并不保证每次都发生任务切换。如果等待对象已经完成，当前协程可能直接继续执行。

### 2.5 async、await、Coroutine、Task 的关系

这几个概念是 Python 异步编程的基础。

```python
import asyncio

async def work():
    await asyncio.sleep(1)
    return "完成"
```

`async def` 定义了一个协程函数。

调用 `work()` 时，通常只是创建一个协程对象，并不会立即执行其中的代码。

```python
coro = work()
```

使用 `await` 可以等待这个协程的执行结果：

```python
result = await work()
```

使用 `create_task()` 则可以将协程包装成 Task，并安排事件循环调度它：

```python
task = asyncio.create_task(work())

# 此处可以继续执行其他工作

result = await task
```

并不是所有协程都需要手动包装成 Task。直接 `await` 协程也是合法的，只是多个直接依次等待的协程不会因此自动并发。

### 2.6 为什么用了 async，程序还是很慢？

这是初学者非常常见的错误。

错误写法：

```python
import time

async def query():
    time.sleep(3)
```

正确的教学模拟写法：

```python
import asyncio

async def query():
    await asyncio.sleep(3)
```

`time.sleep()` 会阻塞当前线程。如果它运行在事件循环线程中，其他协程也无法正常获得执行机会。

类似地，如果你在异步函数中直接调用同步 HTTP 客户端、同步数据库驱动或长时间 CPU 计算，也可能阻塞事件循环。

**给函数加上 async，并不会自动把同步代码变成异步代码。**

对于已有的阻塞型 I/O 函数，可以考虑：

```python
result = await asyncio.to_thread(
    blocking_function
)
```

对于大量纯 Python CPU 密集型计算，则通常需要考虑进程池、独立计算服务或其他适合的并行计算方案。

### 2.7 如何同时执行多个任务？

Python 中常见的两种方式是 `asyncio.gather()` 和 `asyncio.TaskGroup`。

使用 `gather`：

```python
results = await asyncio.gather(
    query_order(),
    query_inventory(),
    query_customer()
)
```

使用 Python 3.11 引入的 `TaskGroup`：

```python
async with asyncio.TaskGroup() as tg:
    order = tg.create_task(query_order())
    stock = tg.create_task(query_inventory())
    customer = tg.create_task(query_customer())

print(order.result())
print(stock.result())
print(customer.result())
```

| 特性 | gather | TaskGroup |
|---|---|---|
| 并发执行多个协程 | 支持 | 支持 |
| 返回结果 | 按输入顺序返回 | 从各 Task 获取 |
| 默认子任务失败处理 | 异常传播，其他任务不一定被取消 | 通常取消其他未完成任务 |
| 结构化并发 | 相对有限 | 支持 |
| Python 3.11+ | 支持 | 支持 |

对于多个任务必须共同成功的企业工作流，`TaskGroup` 往往更容易建立清晰的任务生命周期。

但如果业务允许部分成功，例如同时搜索五个知识库，只要三个返回有效数据就可以生成答案，那么就需要在任务内部设计不同的异常处理策略。

## 三、并发控制：为什么不能无限并发？

假设你开发了一个 Agent，需要分析1000份企业文档。

最简单的写法可能是一次性创建1000个模型调用任务，但这样可能产生以下问题：

- 模型服务触发 RPM 或 TPM 限流。
- 数据库连接池耗尽。
- 内存占用增加。
- 大量请求同时失败并重试。
- 模型调用成本失去控制。

因此，企业 Agent 系统需要并发限制。

Python 中可以使用信号量 `Semaphore`：

```python
semaphore = asyncio.Semaphore(5)

async def process_document(doc):
    async with semaphore:
        return await call_llm(doc)
```

这意味着在同一个信号量约束范围内，最多允许五个任务同时进入受保护的代码区域。

但要注意，**并发限制不等于速率限制**。

并发限制控制同时执行的任务数量；速率限制控制单位时间内允许发起的请求数量；Token 限额则控制模型资源消耗。生产环境通常需要分别处理。

### 3.1 交互实验：并发数量对耗时的影响

Agent 并发调度模拟器

任务总数

**个**

最大并发数

**个**

单任务耗时

**秒**

---

串行耗时
s

并发耗时
s

理论加速比
×

每个色块代表一个任务。假设任务耗时相同、没有资源争用及限流，结果为理论值，并非实际性能测试。

## 四、企业案例：智能运营报表 Agent

假设公司需要一个每天生成经营分析报告的 Agent。

它需要获取订单系统的销售额、库存系统的库存量、客服系统的投诉数据，然后生成一份经营分析报告。

如果这三个数据源不存在相互依赖关系，就可以并发获取。

三个独立数据查询节点并发执行，报告生成节点必须等待数据汇总完成。

| 组件 | 职责 |
|---|---|
| 异步工作流引擎 | 调度并发任务、管理依赖 |
| 企业 API | 返回真实业务数据 |
| 数据校验模块 | 检查数据完整性和合法性 |
| LLM | 解释数据、生成分析文本 |
| 人工复核 | 确认重大经营结论 |

Agent 不应该擅自修改库存、订单或财务数据，也不应该在数据源查询失败时编造数字。

尤其是在企业报表场景中，必须区分“查询结果为零”和“没有查询到结果”。前者是业务数据，后者是系统异常或数据缺失。

## 五、代码实践：实现异步 DAG 工作流执行器

今天继续沿用上一课的 DAG 思路，但是将执行器改造成异步版本。

### 5.1 实验环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 企业 API | Mock 模拟 |
| 大模型 | Mock 模拟 |
| 数据存储 | 内存 |
| 并发机制 | asyncio.TaskGroup |

本节不引入 FastAPI 和真实模型 SDK，避免掩盖异步调度本身的原理。

### 5.2 项目结构

```text
day44-async-workflow/
└── workflow.py
```

### 5.3 完整核心源码

```python
import asyncio
import time
from dataclasses import dataclass
from typing import Awaitable, Callable
from graphlib import TopologicalSorter

@dataclass
class Node:
    name: str
    deps: tuple[str, ...]
    run: Callable[..., Awaitable[dict]]

class AsyncWorkflow:

    def __init__(self, nodes, max_concurrency=3,
                 timeout=5.0):

        if max_concurrency < 1 or timeout <= 0:
            raise ValueError("无效的执行配置")

        self.nodes = {n.name: n for n in nodes}

        if len(self.nodes) != len(nodes):
            raise ValueError("节点名称重复")

        for node in nodes:
            if not set(node.deps) <= self.nodes.keys():
                raise ValueError("存在未知依赖")

        self.max_concurrency = max_concurrency
        self.timeout = timeout

    async def execute(self, state):
        results = {}
        trace = []

        semaphore = asyncio.Semaphore(
            self.max_concurrency
        )

        sorter = TopologicalSorter({
            n.name: n.deps
            for n in self.nodes.values()
        })

        # prepare 会检测循环依赖
        sorter.prepare()

        started = time.perf_counter()

        async def run_node(name):
            node = self.nodes[name]

            async with semaphore:
                trace.append({
                    "node": name,
                    "status": "RUNNING"
                })

                try:
                    inputs = {
                        dep: results[dep]
                        for dep in node.deps
                    }

                    async with asyncio.timeout(
                        self.timeout
                    ):
                        value = await node.run(
                            state, inputs
                        )

                    results[name] = value

                    trace.append({
                        "node": name,
                        "status": "SUCCESS"
                    })

                except asyncio.CancelledError:
                    trace.append({
                        "node": name,
                        "status": "CANCELLED"
                    })
                    raise

                except Exception as exc:
                    trace.append({
                        "node": name,
                        "status": "FAILED",
                        "error": type(exc).__name__
                    })
                    raise

        status = "SUCCESS"

        try:
            while sorter.is_active():
                ready = sorter.get_ready()

                async with asyncio.TaskGroup() as tg:
                    for name in ready:
                        tg.create_task(run_node(name))

                sorter.done(*ready)

        except ExceptionGroup:
            status = "FAILED"

        return {
            "status": status,
            "results": results,
            "trace": trace,
            "elapsed": round(
                time.perf_counter() - started, 3
            )
        }

async def query_orders(state, inputs):
    await asyncio.sleep(1)

    if state.get("fail_orders"):
        raise RuntimeError("订单服务异常")

    return {"sales": 120000}

async def query_inventory(state, inputs):
    await asyncio.sleep(1)
    return {"stock": 3500}

async def query_support(state, inputs):
    await asyncio.sleep(1)
    return {"complaints": 12}

async def aggregate(state, inputs):
    return {
        "sales": inputs["orders"]["sales"],
        "stock": inputs["inventory"]["stock"],
        "complaints": inputs["support"]["complaints"]
    }

async def generate_report(state, inputs):
    # Mock LLM，不调用真实模型
    data = inputs["aggregate"]

    return {
        "report": (
            f"销售额：{data['sales']} 元；"
            f"库存：{data['stock']} 件；"
            f"投诉：{data['complaints']} 件。"
        )
    }

nodes = [
    Node("orders", (), query_orders),
    Node("inventory", (), query_inventory),
    Node("support", (), query_support),

    Node(
        "aggregate",
        ("orders", "inventory", "support"),
        aggregate
    ),

    Node(
        "report",
        ("aggregate",),
        generate_report
    )
]

async def main():
    serial = AsyncWorkflow(
        nodes, max_concurrency=1
    )

    concurrent = AsyncWorkflow(
        nodes, max_concurrency=3
    )

    a = await serial.execute({})
    b = await concurrent.execute({})

    print("串行耗时:", a["elapsed"])
    print("并发耗时:", b["elapsed"])
    print("报告:", b["results"]["report"])

    assert a["status"] == "SUCCESS"
    assert b["status"] == "SUCCESS"
    assert a["results"] == b["results"]

    # 测试上游服务异常
    failed = await concurrent.execute({
        "fail_orders": True
    })

    assert failed["status"] == "FAILED"
    assert "report" not in failed["results"]

    # 测试节点超时
    short_timeout = AsyncWorkflow(
        nodes, timeout=0.1
    )

    timed_out = await short_timeout.execute({})

    assert timed_out["status"] == "FAILED"
    assert "report" not in timed_out["results"]

    print("ALL TESTS PASSED")

if __name__ == "__main__":
    asyncio.run(main())
```

### 5.4 启动与测试

```bash
mkdir day44-async-workflow
cd day44-async-workflow

# 将代码保存为 workflow.py

python3 --version
python3 workflow.py
```

预期输出：

```text
串行耗时: 3.003
并发耗时: 1.001
报告: {'report': '销售额：120000 元；库存：3500 件；投诉：12 件。'}
ALL TESTS PASSED
```

具体耗时取决于运行环境，上述数字为示例预期值，不是本次实际运行测量结果。

### 5.5 深入理解执行器的实现

首先，`TopologicalSorter` 根据节点依赖关系，找到当前已经满足执行条件的节点。

```python
ready = sorter.get_ready()
```

第一次调用时，订单、库存、客服三个节点没有前置依赖，因此都可以执行。

接下来使用 `TaskGroup` 创建并发任务：

```python
async with asyncio.TaskGroup() as tg:
    for name in ready:
        tg.create_task(run_node(name))
```

当这一批任务全部成功后，才向拓扑排序器标记完成：

```python
sorter.done(*ready)
```

此时汇总节点的依赖条件已经满足，因此下一轮就可以执行汇总节点。

这个实现采用的是**分批调度（Level-based Scheduling）**。

它的优点是逻辑简单，容易理解和测试。缺点是同一批次中如果某个节点特别慢，可能阻碍其他已经满足依赖条件的下游节点提前执行。

更成熟的执行器可以采用事件驱动调度：每当一个节点完成，就立即重新判断哪些下游节点已经就绪，而不必等待整个批次结束。

### 5.6 当前实现的工程边界

| 能力 | 实现情况 |
|---|---|
| DAG 依赖检测 | 已编写 |
| 异步任务调度 | 已编写 |
| 并发数量限制 | 已编写 |
| 单节点超时 | 已编写 |
| 任务取消记录 | 已编写 |
| 失败阻断下游 | 已编写 |
| 跨进程持久化 | 尚未实现 |
| 全局 RPM/TPM 限流 | 尚未实现 |
| 指数退避重试 | 尚未实现 |
| 分布式任务调度 | 尚未实现 |

本节的超时限制是在节点取得信号量之后开始计算的，因此不包含排队等待时间。生产环境还需要考虑整个工作流的总截止时间。

另外，取消一个协程并不意味着已经发送到远程系统的请求一定被取消。对于有副作用的业务操作，仍然需要幂等设计和结果核对。

## 六、每日作业

第44课实践作业

/6

提交自查记录

前四项为必做，后两项为选做。正式作业验收需要提交代码及运行日志，目前没有收到本课作业，因此不记录为已完成。

## 七、课后自测

知识掌握测试

/5 已答

提交并查看答案

## 八、知识来源与延伸阅读

本节以 Python 3.11 标准库的接口为教学基准，避免依赖频繁变化的第三方 SDK。

| 官方资料 | 阅读重点 |
|---|---|
| [Coroutines and Tasks](https://docs.python.org/3.11/library/asyncio-task.html) | 协程、TaskGroup、任务取消及超时 |
| [Event Loop](https://docs.python.org/3.11/library/asyncio-eventloop.html) | 事件循环 |
| [Synchronization Primitives](https://docs.python.org/3.11/library/asyncio-sync.html) | Lock、Semaphore |
| [graphlib](https://docs.python.org/3.11/library/graphlib.html) | 拓扑排序与节点依赖 |
| [PEP 492](https://peps.python.org/pep-0492/) | async 与 await 的设计背景 |

课程整理日期：2026年12月14日。本次未实时打开上述文档核验，所列资料为官方参考入口。

## 九、本节知识总结

今天最重要的工程认知是：

**异步解决等待效率问题，DAG 解决任务依赖问题，并发限制解决资源竞争问题，异常处理解决执行可靠性问题。**

这四种能力共同构成了企业 Agent 工作流执行引擎的重要基础。
