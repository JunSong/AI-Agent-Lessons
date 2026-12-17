---
lesson: 46
week: 7
day: 4
title: "Agent 状态持久化与断点恢复"
duration: "65分钟"
license: CC-BY-NC-SA-4.0
---
# 第 46 课：Agent 状态持久化与断点恢复
已推送54.76%，不代表实际学习完成率。

**本节课程 Markdown 文档**
包含 YAML 元数据、Mermaid 图解、源码及课后作业
[下载第46课 Markdown](sandbox:/mnt/data/Day46-Agent状态持久化与断点恢复.md)

**Python 实践源码**
无需 API Key，无第三方依赖，已实际运行测试
[下载 day46.py](sandbox:/mnt/data/day46.py)

上一节课，我们学习了 LangGraph 与自研 Agent 执行引擎的区别，其中提到了一个非常重要的能力：Checkpoint（检查点）。

今天，我们不依赖任何 Agent 框架，而是从底层原理出发，亲手实现一个能够跨进程恢复的工作流。

假设一个企业 Agent 正在执行一项需要30分钟的任务，执行到第29分钟时，服务器突然重启了。

**重启之后，Agent 应该从头开始执行，还是从中断的位置继续执行？系统又是如何知道之前执行到了哪里？**

这就是本节课要解决的问题。

## 一、学习目标

- 理解状态持久化出现的原因，区分 State、Checkpoint、Memory 和执行日志。
- 掌握断点恢复、事务、任务重放和幂等性之间的关系。
- 使用 Python 和 SQLite 实现一个可跨进程恢复的工作流，并验证其行为。

## 二、为什么 Agent 需要状态持久化？

### 2.1 普通程序是如何保存执行状态的？

假设我们开发了一个企业研究报告 Agent：

```python
def research_agent(question):
    documents = search(question)
    analysis = analyze(documents)
    report = generate_report(analysis)
    return report
```

这段代码看起来没有问题，但它隐含了一个前提：程序能够连续运行直至结束。

其中的 `documents`、`analysis` 和 `report` 都是运行期间产生的变量。

当进程退出时，内存中的变量和调用栈也随之消失。

图1：没有持久化机制的 Agent 在进程重启后丢失执行状态。

传统 Web 应用中的一次请求通常持续几百毫秒到几秒钟，失败后客户端可以重新发起请求。

但是 Agent 的任务可能持续几分钟、几小时甚至几天，中间还可能需要调用多个模型、执行工具、等待人工审批。

重新执行整个任务不仅浪费时间，还可能产生额外的 Token 成本，甚至重复触发企业业务操作。

### 2.2 有了持久化之后会发生什么？

图2：通过持久化检查点恢复任务，已经提交的步骤不必重新执行。

状态持久化的本质，是将恢复任务所需要的数据保存到独立于当前进程生命周期的存储系统中。

这个存储系统可以是 SQLite、PostgreSQL，也可以是满足持久性要求的其他存储服务。

---

## 三、理解四个容易混淆的核心概念

### 3.1 State、Checkpoint、Memory、Log

**State · 当前状态**

描述任务现在拥有什么数据，以及处于什么业务阶段。

例如：已经检索到5份文档。

---

**Checkpoint · 检查点**

保存某个一致执行边界上的状态和恢复信息。

例如：检索完成，下一步执行分析。

---

**Memory · 记忆**

保存可以在当前或未来任务中复用的信息。

例如：用户偏好使用中文生成报告。

---

**Log · 执行日志**

记录任务曾经发生过的事件，用于追踪和排查问题。

例如：检索工具调用耗时350毫秒。

| 概念 | 解决的核心问题 | 主要用途 |
|---|---|---|
| State | 现在是什么状态？ | 任务执行 |
| Checkpoint | 从哪里继续执行？ | 故障恢复 |
| Memory | 未来需要记住什么？ | 信息复用 |
| Log | 之前发生了什么？ | 审计与排查 |

保存了聊天历史，并不意味着实现了断点恢复。

聊天历史可能记录用户说了什么、模型回复了什么，却不一定记录工具是否执行成功、哪个步骤已经提交、下一步应该执行什么。

### 3.2 一个完整的 Checkpoint 应该保存什么？

下面是一个企业 Agent 检查点的概念性设计：

```json
{
  "task_id": "task_1001",
  "tenant_id": "company_001",
  "workflow_version": "1.0",
  "state_version": 3,
  "status": "running",
  "next_node": "generate_report",
  "state": {
    "question": "分析本月销售情况",
    "documents": ["doc_001", "doc_002"],
    "analysis": "销售额同比增长8%"
  },
  "retry_count": 0,
  "token_used": 5200,
  "external_operation_refs": []
}
```

这里的字段不是某个框架的固定规范，而是用于理解企业级检查点设计的教学示例。

| 字段 | 为什么需要 |
|---|---|
| task_id | 唯一识别任务 |
| tenant_id | 区分租户，辅助数据隔离 |
| workflow_version | 避免使用不兼容的工作流恢复 |
| state_version | 辅助并发控制 |
| status | 判断运行、等待、完成或失败 |
| next_node | 确定下一步执行位置 |
| state | 保存业务中间结果 |
| retry_count | 防止无限重试 |
| token_used | 恢复后继续执行预算控制 |
| external_operation_refs | 辅助外部操作对账 |

检查点不是把整个 Python 进程复制到数据库中，而是保存足够的信息，让新的执行器能够重建任务执行上下文。

API 密钥、无关个人信息和不必要的大体积数据，不应直接存入检查点。

## 四、深入理解 Checkpoint 的运行机制

### 4.1 状态持久化的执行循环

图3：检查点驱动的工作流执行循环。

将这个过程抽象成伪代码：

```python
state = load_checkpoint(task_id)

while not state.finished:
    result = execute(state.next_node)

    state = update_state(state, result)

    save_checkpoint(state)
```

这已经具备了一个持久化 Agent 执行器的基本思想。

但要用于生产环境，还需要解决事务一致性、并发执行、外部副作用和版本兼容等问题。

### 4.2 为什么保存检查点必须考虑事务？

假设我们将状态更新拆成两次数据库操作：

```python
save_result(result)

# 此时服务器突然崩溃

save_next_node("generate_report")
```

第一次操作成功了，但第二次没有执行。

数据库中的结果已经是最新的，执行位置却仍然指向旧节点。

恢复之后，Agent 可能再次执行已经完成的步骤。

反过来，如果先保存执行位置，再保存结果，就可能出现跳过尚未完成的步骤的问题。

正确的基本思路是将这两项更新放入同一个数据库事务。

```sql
BEGIN;

UPDATE jobs
SET
    result = '分析完成',
    next_node = 'generate_report'
WHERE id = 'task_1001';

COMMIT;
```

这样，业务结果与执行位置要么一起提交，要么一起回滚。

这就是数据库事务的原子性在 Agent 系统中的具体应用。

### 4.3 交互实验：在不同位置发生崩溃

模拟检查点提交与故障恢复
假设 Agent 正在执行第二个节点，选择服务器崩溃的时机。

- 节点执行前崩溃

- 节点执行完成，但事务尚未提交

- 事务提交后崩溃

读取旧检查点

执行第二个节点

提交新检查点

开始第三个节点

---

数据库中的检查点

重启后的执行位置

第二个节点尚未执行，恢复后正常开始执行。

## 五、企业 Agent 最容易踩的坑：重复执行

### 5.1 Checkpoint 能保证工具只执行一次吗？

不能。

假设一个经过人工审批的退款工作流调用了企业退款 API。

图4：本地检查点无法自动保证外部业务操作只执行一次。

退款服务与 Agent 的检查点数据库是两个不同的系统。

Agent 数据库中的事务无法自动撤销退款服务已经执行的操作。

这也是为什么生产级 Agent 不能仅仅依赖 LangGraph 或其他工作流框架提供的持久化能力。

### 5.2 什么是幂等性？

幂等性（Idempotency）是指同一个操作重复执行多次，其预期业务效果与执行一次相同。

例如：

| 操作 | 是否天然具有幂等性 |
|---|---|
| 查询订单详情 | 通常具有 |
| 将订单状态设置为已关闭 | 取决于业务副作用 |
| 账户余额增加100元 | 不具有 |
| 创建一条新工单 | 通常不具有 |
| 发送一封邮件 | 通常不具有 |

对于不具有天然幂等性的操作，可以设计业务幂等键。

```python
idempotency_key = (
    f"refund:{order_id}:{request_id}"
)
```

同一个退款请求在失败重试或者断点恢复时，必须使用相同的幂等键。

由退款服务持久化该标识，并确保同一业务操作不会重复产生资金变动。

仅仅在 Agent 端生成一个字符串，并不能真正实现幂等性。

### 5.3 模拟有无幂等机制的区别

业务幂等性实验
模拟同一笔100元退款请求因故障被重复调用。

同一请求的调用次数

**次**

---

---

实际累计退款金额
¥
教学模拟，不调用真实退款服务。

### 5.4 其他生产环境常用机制

除了幂等键，还需要了解以下机制。

| 机制 | 主要解决的问题 |
|---|---|
| 状态版本号 | 防止旧执行者覆盖新状态 |
| Lease（租约） | 协调多个 Worker 对任务的执行权 |
| Fencing Token | 防止租约过期的旧执行者继续写入 |
| Transactional Outbox | 原子保存本地状态与待发送事件 |
| 对账机制 | 确认外部操作是否实际成功 |
| 人工介入 | 处理无法安全自动恢复的情况 |

这些机制各自解决不同的问题，并不能相互完全替代。例如 Outbox 能解决本地状态与待发送事件的一致性，但消息消费者通常仍需要去重。

---

## 六、企业案例：可恢复的客服工单 Agent

假设一家电商企业正在建设客服工单处理系统。

业务流程包括接收工单、分析用户问题、生成回复草稿、等待人工审核、完成处理。

人工审核可能持续数小时，期间 Agent 服务可能进行升级或重启。

图5：企业工单工作流在不同执行边界保存检查点。

| Agent 可以做什么 | Agent 不可以做什么 |
|---|---|
| 分析工单内容 | 擅自修改订单 |
| 生成客服回复草稿 | 绕过人工审批 |
| 保存当前任务进度 | 恢复时绕过权限验证 |
| 从已提交状态继续执行 | 盲目重试资金操作 |
| 提供执行记录 | 读取其他租户的任务 |

尤其需要注意，任务恢复时不能默认之前的用户权限仍然有效。涉及敏感数据和业务操作时，必须重新验证身份、授权范围及审批状态。

## 七、代码实践：从零实现可恢复工作流

### 7.1 实验环境

| 项目 | 要求 |
|---|---|
| Python | 3.11+ |
| 数据库 | SQLite |
| 第三方依赖 | 无 |
| API Key | 不需要 |
| 模型调用 | 确定性 Mock |
| 实践时间 | 约20分钟 |

今天不使用 LangGraph，也不使用任何第三方 Agent 框架。

我们的目标是理解持久化执行器的基本原理，而不是学习某个框架的接口。

### 7.2 创建数据库表

首先设计一个最小任务状态表：

```sql
CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    step INTEGER NOT NULL,
    draft TEXT
);
```

字段含义如下：

| 字段 | 含义 |
|---|---|
| id | 任务唯一标识 |
| step | 当前已经提交的执行阶段 |
| draft | 生成的客服回复草稿 |

定义三个状态：

这里使用整数表示执行位置，是为了降低学习难度。复杂工作流通常需要节点名称、版本号、状态数据以及更丰富的执行元信息。

### 7.3 完整实践源码

创建 `day46.py`：

```python
import sqlite3
import sys
from contextlib import closing

def run(path, job, limit=2):
    with closing(sqlite3.connect(path)) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY,
                step INTEGER NOT NULL,
                draft TEXT
            )
        """)
        db.commit()

        for _ in range(limit):
            with db:
                db.execute("BEGIN IMMEDIATE")

                db.execute(
                    "INSERT OR IGNORE INTO jobs "
                    "VALUES (?, 0, NULL)",
                    (job,)
                )

                step, draft = db.execute(
                    "SELECT step, draft FROM jobs "
                    "WHERE id = ?",
                    (job,)
                ).fetchone()

                # 已完成任务不再重复执行
                if step == 2:
                    return step, draft

                # Step 0 -> Step 1
                if step == 0:
                    # 模拟大模型生成草稿
                    draft = "模拟：请人工核实订单物流"

                # 原子保存结果与执行位置
                db.execute(
                    "UPDATE jobs "
                    "SET step = ?, draft = ? "
                    "WHERE id = ?",
                    (step + 1, draft, job)
                )

            # 离开 with db 后事务已提交
            print("committed", step + 1)

        return step + 1, draft

if __name__ == "__main__":
    print(
        run(
            sys.argv[1],
            sys.argv[2],
            int(sys.argv[3])
            if len(sys.argv) > 3
            else 2
        )
    )
```

[下载完整 Python 源码](sandbox:/mnt/data/day46.py)

### 7.4 逐步理解关键代码

**第一处：初始化任务**

```python
INSERT OR IGNORE INTO jobs
VALUES (?, 0, NULL)
```

如果任务不存在，则创建初始状态。如果任务已经存在，则保留原来的执行进度。

**第二处：加载检查点**

```python
step, draft = db.execute(
    "SELECT step, draft FROM jobs WHERE id=?",
    (job,)
).fetchone()
```

程序每次运行时都从数据库获取当前执行位置，而不是假定任务一定从第一步开始。

**第三处：原子更新**

```python
UPDATE jobs
SET step = ?, draft = ?
WHERE id = ?
```

执行位置和业务数据在同一个事务内更新。

**第四处：并发控制**

```python
db.execute("BEGIN IMMEDIATE")
```

SQLite 提前开启写事务，使本实验中的写入操作串行化，避免两个执行者同时推进同一个任务。

不过，这种方式不适合在事务内部执行耗时很长的真实 LLM 调用，因为它可能长时间占用数据库写锁。

**第五处：完成状态检查**

```python
if step == 2:
    return step, draft
```

已经完成的任务直接返回结果，不再继续执行节点。

### 7.5 启动与恢复测试

使用一个新的数据库文件进行测试。

第一次启动，只允许执行一个步骤：

```bash
python day46.py demo.db ticket1 1
```

预期输出：

```text
committed 1
(1, '模拟：请人工核实订单物流')
```

此时进程结束，但任务尚未完成。

第二次启动：

```bash
python day46.py demo.db ticket1
```

预期输出：

```text
committed 2
(2, '模拟：请人工核实订单物流')
```

可以看到，程序没有重新提交 Step 1，而是直接继续执行 Step 2。

第三次启动：

```bash
python day46.py demo.db ticket1
```

预期输出：

```text
(2, '模拟：请人工核实订单物流')
```

没有新的 `committed` 输出，说明已经完成的任务不会继续推进。

**本次实际运行测试**

通过

**首次进程启动**
Step 0 → Step 1

**第二次独立进程启动**
Step 1 → Step 2

**第三次独立进程启动**
Step 2 → 直接返回

---

实际测试环境：Python 3.13.5。三次独立进程运行均符合预期。本次模拟的是正常退出后的恢复，尚未执行强制杀死进程的故障注入测试。

### 7.6 交互式工作流模拟

亲手操作一个可恢复的 Agent

Agent 进程

****

持久化检查点
Step

等待处理工单

生成并保存草稿

标记任务完成

执行下一步

模拟进程停止

重启并恢复

重置实验

---

模拟执行日志

这是用于理解状态变化的交互模拟，并非实际数据库进程。

建议你先执行一步，然后停止进程，再点击重启并恢复。观察已经保存的检查点是否发生变化。

---

## 八、从教学 Demo 到企业级执行引擎

### 8.1 为什么不能直接把今天的代码用于生产环境？

虽然我们已经实现了最基本的跨进程恢复，但企业 Agent 还需要处理更多复杂情况。

| 能力 | 本节 Demo | 企业生产系统 |
|---|---|---|
| 状态持久化 | SQLite | 持久化数据库及备份 |
| 断点恢复 | 支持基本恢复 | 完整故障恢复策略 |
| 并发控制 | SQLite 写事务 | 租约、版本控制等 |
| 外部操作幂等 | 未实现 | 必须按业务实现 |
| 人工审批 | 未实现 | 持久化审批生命周期 |
| 工作流版本 | 未实现 | 版本管理与迁移 |
| 租户隔离 | 未实现 | 身份认证与授权 |
| Token 预算 | 未实现 | 持久化计量与限制 |
| 可观测性 | 简单日志 | Trace、指标与审计 |

本节代码的定位是教学用最小执行器，而不是生产级 Agent 运行时。

### 8.2 推荐的企业级持久化架构

图6：企业级持久化 Agent 的概念架构，具体组件应根据业务规模选择。

采用这种架构后，Worker A 执行到一半发生故障，Worker B 可以在获得合法执行权后，读取持久化检查点并继续任务。

这也是为什么企业级 Agent 通常不应将全部任务状态绑定到某一个服务实例。

### 8.3 检查点的保存粒度如何选择？

保存得越频繁，不一定越好。

**高频保存**

恢复时重复执行较少，但存储与写入开销较高。

**低频保存**

写入开销较低，但故障后可能重复执行更多任务。

一般应优先考虑在昂贵的模型调用完成后、重要工具调用边界、人工审批前后、业务阶段切换时以及任务结束时保存状态。

涉及外部副作用时，仍然需要独立设计幂等和对账机制。

## 九、每日作业

第46课作业清单

/5

提交作业自查记录

目前尚未收到本节课的作业，不标记为学习完成。

## 十、课后自测

知识掌握测试

/5 已答

提交并查看答案

## 十一、本节知识总结

本节课最重要的三个认知是：

**持久化不等于记忆。** 持久化执行状态的目的是让任务可以恢复，记忆的主要目的是让信息可以复用。

**断点恢复不等于恰好执行一次。** 外部业务操作可能因为故障恢复而被重复调用，必须考虑幂等性。

**检查点不等于分布式事务。** 保存 Agent 状态并不能自动保证所有外部业务系统的数据一致性。

理解这三点之后，你就能够更深入地理解 Agent 框架为什么需要 Checkpointer、Durable Execution 和 Human-in-the-loop 等机制。

## 十二、参考资料

**[SQLite — Transaction](https://www.sqlite.org/lang_transaction.html)**
事务类型、读写事务、BEGIN IMMEDIATE 与提交机制。

---

**[Python 3.11 — sqlite3](https://docs.python.org/3.11/library/sqlite3.html)**
SQLite 数据库连接、事务管理和 Python 标准库接口。

本课未使用变化频繁的第三方 SDK。以上为官方延伸阅读资料，本次未实时访问网页；实践代码已经通过本地运行验证。
