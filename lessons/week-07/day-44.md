---
lesson: 44
week: 7
day: 2
title: "并发与异步：让 Agent 工作流高效执行"
license: CC-BY-NC-SA-4.0
---
# 第 44 课：并发与异步：让 Agent 工作流高效执行
```widget
<div class="d-row" style="flex-wrap:wrap;align-items:center;"><span class="d-badge">第7周 · Day 2</span><div class="d-caption">预计学习时间：65～75分钟</div></div>
```

```widget
<div class="d-row" style=""><span style="font-size:.86em;">课程推送进度</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>44 / 84</strong></p></div>
```
52.38%的课程，实际学习及作业完成情况另行统计。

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

```widget
<div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 3);"><p class="d-p"><strong>同步执行：总耗时约 9 秒</strong></p><svg viewBox="0 0 340 142" width="100%">

      <line x1="65" y1="15" x2="65" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="65" y="133" font-size="10" text-anchor="middle" fill="currentColor">0s</text>

      <line x1="93" y1="15" x2="93" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="93" y="133" font-size="10" text-anchor="middle" fill="currentColor">1s</text>

      <line x1="121" y1="15" x2="121" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="121" y="133" font-size="10" text-anchor="middle" fill="currentColor">2s</text>

      <line x1="149" y1="15" x2="149" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="149" y="133" font-size="10" text-anchor="middle" fill="currentColor">3s</text>

      <line x1="177" y1="15" x2="177" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="177" y="133" font-size="10" text-anchor="middle" fill="currentColor">4s</text>

      <line x1="205" y1="15" x2="205" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="205" y="133" font-size="10" text-anchor="middle" fill="currentColor">5s</text>

      <line x1="233" y1="15" x2="233" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="233" y="133" font-size="10" text-anchor="middle" fill="currentColor">6s</text>

      <line x1="261" y1="15" x2="261" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="261" y="133" font-size="10" text-anchor="middle" fill="currentColor">7s</text>

      <line x1="289" y1="15" x2="289" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="289" y="133" font-size="10" text-anchor="middle" fill="currentColor">8s</text>

      <line x1="317" y1="15" x2="317" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="317" y="133" font-size="10" text-anchor="middle" fill="currentColor">9s</text>

      <text x="8" y="34" font-size="11" fill="currentColor">订单</text>
      <rect x="65" y="18" width="84" height="24" rx="4" fill="#3b82f6" fill-opacity=".8"></rect>
      <text x="107" y="34" font-size="10" text-anchor="middle" fill="white">3 秒</text>

      <text x="8" y="69" font-size="11" fill="currentColor">库存</text>
      <rect x="149" y="53" width="84" height="24" rx="4" fill="#16a34a" fill-opacity=".8"></rect>
      <text x="191" y="69" font-size="10" text-anchor="middle" fill="white">3 秒</text>

      <text x="8" y="104" font-size="11" fill="currentColor">客户</text>
      <rect x="233" y="88" width="84" height="24" rx="4" fill="#d97706" fill-opacity=".8"></rect>
      <text x="275" y="104" font-size="10" text-anchor="middle" fill="white">3 秒</text>

  </svg><hr class="d-divider"/><p class="d-p"><strong>异步并发执行：总耗时约 3 秒</strong></p><svg viewBox="0 0 340 142" width="100%">

      <line x1="65" y1="15" x2="65" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="65" y="133" font-size="10" text-anchor="middle" fill="currentColor">0s</text>

      <line x1="93" y1="15" x2="93" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="93" y="133" font-size="10" text-anchor="middle" fill="currentColor">1s</text>

      <line x1="121" y1="15" x2="121" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="121" y="133" font-size="10" text-anchor="middle" fill="currentColor">2s</text>

      <line x1="149" y1="15" x2="149" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="149" y="133" font-size="10" text-anchor="middle" fill="currentColor">3s</text>

      <line x1="177" y1="15" x2="177" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="177" y="133" font-size="10" text-anchor="middle" fill="currentColor">4s</text>

      <line x1="205" y1="15" x2="205" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="205" y="133" font-size="10" text-anchor="middle" fill="currentColor">5s</text>

      <line x1="233" y1="15" x2="233" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="233" y="133" font-size="10" text-anchor="middle" fill="currentColor">6s</text>

      <line x1="261" y1="15" x2="261" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="261" y="133" font-size="10" text-anchor="middle" fill="currentColor">7s</text>

      <line x1="289" y1="15" x2="289" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="289" y="133" font-size="10" text-anchor="middle" fill="currentColor">8s</text>

      <line x1="317" y1="15" x2="317" y2="115" stroke="currentColor" opacity=".1"></line>
      <text x="317" y="133" font-size="10" text-anchor="middle" fill="currentColor">9s</text>

      <text x="8" y="34" font-size="11" fill="currentColor">订单</text>
      <rect x="65" y="18" width="84" height="24" rx="4" fill="#3b82f6" fill-opacity=".8"></rect>
      <text x="107" y="34" font-size="10" text-anchor="middle" fill="white">3 秒</text>

      <text x="8" y="69" font-size="11" fill="currentColor">库存</text>
      <rect x="65" y="53" width="84" height="24" rx="4" fill="#16a34a" fill-opacity=".8"></rect>
      <text x="107" y="69" font-size="10" text-anchor="middle" fill="white">3 秒</text>

      <text x="8" y="104" font-size="11" fill="currentColor">客户</text>
      <rect x="65" y="88" width="84" height="24" rx="4" fill="#d97706" fill-opacity=".8"></rect>
      <text x="107" y="104" font-size="10" text-anchor="middle" fill="white">3 秒</text>

    <line x1="149" y1="10" x2="149" y2="115" stroke="#16a34a" stroke-dasharray="4 3"></line>
    <text x="158" y="110" font-size="10" fill="#16a34a">全部完成</text>
  </svg><div class="d-caption">假设三个请求互相独立，外部服务允许并发，且忽略调度开销。</div></div>
```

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

```widget
<div class="d-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));gap:calc(var(--d-unit)*3);"><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);">
      <strong>并发：单线程交替推进</strong>
      <svg viewBox="0 0 160 125" width="100%">
        <text x="5" y="15" font-size="10" fill="currentColor">线程 1</text>

          <rect x="5" y="28" width="23" height="35" rx="3" fill="#3b82f6" fill-opacity=".8"></rect>
          <text x="16" y="50" text-anchor="middle" font-size="12" fill="white">A</text>

          <rect x="30" y="28" width="23" height="35" rx="3" fill="#16a34a" fill-opacity=".8"></rect>
          <text x="41" y="50" text-anchor="middle" font-size="12" fill="white">B</text>

          <rect x="55" y="28" width="23" height="35" rx="3" fill="#3b82f6" fill-opacity=".8"></rect>
          <text x="66" y="50" text-anchor="middle" font-size="12" fill="white">A</text>

          <rect x="80" y="28" width="23" height="35" rx="3" fill="#16a34a" fill-opacity=".8"></rect>
          <text x="91" y="50" text-anchor="middle" font-size="12" fill="white">B</text>

          <rect x="105" y="28" width="23" height="35" rx="3" fill="#3b82f6" fill-opacity=".8"></rect>
          <text x="116" y="50" text-anchor="middle" font-size="12" fill="white">A</text>

          <rect x="130" y="28" width="23" height="35" rx="3" fill="#16a34a" fill-opacity=".8"></rect>
          <text x="141" y="50" text-anchor="middle" font-size="12" fill="white">B</text>

        <path d="M5 80 H151 L145 76 M151 80 L145 84" stroke="currentColor" opacity=".5" fill="none"></path>
        <text x="80" y="100" font-size="10" text-anchor="middle" fill="currentColor">时间</text>
      </svg>
      <div class="d-caption">多个任务交替获得执行机会。</div>
    </div>
  </div><div class="d-grid-item">
    <div class="d-box d-border" style="border-radius:8px;padding:calc(var(--d-unit) * 2);">
      <strong>并行：多个执行单元</strong>
      <svg viewBox="0 0 160 125" width="100%">
        <text x="5" y="13" font-size="10" fill="currentColor">核心 1</text>
        <rect x="5" y="20" width="145" height="23" rx="3" fill="#3b82f6" fill-opacity=".8"></rect>
        <text x="78" y="36" text-anchor="middle" font-size="11" fill="white">任务 A</text>
        <text x="5" y="58" font-size="10" fill="currentColor">核心 2</text>
        <rect x="5" y="65" width="145" height="23" rx="3" fill="#16a34a" fill-opacity=".8"></rect>
        <text x="78" y="81" text-anchor="middle" font-size="11" fill="white">任务 B</text>
        <path d="M5 99 H151 L145 95 M151 99 L145 103" stroke="currentColor" opacity=".5" fill="none"></path>
        <text x="80" y="118" font-size="10" text-anchor="middle" fill="currentColor">时间</text>
      </svg>
      <div class="d-caption">多个任务真正同时执行。</div>
    </div>
  </div></div>
```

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

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 325" width="100%">
    <rect x="100" y="5" width="140" height="34" rx="6" fill="#64748b" fill-opacity=".1" stroke="#64748b"></rect>
    <text x="170" y="26" text-anchor="middle" font-size="12" fill="currentColor">创建协程任务</text>
    <path d="M170 39 V60" stroke="currentColor" opacity=".6"></path>
    <rect x="65" y="60" width="210" height="42" rx="7" fill="#3b82f6" fill-opacity=".12" stroke="#3b82f6"></rect>
    <text x="170" y="78" text-anchor="middle" font-size="12" fill="currentColor">Event Loop</text>
    <text x="170" y="93" text-anchor="middle" font-size="10" fill="currentColor">调度可运行任务</text>
    <path d="M170 102 V120 H55 V140 M170 120 H285 V140 M170 120 V140" stroke="#64748b" fill="none"></path>

      <rect x="5" y="140" width="100" height="40" rx="5" fill="#16a34a" fill-opacity=".1" stroke="#16a34a"></rect>
      <text x="55" y="164" font-size="11" text-anchor="middle" fill="currentColor">订单协程</text>
      <path d="M55 180 V208" stroke="#64748b" stroke-dasharray="3 2"></path>
      <text x="55" y="199" font-size="9" text-anchor="middle" fill="currentColor">await</text>
      <rect x="5" y="210" width="100" height="38" rx="5" fill="#d97706" fill-opacity=".1" stroke="#d97706"></rect>
      <text x="55" y="233" text-anchor="middle" font-size="10" fill="currentColor">等待 I/O</text>

      <rect x="120" y="140" width="100" height="40" rx="5" fill="#16a34a" fill-opacity=".1" stroke="#16a34a"></rect>
      <text x="170" y="164" font-size="11" text-anchor="middle" fill="currentColor">库存协程</text>
      <path d="M170 180 V208" stroke="#64748b" stroke-dasharray="3 2"></path>
      <text x="170" y="199" font-size="9" text-anchor="middle" fill="currentColor">await</text>
      <rect x="120" y="210" width="100" height="38" rx="5" fill="#d97706" fill-opacity=".1" stroke="#d97706"></rect>
      <text x="170" y="233" text-anchor="middle" font-size="10" fill="currentColor">等待 I/O</text>

      <rect x="235" y="140" width="100" height="40" rx="5" fill="#16a34a" fill-opacity=".1" stroke="#16a34a"></rect>
      <text x="285" y="164" font-size="11" text-anchor="middle" fill="currentColor">客户协程</text>
      <path d="M285 180 V208" stroke="#64748b" stroke-dasharray="3 2"></path>
      <text x="285" y="199" font-size="9" text-anchor="middle" fill="currentColor">await</text>
      <rect x="235" y="210" width="100" height="38" rx="5" fill="#d97706" fill-opacity=".1" stroke="#d97706"></rect>
      <text x="285" y="233" text-anchor="middle" font-size="10" fill="currentColor">等待 I/O</text>

    <path d="M55 248 V271 H285 V248 M170 248 V271 M170 271 V287" stroke="#64748b" fill="none"></path>
    <rect x="80" y="287" width="180" height="31" rx="5" fill="#3b82f6" fill-opacity=".1" stroke="#3b82f6"></rect>
    <text x="170" y="306" text-anchor="middle" font-size="11" fill="currentColor">I/O 完成，任务恢复就绪</text>
    <path d="M260 302 H334 V81 H275" stroke="#3b82f6" stroke-dasharray="4 3" fill="none"></path>
    <path d="M281 77 L275 81 L281 85" fill="#3b82f6"></path>
  </svg><div class="d-caption">事件循环不会一直等待某个网络请求，而是调度其他已经就绪的任务。</div></div>
```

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

```svg
<svg viewBox="0 0 340 224" width="100%">

      <rect x="40" y="4" width="260" height="44" rx="6" fill="#3b82f6" fill-opacity=".08" stroke="#3b82f6" stroke-opacity=".6"></rect>
      <text x="170" y="21" text-anchor="middle" font-size="12" font-family="monospace" fill="currentColor">async def work()</text>
      <text x="170" y="37" text-anchor="middle" font-size="10" fill="currentColor">定义协程函数</text>

        <path d="M170 48 V60" stroke="#64748b"></path>

      <rect x="40" y="60" width="260" height="44" rx="6" fill="#3b82f6" fill-opacity=".08" stroke="#3b82f6" stroke-opacity=".6"></rect>
      <text x="170" y="77" text-anchor="middle" font-size="12" font-family="monospace" fill="currentColor">work()</text>
      <text x="170" y="93" text-anchor="middle" font-size="10" fill="currentColor">创建 Coroutine 对象</text>

        <path d="M170 104 V116" stroke="#64748b"></path>

      <rect x="40" y="116" width="260" height="44" rx="6" fill="#3b82f6" fill-opacity=".08" stroke="#3b82f6" stroke-opacity=".6"></rect>
      <text x="170" y="133" text-anchor="middle" font-size="12" font-family="monospace" fill="currentColor">asyncio.create_task(coro)</text>
      <text x="170" y="149" text-anchor="middle" font-size="10" fill="currentColor">创建并调度 Task</text>

        <path d="M170 160 V172" stroke="#64748b"></path>

      <rect x="40" y="172" width="260" height="44" rx="6" fill="#3b82f6" fill-opacity=".08" stroke="#3b82f6" stroke-opacity=".6"></rect>
      <text x="170" y="189" text-anchor="middle" font-size="12" font-family="monospace" fill="currentColor">await task</text>
      <text x="170" y="205" text-anchor="middle" font-size="10" fill="currentColor">等待任务结果</text>

  </svg>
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

```widget
<div class="d-box d-card" style=""><div class="d-title" style="font-size:1.14em">Agent 并发调度模拟器</div><div class="d-row" style="align-items:center;"><span class="d-label">任务总数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>12 个</strong></p></div><div class="d-slider-wrap" data-slider="c1"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c1">12</span></div><input type="range" class="d-slider-input" min="1" max="30" step="1" value="12" style="--fill:37.93%" data-sid="c1" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><span class="d-label">最大并发数</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>3 个</strong></p></div><div class="d-slider-wrap" data-slider="c2"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c2">3</span></div><input type="range" class="d-slider-input" min="1" max="10" step="1" value="3" style="--fill:22.22%" data-sid="c2" aria-label="滑块"/></div><div class="d-row" style="align-items:center;"><span class="d-label">单任务耗时</span><div style="flex:1;min-width:4px"></div><p class="d-p"><strong>2 秒</strong></p></div><div class="d-slider-wrap" data-slider="c3"><div class="d-slider-top"><span class="d-slider-readout" data-readout="c3">2</span></div><input type="range" class="d-slider-input" min="1" max="10" step="1" value="2" style="--fill:11.11%" data-sid="c3" aria-label="滑块"/></div><hr class="d-divider"/><div class="d-grid" style="grid-template-columns:repeat(3,minmax(0,1fr));"><div class="d-grid-item">
      <div class="d-caption">串行耗时</div>
      <div class="d-title" style="font-size:1.28em">24s</div>
    </div><div class="d-grid-item">
      <div class="d-caption">并发耗时</div>
      <div class="d-title" style="font-size:1.28em">8s</div>
    </div><div class="d-grid-item">
      <div class="d-caption">理论加速比</div>
      <div class="d-title" style="font-size:1.28em">3.0×</div>
    </div></div><svg viewBox="0 0 320 110" width="100%">

      <rect x="48" y="5" width="63.5" height="20" rx="3" fill="#3b82f6" fill-opacity=".8"></rect>

        <text x="80.75" y="19" text-anchor="middle" font-size="9" fill="white">1</text>

      <rect x="48" y="31" width="63.5" height="20" rx="3" fill="#3b82f6" fill-opacity=".8"></rect>

        <text x="80.75" y="45" text-anchor="middle" font-size="9" fill="white">2</text>

      <rect x="48" y="57" width="63.5" height="20" rx="3" fill="#3b82f6" fill-opacity=".8"></rect>

        <text x="80.75" y="71" text-anchor="middle" font-size="9" fill="white">3</text>

      <rect x="113.5" y="5" width="63.5" height="20" rx="3" fill="#16a34a" fill-opacity=".8"></rect>

        <text x="146.25" y="19" text-anchor="middle" font-size="9" fill="white">4</text>

      <rect x="113.5" y="31" width="63.5" height="20" rx="3" fill="#16a34a" fill-opacity=".8"></rect>

        <text x="146.25" y="45" text-anchor="middle" font-size="9" fill="white">5</text>

      <rect x="113.5" y="57" width="63.5" height="20" rx="3" fill="#16a34a" fill-opacity=".8"></rect>

        <text x="146.25" y="71" text-anchor="middle" font-size="9" fill="white">6</text>

      <rect x="179" y="5" width="63.5" height="20" rx="3" fill="#d97706" fill-opacity=".8"></rect>

        <text x="211.75" y="19" text-anchor="middle" font-size="9" fill="white">7</text>

      <rect x="179" y="31" width="63.5" height="20" rx="3" fill="#d97706" fill-opacity=".8"></rect>

        <text x="211.75" y="45" text-anchor="middle" font-size="9" fill="white">8</text>

      <rect x="179" y="57" width="63.5" height="20" rx="3" fill="#d97706" fill-opacity=".8"></rect>

        <text x="211.75" y="71" text-anchor="middle" font-size="9" fill="white">9</text>

      <rect x="244.5" y="5" width="63.5" height="20" rx="3" fill="#8b5cf6" fill-opacity=".8"></rect>

        <text x="277.25" y="19" text-anchor="middle" font-size="9" fill="white">10</text>

      <rect x="244.5" y="31" width="63.5" height="20" rx="3" fill="#8b5cf6" fill-opacity=".8"></rect>

        <text x="277.25" y="45" text-anchor="middle" font-size="9" fill="white">11</text>

      <rect x="244.5" y="57" width="63.5" height="20" rx="3" fill="#8b5cf6" fill-opacity=".8"></rect>

        <text x="277.25" y="71" text-anchor="middle" font-size="9" fill="white">12</text>

      <text x="2" y="19" font-size="10" fill="currentColor">槽位1</text>

      <text x="2" y="45" font-size="10" fill="currentColor">槽位2</text>

      <text x="2" y="71" font-size="10" fill="currentColor">槽位3</text>

    <text x="48" y="97" font-size="10" fill="currentColor">0s</text>
    <text x="310" y="97" text-anchor="end" font-size="10" fill="currentColor">8s</text>
  </svg><div class="d-caption">每个色块代表一个任务。假设任务耗时相同、没有资源争用及限流，结果为理论值，并非实际性能测试。</div></div>
```

## 四、企业案例：智能运营报表 Agent

假设公司需要一个每天生成经营分析报告的 Agent。

它需要获取订单系统的销售额、库存系统的库存量、客服系统的投诉数据，然后生成一份经营分析报告。

如果这三个数据源不存在相互依赖关系，就可以并发获取。

```widget
<div class="d-box d-border" style="border-radius:12px;padding:calc(var(--d-unit) * 3);"><svg viewBox="0 0 340 330" width="100%">
    <rect x="95" y="5" width="150" height="35" rx="6" fill="#64748b" fill-opacity=".1" stroke="#64748b"></rect>
    <text x="170" y="27" text-anchor="middle" font-size="12" fill="currentColor">启动报表工作流</text>
    <path d="M170 40 V60 H55 V78 M170 60 V78 M170 60 H285 V78" stroke="#64748b" fill="none"></path>

      <rect x="5" y="80" width="100" height="50" rx="6" fill="#3b82f6" fill-opacity=".1" stroke="#3b82f6"></rect>
      <text x="55" y="100" text-anchor="middle" font-size="11" fill="currentColor">订单 API</text>
      <text x="55" y="117" text-anchor="middle" font-size="10" fill="currentColor">销售数据</text>

      <rect x="120" y="80" width="100" height="50" rx="6" fill="#3b82f6" fill-opacity=".1" stroke="#3b82f6"></rect>
      <text x="170" y="100" text-anchor="middle" font-size="11" fill="currentColor">库存 API</text>
      <text x="170" y="117" text-anchor="middle" font-size="10" fill="currentColor">库存数据</text>

      <rect x="235" y="80" width="100" height="50" rx="6" fill="#3b82f6" fill-opacity=".1" stroke="#3b82f6"></rect>
      <text x="285" y="100" text-anchor="middle" font-size="11" fill="currentColor">客服 API</text>
      <text x="285" y="117" text-anchor="middle" font-size="10" fill="currentColor">投诉数据</text>

    <path d="M55 130 V152 H285 V130 M170 130 V174" stroke="#64748b" fill="none"></path>
    <rect x="95" y="175" width="150" height="35" rx="6" fill="#d97706" fill-opacity=".1" stroke="#d97706"></rect>
    <text x="170" y="197" text-anchor="middle" font-size="12" fill="currentColor">数据校验与汇总</text>
    <path d="M170 210 V230" stroke="#64748b"></path>
    <rect x="95" y="231" width="150" height="35" rx="6" fill="#8b5cf6" fill-opacity=".1" stroke="#8b5cf6"></rect>
    <text x="170" y="253" text-anchor="middle" font-size="12" fill="currentColor">LLM 生成分析报告</text>
    <path d="M170 266 V285" stroke="#64748b"></path>
    <rect x="95" y="286" width="150" height="35" rx="6" fill="#16a34a" fill-opacity=".1" stroke="#16a34a"></rect>
    <text x="170" y="308" text-anchor="middle" font-size="12" fill="currentColor">人工复核与交付</text>
  </svg><div class="d-caption">三个独立数据查询节点并发执行，报告生成节点必须等待数据汇总完成。</div></div>
```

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

```svg
<svg viewBox="0 0 340 240" width="100%">
    <text x="5" y="14" font-size="10" fill="currentColor">第1批 · 并发查询</text>

      <rect x="5" y="24" width="104" height="35" rx="5" fill="#3b82f6" fill-opacity=".12" stroke="#3b82f6"></rect>
      <text x="57" y="46" text-anchor="middle" font-size="11" fill="currentColor">orders</text>

      <rect x="118" y="24" width="104" height="35" rx="5" fill="#3b82f6" fill-opacity=".12" stroke="#3b82f6"></rect>
      <text x="170" y="46" text-anchor="middle" font-size="11" fill="currentColor">inventory</text>

      <rect x="231" y="24" width="104" height="35" rx="5" fill="#3b82f6" fill-opacity=".12" stroke="#3b82f6"></rect>
      <text x="283" y="46" text-anchor="middle" font-size="11" fill="currentColor">support</text>

    <path d="M57 59 V79 H283 V59 M170 59 V98" stroke="#64748b" fill="none"></path>
    <text x="5" y="105" font-size="10" fill="currentColor">第2批</text>
    <rect x="112" y="100" width="116" height="34" rx="5" fill="#d97706" fill-opacity=".1" stroke="#d97706"></rect>
    <text x="170" y="122" text-anchor="middle" font-size="11" fill="currentColor">aggregate</text>
    <path d="M170 134 V158" stroke="#64748b"></path>
    <text x="5" y="166" font-size="10" fill="currentColor">第3批</text>
    <rect x="112" y="160" width="116" height="34" rx="5" fill="#16a34a" fill-opacity=".1" stroke="#16a34a"></rect>
    <text x="170" y="182" text-anchor="middle" font-size="11" fill="currentColor">report</text>
    <text x="170" y="222" text-anchor="middle" font-size="11" fill="currentColor">依赖满足后才允许下游执行</text>
  </svg>
```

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

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">第44课实践作业</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/6</div></div>
```

提交自查记录

前四项为必做，后两项为选做。正式作业验收需要提交代码及运行日志，目前没有收到本课作业，因此不记录为已完成。

## 七、课后自测

```widget
<div class="d-row" style="align-items:center;"><div class="d-title" style="font-size:1.14em">知识掌握测试</div><div style="flex:1;min-width:4px"></div><div class="d-caption">/5 已答</div></div>
```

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

```svg
<svg viewBox="0 0 340 288" width="100%">
    <rect x="85" y="5" width="170" height="36" rx="6" fill="#3b82f6" fill-opacity=".12" stroke="#3b82f6"></rect>
    <text x="170" y="27" font-size="13" font-weight="bold" text-anchor="middle" fill="currentColor">Agent 异步工作流</text>
    <path d="M170 41 V58 H85 V76 M170 58 H255 V76" stroke="#64748b" fill="none"></path>

      <rect x="5" y="76" width="160" height="150" rx="7" fill="#3b82f6" fill-opacity=".05" stroke="#3b82f6" stroke-opacity=".6"></rect>
      <text x="85" y="97" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">提高执行效率</text>

        <rect x="15" y="108" width="140" height="22" rx="4" fill="#3b82f6" fill-opacity=".12"></rect>
        <text x="85" y="123" font-size="11" text-anchor="middle" fill="currentColor">Coroutine</text>

        <rect x="15" y="135" width="140" height="22" rx="4" fill="#3b82f6" fill-opacity=".12"></rect>
        <text x="85" y="150" font-size="11" text-anchor="middle" fill="currentColor">Event Loop</text>

        <rect x="15" y="162" width="140" height="22" rx="4" fill="#3b82f6" fill-opacity=".12"></rect>
        <text x="85" y="177" font-size="11" text-anchor="middle" fill="currentColor">Task / TaskGroup</text>

        <rect x="15" y="189" width="140" height="22" rx="4" fill="#3b82f6" fill-opacity=".12"></rect>
        <text x="85" y="204" font-size="11" text-anchor="middle" fill="currentColor">DAG 并发调度</text>

      <rect x="175" y="76" width="160" height="150" rx="7" fill="#16a34a" fill-opacity=".05" stroke="#16a34a" stroke-opacity=".6"></rect>
      <text x="255" y="97" font-size="12" font-weight="bold" text-anchor="middle" fill="currentColor">保证执行可靠性</text>

        <rect x="185" y="108" width="140" height="22" rx="4" fill="#16a34a" fill-opacity=".12"></rect>
        <text x="255" y="123" font-size="11" text-anchor="middle" fill="currentColor">Semaphore</text>

        <rect x="185" y="135" width="140" height="22" rx="4" fill="#16a34a" fill-opacity=".12"></rect>
        <text x="255" y="150" font-size="11" text-anchor="middle" fill="currentColor">Timeout</text>

        <rect x="185" y="162" width="140" height="22" rx="4" fill="#16a34a" fill-opacity=".12"></rect>
        <text x="255" y="177" font-size="11" text-anchor="middle" fill="currentColor">Cancellation</text>

        <rect x="185" y="189" width="140" height="22" rx="4" fill="#16a34a" fill-opacity=".12"></rect>
        <text x="255" y="204" font-size="11" text-anchor="middle" fill="currentColor">失败阻断与日志</text>

    <path d="M85 226 V240 H255 V226 M170 240 V253" stroke="#64748b" fill="none"></path>
    <rect x="40" y="254" width="260" height="30" rx="6" fill="#16a34a" fill-opacity=".1" stroke="#16a34a"></rect>
    <text x="170" y="273" font-size="12" text-anchor="middle" fill="currentColor">高效、可控、可靠的企业 Agent</text>
  </svg>
```

今天最重要的工程认知是：

**异步解决等待效率问题，DAG 解决任务依赖问题，并发限制解决资源竞争问题，异常处理解决执行可靠性问题。**

这四种能力共同构成了企业 Agent 工作流执行引擎的重要基础。
